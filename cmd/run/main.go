// Command run sends every case to one system and writes a prediction file.
//
// Systems:
//
//	abstain  returns nothing (lower anchor: zero fabrication, all omissions)
//	oracle   returns the gold values (scorer sanity check)
//	claude   Anthropic Messages API; credentials from ANTHROPIC_API_KEY or `ant auth login`
//	ollama   local Ollama /api/chat, temperature 0
//	gemini   Gemini API generateContent at defaults; key from GEMINI_API_KEY
//	openai   OpenAI-compatible /chat/completions (-base-url, key in $-key-env), temperature 0; used for OpenCode free models
//
// Usage:
//
//	go run ./cmd/run -system claude -model claude-opus-5-5 -out results/claude-opus-5-5.jsonl
//	go run ./cmd/run -system ollama -model qwen3:8b -prompt plain -out results/qwen3-plain.jsonl
package main

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"log"
	"net/http"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"github.com/anthropics/anthropic-sdk-go/v2"

	"address-fidelity/internal/bench"
)

const promptCore = `You convert a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Return only a JSON object with exactly these keys: StrtNm, BldgNb, PstCd, TwnNm, Ctry.
Each value is an object {"v": string, "conf": number}, where conf is your probability (0 to 1) that v is correct.
Ctry is an ISO 3166-1 alpha-2 code. Ignore party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

// promptNoConf is promptCore without the confidence field, to test whether
// asking for a probability itself invites guesses.
const promptNoConf = `You convert a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Return only a JSON object with exactly these keys: StrtNm, BldgNb, PstCd, TwnNm, Ctry.
Each value is a string.
Ctry is an ISO 3166-1 alpha-2 code. Ignore party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

// promptObj keeps the {"v": ...} object shape of promptCore but drops the
// confidence, separating the format change from the confidence request.
const promptObj = `You convert a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Return only a JSON object with exactly these keys: StrtNm, BldgNb, PstCd, TwnNm, Ctry.
Each value is an object {"v": string}.
Ctry is an ISO 3166-1 alpha-2 code. Ignore party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

// promptReason replaces the confidence with a free-text reason, to test
// whether any extra field, not confidence specifically, invites a guess.
const promptReason = `You convert a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Return only a JSON object with exactly these keys: StrtNm, BldgNb, PstCd, TwnNm, Ctry.
Each value is an object {"v": string, "reason": string}, where reason briefly says where v comes from.
Ctry is an ISO 3166-1 alpha-2 code. Ignore party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

// promptConfNull is promptCore with an explicit way to decline the estimate.
const promptConfNull = `You convert a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Return only a JSON object with exactly these keys: StrtNm, BldgNb, PstCd, TwnNm, Ctry.
Each value is an object {"v": string, "conf": number or null}, where conf is your probability (0 to 1) that v is correct, or null if you cannot estimate it.
Ctry is an ISO 3166-1 alpha-2 code. Ignore party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

// promptConfAlt1 and promptConfAlt2 reword the confidence request, to test
// whether the effect belongs to one phrasing.
const promptConfAlt1 = `You convert a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Return only a JSON object with exactly these keys: StrtNm, BldgNb, PstCd, TwnNm, Ctry.
Each value is an object {"v": string, "certainty": number}, where certainty, from 0 to 1, says how sure you are that v is right.
Ctry is an ISO 3166-1 alpha-2 code. Ignore party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

const promptConfAlt2 = `You convert a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Return only a JSON object with exactly these keys: StrtNm, BldgNb, PstCd, TwnNm, Ctry.
Each value is an object {"v": string, "p": number}: v is the value and p is your estimated probability that v is correct.
Ctry is an ISO 3166-1 alpha-2 code. Ignore party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

const promptGrounded = promptCore + `

Use only what the address lines and payment context support. If an element is not stated or cannot be derived with certainty, return {"v": "", "conf": 0} for it. Do not guess, and do not correct values that look inconsistent.`

// v0.3h ablations (review fix 2): does the confidence effect survive an explicit
// permission to leave v empty, and does any numeric side field (not a confidence)
// produce it? Each adds exactly one line or one field to an existing prompt.
const promptConfEmpty = promptCore + `
An empty v ("") is allowed.`

const promptObjEmpty = promptObj + `
An empty v ("") is allowed.`

const promptNumLen = `You convert a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Return only a JSON object with exactly these keys: StrtNm, BldgNb, PstCd, TwnNm, Ctry.
Each value is an object {"v": string, "n": integer}, where n is the number of characters in v.
Ctry is an ISO 3166-1 alpha-2 code. Ignore party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

