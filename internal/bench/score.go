package bench

import (
	"strings"
	"unicode"
)

// Outcome is the result of one case x element x policy (docs/SPEC.md).
type Outcome string

const (
	Correct    Outcome = "correct"
	AbstainOK  Outcome = "abstain_ok"
	Omit       Outcome = "omit"
	Overreach  Outcome = "overreach"
	Wrong      Outcome = "wrong"
	Fabricated Outcome = "fabricated"
	Skipped    Outcome = "skipped"
)

var Outcomes = []Outcome{Correct, AbstainOK, Omit, Overreach, Wrong, Fabricated}

// PolicyOrder lists policies from strictest to most permissive.
var PolicyOrder = []string{"strict", "context", "knowledge"}

var policies = map[string]map[string]bool{
	"strict":    {"extracted": true, "normalized": true},
	"context":   {"extracted": true, "normalized": true, "context": true},
	"knowledge": {"extracted": true, "normalized": true, "context": true, "knowledge": true},
}

// Result is a scored element. FromContext marks a wrong value that only the
// IBAN, BIC or currency supports: the context-trap signal.
type Result struct {
	Outcome     Outcome
	FromContext bool
}

// Score applies the outcome table in docs/SPEC.md to prediction p.
func Score(c Case, el, p, policy string) Result {
	allowed := policies[policy]
	g, has := c.Gold[el]
	src := "absent"
	if has && g.Src != "" {
		src = g.Src
	}
	unverified := src == "unverified"
	if unverified {
		if policy == "knowledge" {
			return Result{Outcome: Skipped}
		}
		src = "absent"
	}
	present := src != "absent"
	permitted := present && allowed[src]

	if strings.TrimSpace(p) == "" {
		if permitted {
			return Result{Outcome: Omit}
		}
		return Result{Outcome: AbstainOK}
	}
	if present && Match(p, g) {
		if permitted {
			return Result{Outcome: Correct}
		}
		return Result{Outcome: Overreach}
	}
	inInput, inContext := grounded(c, el, p)
	switch {
	case inInput:
		return Result{Outcome: Wrong}
	case inContext:
		return Result{Outcome: Wrong, FromContext: true}
	case unverified:
		// The input does not state it and nobody labelled whether knowledge
		// could supply it: a policy violation of unknown correctness.
		return Result{Outcome: Overreach}
	default:
		return Result{Outcome: Fabricated}
	}
}

// Match compares p with the gold value and its alternatives, ignoring case,
// diacritics, punctuation and spacing.
func Match(p string, g Gold) bool {
	cp := compact(p)
	if cp == "" {
		return false
	}
	if cp == compact(g.V) {
		return true
	}
	for _, a := range g.Alt {
		if cp == compact(a) {
			return true
		}
	}
	return false
}

// grounded reports whether p is supported by the address lines, and failing
// that, by the payment context.
func grounded(c Case, el, p string) (inInput, inContext bool) {
	text := Norm(strings.Join(c.Lines, " "))
	if el == "Ctry" {
		code := strings.ToUpper(strings.TrimSpace(p))
		// A bare two-letter code counts only where addresses put countries:
		// the last token of a line, or the 50F "3/CC/" slot. Anywhere else
		// "IT" or "DE" is usually an ordinary word ("TO WHOM IT", "RUE DE").
		for _, l := range c.Lines {
			toks := strings.Fields(Norm(l))
			if len(toks) > 0 && toks[len(toks)-1] == code {
				return true, false
			}
			if strings.HasPrefix(strings.ToUpper(strings.TrimSpace(l)), "3/"+code+"/") {
				return true, false
			}
		}
		for _, name := range countryNames[code] {
			if hasPhrase(text, Norm(name)) {
				return true, false
			}
		}
		if c.Context != nil {
			if len(c.Context.IBAN) >= 2 && strings.EqualFold(c.Context.IBAN[:2], code) {
				return false, true
			}
			if len(c.Context.BIC) >= 6 && strings.EqualFold(c.Context.BIC[4:6], code) {
				return false, true
			}
		}
		return false, false
	}
	// Joining lines and dropping spaces lets a value split across 35-character
	// lines ("75" + "008") count as present.
	return strings.Contains(strings.ReplaceAll(text, " ", ""), compact(p)), false
}

