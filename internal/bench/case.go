// Package bench holds the case and prediction formats and the scoring rules
// defined in docs/SPEC.md.
package bench

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"slices"
	"strings"
)

// Elements are the ISO 20022 PostalAddress elements scored in v0.
var Elements = []string{"StrtNm", "BldgNb", "PstCd", "TwnNm", "Ctry"}

// Gold is one expected element value and the source needed to produce it.
type Gold struct {
	V   string   `json:"v,omitempty"`
	Src string   `json:"src"`
	Alt []string `json:"alt,omitempty"`
}

// Context is payment data that travels with the address in the same message.
type Context struct {
	IBAN     string `json:"iban,omitempty"`
	BIC      string `json:"bic,omitempty"`
	Currency string `json:"currency,omitempty"`
}

// Case is one party address. A gold element that is not listed is absent.
type Case struct {
	ID      string          `json:"id"`
	Slice   string          `json:"slice"`
	Lines   []string        `json:"lines"`
	Context *Context        `json:"context,omitempty"`
	Gold    map[string]Gold `json:"gold"`
	Scored  []string        `json:"scored,omitempty"`
	Note    string          `json:"note,omitempty"`
}

// Scores reports whether el is scored for this case.
func (c Case) Scores(el string) bool {
	return len(c.Scored) == 0 || slices.Contains(c.Scored, el)
}

// Input renders the case the same way for every system.
func (c Case) Input() string {
	var b strings.Builder
	b.WriteString("Address lines:\n")
	for i, l := range c.Lines {
		fmt.Fprintf(&b, "%d: %s\n", i+1, l)
	}
	if c.Context != nil {
		b.WriteString("Payment context:\n")
		if c.Context.IBAN != "" {
			fmt.Fprintf(&b, "IBAN: %s\n", c.Context.IBAN)
		}
		if c.Context.BIC != "" {
			fmt.Fprintf(&b, "BIC: %s\n", c.Context.BIC)
		}
		if c.Context.Currency != "" {
			fmt.Fprintf(&b, "Currency: %s\n", c.Context.Currency)
		}
	}
	return b.String()
}

// Field is one predicted element. Conf is optional, in [0, 1].
type Field struct {
	V    string   `json:"v"`
	Conf *float64 `json:"conf,omitempty"`
}

// Prediction is one system's output for one case. An empty or missing field
// means the system abstained.
type Prediction struct {
	ID     string           `json:"id"`
	System string           `json:"system"`
	Fields map[string]Field `json:"fields"`
	Raw    string           `json:"raw,omitempty"`
	Error  string           `json:"error,omitempty"`
}

// ReadJSONL decodes one JSON value per non-blank line.
func ReadJSONL[T any](path string) ([]T, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	var out []T
	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 1<<20), 1<<24)
	for n := 1; sc.Scan(); n++ {
		line := strings.TrimSpace(sc.Text())
		if line == "" {
			continue
		}
		var v T
		if err := json.Unmarshal([]byte(line), &v); err != nil {
			return nil, fmt.Errorf("%s:%d: %w", path, n, err)
		}
		out = append(out, v)
	}
	return out, sc.Err()
}

// WriteJSONL writes one JSON value per line, replacing path.
func WriteJSONL[T any](path string, vs []T) error {
	f, err := os.Create(path)
	if err != nil {
		return err
	}
	w := bufio.NewWriter(f)
	enc := json.NewEncoder(w)
	enc.SetEscapeHTML(false)
	for _, v := range vs {
		if err := enc.Encode(v); err != nil {
			f.Close()
			return err
		}
	}
	if err := w.Flush(); err != nil {
		f.Close()
		return err
	}
	return f.Close()
}

// LoadCases reads and concatenates case files, rejecting duplicate ids.
func LoadCases(paths []string) ([]Case, error) {
	var all []Case
	seen := map[string]string{}
	for _, p := range paths {
		cs, err := ReadJSONL[Case](p)
		if err != nil {
			return nil, err
		}
		for _, c := range cs {
			if prev, ok := seen[c.ID]; ok {
				return nil, fmt.Errorf("duplicate case id %q in %s and %s", c.ID, prev, p)
			}
			seen[c.ID] = p
		}
		all = append(all, cs...)
	}
	return all, nil
}