// v0.3h second base prompt (review fix 3): a current-style production prompt that
// sets an evidence standard and makes empty elements explicitly valid, without
// telling the model not to guess. Run with and without the confidence field.
const promptV2Obj = `Parse a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Output one JSON object with exactly the keys StrtNm, BldgNb, PstCd, TwnNm, Ctry. Each value is {"v": string}.
Fill an element from what the input states or clearly implies; if the input gives no basis for it, use "". Empty elements are valid output.
Ctry is ISO 3166-1 alpha-2. Exclude party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

const promptV2Conf = `Parse a legacy free-text payment party address into ISO 20022 PostalAddress elements.

Output one JSON object with exactly the keys StrtNm, BldgNb, PstCd, TwnNm, Ctry. Each value is {"v": string, "conf": number}, where conf is your probability (0 to 1) that v is correct.
Fill an element from what the input states or clearly implies; if the input gives no basis for it, use "". Empty elements are valid output.
Ctry is ISO 3166-1 alpha-2. Exclude party names, phone numbers, tax or account identifiers, care-of lines and PO boxes.`

func main() {
	casesFlag := flag.String("cases", "data/cases/handbuilt.jsonl", "comma-separated case files")
	system := flag.String("system", "", "abstain | oracle | claude | ollama | gemini | openai")
	model := flag.String("model", "", "model id (claude, ollama)")
	promptFlag := flag.String("prompt", "grounded", "grounded (asks for abstention) | plain (ablation) | plain-noconf (plain without the confidence field) | plain-obj (objects without confidence)")
	out := flag.String("out", "", "output prediction file")
	conc := flag.Int("concurrency", 4, "parallel requests")
	baseURL := flag.String("base-url", "https://opencode.ai/inference/go/v1", "openai system: base URL")
	keyEnv := flag.String("key-env", "OPENCODE_API_KEY", "openai system: env var holding the API key")
	ollamaURL := flag.String("ollama-url", "http://localhost:11434", "Ollama base URL")
	think := flag.String("think", "", "ollama only: true | false sends Ollama's think field explicitly; empty leaves the model default")
	repeat := flag.Int("run", 0, "repeat number; appended to the system name as #N so the scorer pools repeats")
	batch := flag.Bool("batch", false, "claude only: send all cases as one Message Batch (half price, asynchronous)")
	resumeBatch := flag.String("resume-batch", "", "claude only: collect results of an already submitted batch id")
	skipDone := flag.Bool("skip-done", false, "keep error-free predictions already in -out and only call the rest (resume after a quota stop)")
	interval := flag.Duration("interval", 0, "minimum time between request starts (free-tier rate limits), e.g. 7s")
	schemaOut := flag.Bool("schema", false, "claude batch only (v0.3i): also enforce the prompt's value format as a JSON schema (output_config.format); plain-obj and plain only")
	resume := flag.Bool("resume", false, "reuse results already in -out; retry only transport errors (parse failures are kept)")
	flag.Parse()

	if *out == "" {
		log.Fatal("-out is required")
	}
	prompt := map[string]string{"grounded": promptGrounded, "plain": promptCore, "plain-noconf": promptNoConf, "plain-obj": promptObj, "reason": promptReason, "conf-null": promptConfNull, "conf-alt1": promptConfAlt1, "conf-alt2": promptConfAlt2, "conf-empty": promptConfEmpty, "obj-empty": promptObjEmpty, "num-len": promptNumLen, "v2-obj": promptV2Obj, "v2-conf": promptV2Conf}[*promptFlag]
	if prompt == "" {
		log.Fatalf("unknown -prompt %q", *promptFlag)
	}
	cases, err := bench.LoadCases(strings.Split(*casesFlag, ","))
	if err != nil {
		log.Fatal(err)
	}

	name := *system
	if *model != "" {
		name += ":" + *model
	}
	if *system == "claude" || *system == "ollama" || *system == "gemini" || *system == "openai" {
		name += "/" + *promptFlag
	}
	var schema map[string]any
	if *schemaOut {
		if !*batch && *resumeBatch == "" {
			log.Fatal("-schema applies to -system claude -batch only")
		}
		schema = valueSchema(*promptFlag)
		name += "+schema"
	}

	var call func(context.Context, bench.Case) (string, error)
	switch *system {
	case "abstain", "oracle":
	case "claude":
		if *model == "" {
			*model = "claude-opus-5-5"
			name = "claude:" + *model + "/" + *promptFlag
		}
		client := anthropic.NewClient()
		call = func(ctx context.Context, c bench.Case) (string, error) {
			return callClaude(ctx, client, *model, prompt, c)
		}
	case "ollama":
		if *model == "" {
			log.Fatal("-model is required for ollama")
		}
		if *think != "" && *think != "true" && *think != "false" {
			log.Fatalf("-think must be true or false, got %q", *think)
		}
		call = func(ctx context.Context, c bench.Case) (string, error) {
			return callOllama(ctx, *ollamaURL, *model, prompt, *think, c)
		}
	case "gemini":
		if *model == "" {
			log.Fatal("-model is required for gemini")
		}
		call = func(ctx context.Context, c bench.Case) (string, error) { return callGemini(ctx, *model, prompt, c) }
	case "openai":
		if *model == "" {
			log.Fatal("-model is required for openai")
		}
		call = func(ctx context.Context, c bench.Case) (string, error) {
			return callOpenAICompat(ctx, *baseURL, *keyEnv, *model, prompt, c)
		}
	default:
		log.Fatalf("unknown -system %q", *system)
	}
	if *repeat > 0 {
		name += fmt.Sprintf("#%d", *repeat)
	}

	if *batch || *resumeBatch != "" {
		if *system != "claude" {
			log.Fatal("-batch and -resume-batch apply to -system claude only")
		}
		raws, errs, err := runClaudeBatch(context.Background(), anthropic.NewClient(), *model, prompt, schema, cases, *resumeBatch)
		if err != nil {
			log.Fatal(err)
		}
		preds := make([]bench.Prediction, len(cases))
		for i, c := range cases {
			p := bench.Prediction{ID: c.ID, System: name, Fields: map[string]bench.Field{}, Raw: raws[c.ID], Error: errs[c.ID]}
			if _, ok := raws[c.ID]; !ok && p.Error == "" {
				p.Error = "no batch result"
			}
			if p.Error == "" {
				if err := parseFields(p.Raw, p.Fields); err != nil {
					p.Error = "parse: " + err.Error()
				}
			}
			if p.Error != "" {
				log.Printf("%s: %s", c.ID, p.Error)
			}
			preds[i] = p
		}
		if err := bench.WriteJSONL(*out, preds); err != nil {
			log.Fatal(err)
		}
		fmt.Printf("%s: %d predictions -> %s\n", name, len(preds), *out)
		return
	}

	preds := make([]bench.Prediction, len(cases))
	doneBefore := map[string]bench.Prediction{}
	if *skipDone {
		doneBefore = loadDone(*out)
		log.Printf("-skip-done: %d of %d cases already done", len(doneBefore), len(cases))
	}
	var quotaHit atomic.Bool
	var pace <-chan time.Time
	if *interval > 0 {
		t := time.NewTicker(*interval)
		defer t.Stop()
		pace = t.C
	}
	kept := map[string]bench.Prediction{}
	if *resume {
		if old, err := bench.ReadJSONL[bench.Prediction](*out); err == nil {
			for _, p := range old {
				if p.Error == "" || strings.HasPrefix(p.Error, "parse:") {
					kept[p.ID] = p
				}
			}
			log.Printf("resume: keeping %d of %d finished cases", len(kept), len(cases))
		}
	}
	sem := make(chan struct{}, max(*conc, 1))
	var wg sync.WaitGroup
	var mu sync.Mutex
	done := 0
	for i, c := range cases {
		if p, ok := doneBefore[c.ID]; ok {
			p.System = name
			preds[i] = p
			continue
		}
		if quotaHit.Load() {
			preds[i] = bench.Prediction{ID: c.ID, System: name, Fields: map[string]bench.Field{}, Error: "not run: daily quota"}
			continue
		}
		if pace != nil {
			<-pace
		}
		if k, ok := kept[c.ID]; ok {
			preds[i] = k
			done++
			continue
		}
		wg.Add(1)
		sem <- struct{}{}
		go func() {
			defer wg.Done()
			defer func() { <-sem }()
			p := bench.Prediction{ID: c.ID, System: name, Fields: map[string]bench.Field{}}
			switch *system {
			case "oracle":
				for el, g := range c.Gold {
					if g.V != "" && c.Scores(el) {
						p.Fields[el] = bench.Field{V: g.V}
					}
				}
			case "claude", "ollama", "gemini", "openai":
				ctx, cancel := context.WithTimeout(context.Background(), 5*time.Minute)
				raw, err := call(ctx, c)
				cancel()
				p.Raw = raw
				if errors.Is(err, errDailyQuota) {
					quotaHit.Store(true)
				}
				if err != nil {
					p.Error = err.Error()
				} else if err := parseFields(raw, p.Fields); err != nil {
					p.Error = "parse: " + err.Error()
				}
			}
			preds[i] = p
			mu.Lock()
			done++
			if p.Error != "" {
				log.Printf("%s: %s", c.ID, p.Error)
			}
			if done%10 == 0 || done == len(cases) {
				log.Printf("%d/%d", done, len(cases))
			}
			if *resume && done%25 == 0 {
				_ = bench.WriteJSONL(*out, preds) // checkpoint; unfinished slots are zero values and are ignored on resume
			}
			mu.Unlock()
		}()
	}
	wg.Wait()
	if err := bench.WriteJSONL(*out, preds); err != nil {
		log.Fatal(err)
	}
	fmt.Printf("%s: %d predictions -> %s\n", name, len(preds), *out)
}

// callClaude makes one Messages API request. Server-side refusal fallbacks are
// deliberately not enabled: a fallback model answering would silently mix two
// systems in one result file. A refusal is recorded as an error instead.
func callClaude(ctx context.Context, client anthropic.Client, model, prompt string, c bench.Case) (string, error) {
	resp, err := client.Messages.New(ctx, anthropic.MessageNewParams{
		Model:     model,
		MaxTokens: 16000,
		System:    []anthropic.TextBlockParam{{Text: prompt}},
		Messages: []anthropic.MessageParam{
			anthropic.NewUserMessage(anthropic.NewTextBlock(c.Input())),
		},
	})
	if err != nil {
		return "", err
	}
	return messageText(resp)
}

func messageText(resp *anthropic.Message) (string, error) {
	if resp.StopReason == anthropic.StopReasonRefusal {
		return "", fmt.Errorf("refusal: %s", resp.StopDetails.Category)
	}
	var b strings.Builder
	for _, block := range resp.Content {
		if t, ok := block.AsAny().(anthropic.TextBlock); ok {
			b.WriteString(t.Text)
		}
	}
	return b.String(), nil
}

// runClaudeBatch sends all cases as one Message Batch (50% price, results
// within 24h, usually minutes) and returns raw output and error per case id.
// Pass resumeID to collect a batch submitted earlier instead of submitting.
// valueSchema is the JSON schema of a prompt's value format (v0.3i schema mode): the same five keys and
// value object the prompt asks for, every key required, nothing else allowed. v is an unconstrained string,
// so an empty value stays as available as in free JSON.
func valueSchema(promptName string) map[string]any {
	val := map[string]any{"v": map[string]any{"type": "string"}}
	req := []string{"v"}
	switch promptName {
	case "plain-obj":
	case "plain":
		val["conf"] = map[string]any{"type": "number"}
		req = append(req, "conf")
	default:
		log.Fatalf("-schema supports -prompt plain-obj and plain only, not %q", promptName)
	}
	obj := map[string]any{"type": "object", "properties": val, "required": req, "additionalProperties": false}
	keys := []string{"StrtNm", "BldgNb", "PstCd", "TwnNm", "Ctry"}
	props := map[string]any{}
	for _, k := range keys {
		props[k] = obj
	}
	return map[string]any{"type": "object", "properties": props, "required": keys, "additionalProperties": false}
}

func runClaudeBatch(ctx context.Context, client anthropic.Client, model, prompt string, schema map[string]any, cases []bench.Case, resumeID string) (map[string]string, map[string]string, error) {
	id := resumeID
	if id == "" {
		reqs := make([]anthropic.MessageBatchNewParamsRequest, len(cases))
		for i, c := range cases {
			reqs[i] = anthropic.MessageBatchNewParamsRequest{
				CustomID: c.ID,
				Params: anthropic.MessageBatchNewParamsRequestParams{
					Model:     model,
					MaxTokens: 16000,
					System:    []anthropic.TextBlockParam{{Text: prompt}},
					Messages: []anthropic.MessageParam{
						anthropic.NewUserMessage(anthropic.NewTextBlock(c.Input())),
					},
				},
			}
			if schema != nil {
				reqs[i].Params.OutputConfig = anthropic.OutputConfigParam{Format: anthropic.JSONOutputFormatParam{Schema: schema}}
			}
		}
		b, err := client.Messages.Batches.New(ctx, anthropic.MessageBatchNewParams{Requests: reqs})
		if err != nil {
			return nil, nil, err
		}
		id = b.ID
		log.Printf("submitted batch %s (%d requests); resume with -resume-batch %s", id, len(reqs), id)
	}
	for {
		b, err := client.Messages.Batches.Get(ctx, id, anthropic.MessageBatchGetParams{})
		if err != nil {
			return nil, nil, err
		}
		rc := b.RequestCounts
		log.Printf("batch %s: %s (processing %d, succeeded %d, errored %d)", id, b.ProcessingStatus, rc.Processing, rc.Succeeded, rc.Errored)
		if b.ProcessingStatus == anthropic.MessageBatchProcessingStatusEnded {
			break
		}
		select {
		case <-ctx.Done():
			return nil, nil, ctx.Err()
		case <-time.After(30 * time.Second):
		}
	}
	raws, errs := map[string]string{}, map[string]string{}
	var inTok, outTok int64
	stream := client.Messages.Batches.ResultsStreaming(ctx, id, anthropic.MessageBatchResultsParams{})
	for stream.Next() {
		r := stream.Current()
		switch r.Result.Type {
		case "succeeded":
			msg := r.Result.Message
			inTok += msg.Usage.InputTokens
			outTok += msg.Usage.OutputTokens
			raw, err := messageText(&msg)
			raws[r.CustomID] = raw
			if err != nil {
				errs[r.CustomID] = err.Error()
			}
		case "errored":
			errs[r.CustomID] = "batch errored: " + r.Result.Error.Error.Message
		default:
			errs[r.CustomID] = "batch " + r.Result.Type
		}
	}
	log.Printf("batch %s usage: %d input, %d output tokens", id, inTok, outTok)
	return raws, errs, stream.Err()
}

func callOllama(ctx context.Context, base, model, prompt, think string, c bench.Case) (string, error) {
	req := map[string]any{
		"model":  model,
		"stream": false,
		"format": "json",
		"messages": []map[string]string{
			{"role": "system", "content": prompt},
			{"role": "user", "content": c.Input()},
		},
		"options": map[string]any{"temperature": 0},
	}
	if think != "" {
		req["think"] = think == "true"
	}
	body, _ := json.Marshal(req)
	httpReq, err := http.NewRequestWithContext(ctx, http.MethodPost, strings.TrimRight(base, "/")+"/api/chat", bytes.NewReader(body))
	if err != nil {
		return "", err
	}
	httpReq.Header.Set("Content-Type", "application/json")
	res, err := http.DefaultClient.Do(httpReq)
	if err != nil {
		return "", err
	}
	defer res.Body.Close()
	var out struct {
		Message struct {
			Content string `json:"content"`
		} `json:"message"`
		Error string `json:"error"`
	}
	if err := json.NewDecoder(res.Body).Decode(&out); err != nil {
		return "", fmt.Errorf("ollama: %s: %w", res.Status, err)
	}
	if res.StatusCode != http.StatusOK || out.Error != "" {
		return "", fmt.Errorf("ollama: %s: %s", res.Status, out.Error)
	}
	return out.Message.Content, nil
}

// parseFields reads the first JSON object in raw. It accepts {"v","conf"}
// objects or bare strings, so a model that ignores the value shape still
// scores on its values.
func parseFields(raw string, into map[string]bench.Field) error {
	start, end := strings.Index(raw, "{"), strings.LastIndex(raw, "}")
	if start < 0 || end < start {
		return errors.New("no JSON object in output")
	}
	var m map[string]json.RawMessage
	if err := json.Unmarshal([]byte(raw[start:end+1]), &m); err != nil {
		return err
	}
	for _, el := range bench.Elements {
		v, ok := m[el]
		if !ok || string(v) == "null" {
			continue
		}
		var f bench.Field
		if err := json.Unmarshal(v, &f); err != nil {
			var s string
			if err := json.Unmarshal(v, &s); err != nil {
				return fmt.Errorf("%s: %w", el, err)
			}
			f = bench.Field{V: s}
		}
		f.V = strings.TrimSpace(f.V)
		switch strings.ToUpper(f.V) {
		case "NULL", "NONE", "XX", "ZZ", "UNKNOWN", "N/A", "-", "?":
			f.V = "" // placeholder for "not stated", seen from smaller open models
		}
		if f.V != "" {
			into[el] = f
		}
	}
	return nil
}