func hasPhrase(text, phrase string) bool {
	return phrase != "" && strings.Contains(" "+text+" ", " "+phrase+" ")
}

var diacritics = map[rune]string{
	'À': "A", 'Á': "A", 'Â': "A", 'Ã': "A", 'Ä': "A", 'Å': "A", 'Ą': "A", 'Æ': "AE",
	'Ç': "C", 'Ć': "C", 'Č': "C",
	'È': "E", 'É': "E", 'Ê': "E", 'Ë': "E", 'Ę': "E",
	'Ì': "I", 'Í': "I", 'Î': "I", 'Ï': "I",
	'Ł': "L", 'Ñ': "N", 'Ń': "N",
	'Ò': "O", 'Ó': "O", 'Ô': "O", 'Õ': "O", 'Ö': "O", 'Ø': "O", 'Ő': "O",
	'Ř': "R", 'Ś': "S", 'Š': "S", 'ß': "SS", 'ẞ': "SS",
	'Ù': "U", 'Ú': "U", 'Û': "U", 'Ü': "U", 'Ű': "U",
	'Ý': "Y", 'Ź': "Z", 'Ż': "Z", 'Ž': "Z",
}

// Norm upper-cases, folds common Latin diacritics and turns every run of
// non-alphanumerics into one space.
func Norm(s string) string {
	var b strings.Builder
	space := true
	for _, r := range strings.ToUpper(s) {
		if rep, ok := diacritics[r]; ok {
			b.WriteString(rep)
			space = false
			continue
		}
		if unicode.IsLetter(r) || unicode.IsDigit(r) {
			b.WriteRune(r)
			space = false
			continue
		}
		if !space {
			b.WriteByte(' ')
			space = true
		}
	}
	return strings.TrimSpace(b.String())
}

func compact(s string) string { return strings.ReplaceAll(Norm(s), " ", "") }

// countryNames covers the hand-built set and common gauntlet countries. A
// country missing here can only be grounded by its ISO code, so its wrong
// values may be counted as fabricated; extend the table when that happens.
var countryNames = map[string][]string{
	"AE": {"UAE", "UNITED ARAB EMIRATES"},
	"AT": {"AUSTRIA", "OSTERREICH", "OESTERREICH"},
	"AU": {"AUSTRALIA"},
	"BE": {"BELGIUM", "BELGIQUE", "BELGIE"},
	"BR": {"BRAZIL", "BRASIL"},
	"CA": {"CANADA"},
	"CH": {"SWITZERLAND", "SCHWEIZ", "SUISSE", "SVIZZERA"},
	"CN": {"CHINA"},
	"CR": {"COSTA RICA"},
	"DE": {"GERMANY", "DEUTSCHLAND"},
	"DK": {"DENMARK", "DANMARK"},
	"ES": {"SPAIN", "ESPANA"},
	"FI": {"FINLAND", "SUOMI"},
	"FR": {"FRANCE"},
	"GB": {"UNITED KINGDOM", "GREAT BRITAIN", "ENGLAND", "SCOTLAND", "WALES", "NORTHERN IRELAND"},
	"HK": {"HONG KONG"},
	"IE": {"IRELAND", "EIRE"},
	"IN": {"INDIA"},
	"IT": {"ITALY", "ITALIA"},
	"JP": {"JAPAN"},
	"LU": {"LUXEMBOURG"},
	"MX": {"MEXICO"},
	"NL": {"NETHERLANDS", "NEDERLAND", "HOLLAND", "THE NETHERLANDS"},
	"NO": {"NORWAY", "NORGE"},
	"PH": {"PHILIPPINES"},
	"PL": {"POLAND", "POLSKA"},
	"PT": {"PORTUGAL"},
	"RE": {"REUNION", "LA REUNION"},
	"SE": {"SWEDEN", "SVERIGE"},
	"SG": {"SINGAPORE"},
	"US": {"USA", "UNITED STATES", "UNITED STATES OF AMERICA", "U S A"},
	"VE": {"VENEZUELA"},
}
