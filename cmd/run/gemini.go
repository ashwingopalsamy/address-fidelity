package main

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"net/http"
	"os"
	"regexp"
	"strconv"
	"strings"
	"time"

	"address-fidelity/internal/bench"
)

// callGemini sends one request to the Gemini API (generateContent) at the
// model's default settings, with the prompt as system instruction, as for
// Claude. No JSON mode: the prompt alone asks for JSON, as it does for Claude.
// The key comes from GEMINI_API_KEY. Rate-limit (429) and overload (503)
// answers are retried with backoff; a daily-quota 429 is returned as
// errDailyQuota so the run can stop and resume later with -skip-done.
func callGemini(ctx context.Context, model, prompt string, c bench.Case) (string, error) {
	key := os.Getenv("GEMINI_API_KEY")
	if key == "" {
		return "", errors.New("GEMINI_API_KEY is not set")
	}
	body, _ := json.Marshal(map[string]any{
		"systemInstruction": map[string]any{"parts": []map[string]string{{"text": prompt}}},
		"contents":          []map[string]any{{"role": "user", "parts": []map[string]string{{"text": c.Input()}}}},
	})
	url := "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent"
	wait := 10 * time.Second
	for attempt := 0; ; attempt++ {
		req, err := http.NewRequestWithContext(ctx, http.MethodPost, url, bytes.NewReader(body))
		if err != nil {
			return "", err
		}
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("x-goog-api-key", key)
		res, err := geminiClient.Do(req)
		if err != nil {
			if attempt < 6 {
				time.Sleep(wait)
				continue
			}
			return "", err
		}
		var out struct {
			Candidates []struct {
				Content struct {
					Parts []struct {
						Text    string `json:"text"`
						Thought bool   `json:"thought"`
					} `json:"parts"`
				} `json:"content"`
				FinishReason string `json:"finishReason"`
			} `json:"candidates"`
			PromptFeedback struct {
				BlockReason string `json:"blockReason"`
			} `json:"promptFeedback"`
			ModelVersion string `json:"modelVersion"`
			Error        struct {
				Code    int             `json:"code"`
				Message string          `json:"message"`
				Details json.RawMessage `json:"details"`
			} `json:"error"`
		}
		err = json.NewDecoder(res.Body).Decode(&out)
		res.Body.Close()
		if err != nil {
			return "", fmt.Errorf("gemini: %s: %w", res.Status, err)
		}
		if res.StatusCode == http.StatusTooManyRequests || res.StatusCode == http.StatusServiceUnavailable {
			if res.StatusCode == http.StatusTooManyRequests && strings.Contains(string(out.Error.Details), "PerDay") {
				return "", errDailyQuota
			}
			if attempt >= 8 {
				return "", fmt.Errorf("gemini: %s after %d attempts: %s", res.Status, attempt+1, out.Error.Message)
			}
			d := retryDelay(out.Error.Details, wait)
			if d > 5*time.Minute { // a per-day cap answers with a retry delay of hours
				return "", errDailyQuota
			}
			log.Printf("%s: %s, retrying in %s", c.ID, res.Status, d)
			time.Sleep(d)
			wait = min(wait*2, 2*time.Minute)
			continue
		}
		if res.StatusCode != http.StatusOK {
			return "", fmt.Errorf("gemini: %s: %s", res.Status, out.Error.Message)
		}
		if out.PromptFeedback.BlockReason != "" {
			return "", fmt.Errorf("refusal: %s", out.PromptFeedback.BlockReason)
		}
		if len(out.Candidates) == 0 {
			return "", errors.New("gemini: no candidates")
		}
		var b strings.Builder
		for _, p := range out.Candidates[0].Content.Parts {
			if !p.Thought {
				b.WriteString(p.Text)
			}
		}
		return b.String(), nil
	}
}

var geminiClient = &http.Client{Timeout: 3 * time.Minute}

var errDailyQuota = errors.New("gemini: daily quota exhausted")

var retryRe = regexp.MustCompile(`"retryDelay":\s*"(\d+)(?:\.\d+)?s"`)

func retryDelay(details json.RawMessage, fallback time.Duration) time.Duration {
	if m := retryRe.FindSubmatch(details); m != nil {
		if s, err := strconv.Atoi(string(m[1])); err == nil {
			return time.Duration(s+1) * time.Second
		}
	}
	return fallback
}

// loadDone returns the predictions in an existing output file that finished
// without an error, keyed by case id, for -skip-done.
func loadDone(path string) map[string]bench.Prediction {
	done := map[string]bench.Prediction{}
	if _, err := os.Stat(path); err != nil {
		return done
	}
	preds, err := bench.ReadJSONL[bench.Prediction](path)
	if err != nil {
		log.Fatalf("-skip-done: %v", err)
	}
	for _, p := range preds {
		if p.Error == "" {
			done[p.ID] = p
		}
	}
	return done
}
