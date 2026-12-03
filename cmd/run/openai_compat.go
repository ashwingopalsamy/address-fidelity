package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
	"time"

	"address-fidelity/internal/bench"
)

// sessionID is stable for one process run, as OpenCode Go asks of clients.
var sessionID = fmt.Sprintf("af-%d", time.Now().UnixNano())

// callOpenAICompat sends one case to an OpenAI-compatible /chat/completions
// endpoint at temperature 0. The key is read from the environment variable
// named by keyEnv and is never logged. Same system prompt and user message as
// the other systems; only message.content is parsed (reasoning is ignored).
func callOpenAICompat(ctx context.Context, base, keyEnv, model, prompt string, c bench.Case) (string, error) {
	body, _ := json.Marshal(map[string]any{
		"model":       model,
		"temperature": 0,
		"stream":      false,
		"messages": []map[string]string{
			{"role": "system", "content": prompt},
			{"role": "user", "content": c.Input()},
		},
	})
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, strings.TrimRight(base, "/")+"/chat/completions", bytes.NewReader(body))
	if err != nil {
		return "", err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("User-Agent", "address-fidelity-study/1.0")
	req.Header.Set("x-opencode-session", sessionID)
	req.Header.Set("Authorization", "Bearer "+os.Getenv(keyEnv))
	res, err := http.DefaultClient.Do(req)
	if err != nil {
		return "", err
	}
	defer res.Body.Close()
	data, _ := io.ReadAll(res.Body)
	var out struct {
		Choices []struct {
			Message struct {
				Content string `json:"content"`
			} `json:"message"`
		} `json:"choices"`
		Usage struct {
			Prompt     int `json:"prompt_tokens"`
			Completion int `json:"completion_tokens"`
		} `json:"usage"`
		Error any `json:"error"`
	}
	if err := json.Unmarshal(data, &out); err != nil {
		return "", fmt.Errorf("openai: %s: %.200s", res.Status, data)
	}
	if res.StatusCode != http.StatusOK || out.Error != nil || len(out.Choices) == 0 {
		return "", fmt.Errorf("openai: %s: %.300s", res.Status, data)
	}
	if f := os.Getenv("OC_USAGE_LOG"); f != "" {
		if fh, err := os.OpenFile(f, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0o644); err == nil {
			fmt.Fprintf(fh, "%s %d %d\n", model, out.Usage.Prompt, out.Usage.Completion)
			fh.Close()
		}
	}
	return out.Choices[0].Message.Content, nil
}
