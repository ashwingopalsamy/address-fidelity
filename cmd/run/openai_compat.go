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

	"address-fidelity/internal/bench"
)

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
		Error any `json:"error"`
	}
	if err := json.Unmarshal(data, &out); err != nil {
		return "", fmt.Errorf("openai: %s: %.200s", res.Status, data)
	}
	if res.StatusCode != http.StatusOK || out.Error != nil || len(out.Choices) == 0 {
		return "", fmt.Errorf("openai: %s: %.300s", res.Status, data)
	}
	return out.Choices[0].Message.Content, nil
}
