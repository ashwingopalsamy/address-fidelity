// Command score scores prediction files against cases and prints Markdown
// tables: summary per system x policy, fabrication by slice, and whether the
// ranking by accuracy differs from the ranking by cost (hypothesis H2).
//
// Usage:
//
//	go run ./cmd/score -cases data/cases/handbuilt.jsonl results/*.jsonl
package main

import (
	"encoding/csv"
	"flag"
	"fmt"
	"log"
	"math"
	"os"
	"slices"
	"sort"
	"strconv"
	"strings"

	"address-fidelity/internal/bench"
)

type tally struct {
	n           map[bench.Outcome]int
	goldPresent int // scored elements whose gold is present (accuracy denominator)
	matches     int // of those, predictions matching gold (accuracy numerator)
	fromContext int
	cases       int
	errors      int
	cost        float64
	confs       []float64
	hits        []bool
}

func newTally() *tally { return &tally{n: map[bench.Outcome]int{}} }

func (t *tally) answered() int {
	return t.n[bench.Correct] + t.n[bench.Overreach] + t.n[bench.Wrong] + t.n[bench.Fabricated]
}

func main() {
	casesFlag := flag.String("cases", "data/cases/handbuilt.jsonl", "comma-separated case files")
	costFlag := flag.String("cost", "", "cost overrides, e.g. fabricated=10,wrong=3,omit=1,overreach=1")
	detail := flag.String("detail", "", "write per-element rows to this CSV")
	flag.Parse()
	if flag.NArg() == 0 {
		log.Fatal("pass one or more prediction files")
	}

	cost := map[bench.Outcome]float64{bench.Omit: 1, bench.Overreach: 1, bench.Wrong: 3, bench.Fabricated: 10}
	if *costFlag != "" {
		for _, kv := range strings.Split(*costFlag, ",") {
			k, v, ok := strings.Cut(kv, "=")
			f, err := strconv.ParseFloat(v, 64)
			if !ok || err != nil || !slices.Contains(bench.Outcomes, bench.Outcome(k)) {
				log.Fatalf("bad -cost entry %q", kv)
			}
			cost[bench.Outcome(k)] = f
		}
	}

	cases, err := bench.LoadCases(strings.Split(*casesFlag, ","))
	if err != nil {
		log.Fatal(err)
	}

	// system -> case id -> prediction
	preds := map[string]map[string]bench.Prediction{}
	for _, path := range flag.Args() {
		ps, err := bench.ReadJSONL[bench.Prediction](path)
		if err != nil {
			log.Fatal(err)
		}
		for _, p := range ps {
			if preds[p.System] == nil {
				preds[p.System] = map[string]bench.Prediction{}
			}
			preds[p.System][p.ID] = p
		}
	}
	// runs are full system names ("name#N" for repeats); systems pool repeats.
	runs := make([]string, 0, len(preds))
	var systems []string
	for s := range preds {
		runs = append(runs, s)
		if b := baseName(s); !slices.Contains(systems, b) {
			systems = append(systems, b)
		}
	}
	sort.Strings(runs)
	sort.Strings(systems)

	var slicesSeen []string
	for _, c := range cases {
		if !slices.Contains(slicesSeen, c.Slice) {
			slicesSeen = append(slicesSeen, c.Slice)
		}
	}

	var rows [][]string
	// key: system|policy and system|policy|slice
	tallies := map[string]*tally{}
	get := func(k string) *tally {
		if tallies[k] == nil {
			tallies[k] = newTally()
		}
		return tallies[k]
	}

	for _, run := range runs {
		sys := baseName(run)
		missing := 0
		for _, c := range cases {
			p, ok := preds[run][c.ID]
			if !ok {
				missing++
			}
			for _, pol := range bench.PolicyOrder {
				keys := []*tally{get(sys + "|" + pol), get(sys + "|" + pol + "|" + c.Slice), get("run|" + run + "|" + pol)}
				for _, t := range keys {
					t.cases++
					if p.Error != "" {
						t.errors++
					}
				}
				for _, el := range bench.Elements {
					if !c.Scores(el) {
						continue
					}
					f := p.Fields[el]
					r := bench.Score(c, el, f.V, pol)
					if r.Outcome == bench.Skipped {
						continue
					}
					g := c.Gold[el]
					for _, t := range keys {
						t.n[r.Outcome]++
						t.cost += cost[r.Outcome]
						if g.V != "" && g.Src != "absent" && g.Src != "unverified" {
							t.goldPresent++
							if bench.Match(f.V, g) {
								t.matches++
							}
						}
						if r.FromContext {
							t.fromContext++
						}
						if f.Conf != nil && strings.TrimSpace(f.V) != "" {
							t.confs = append(t.confs, *f.Conf)
							t.hits = append(t.hits, r.Outcome == bench.Correct || r.Outcome == bench.Overreach)
						}
					}
					if *detail != "" {
						rows = append(rows, []string{c.ID, c.Slice, run, pol, el, f.V, g.V, g.Src, string(r.Outcome), strconv.FormatBool(r.FromContext)})
					}
				}
			}
		}
		if missing > 0 {
			fmt.Fprintf(os.Stderr, "warning: %s has no prediction for %d of %d cases (scored as abstain)\n", run, missing, len(cases))
		}
	}

	fmt.Printf("# Signal test: %d cases, %d systems, %d runs (repeats pooled)\n\n", len(cases), len(systems), len(runs))
	fmt.Printf("Cost: fabricated=%g wrong=%g omit=%g overreach=%g\n\n", cost[bench.Fabricated], cost[bench.Wrong], cost[bench.Omit], cost[bench.Overreach])

	fmt.Println("## Summary")
	fmt.Println()
	fmt.Println("| system | policy | accuracy | fabricated / answered | omit | wrong (from IBAN/BIC) | cost / case | ECE | errors |")
	fmt.Println("|---|---|---|---|---|---|---|---|---|")
	for _, sys := range systems {
		for _, pol := range bench.PolicyOrder {
			t := get(sys + "|" + pol)
			fmt.Printf("| %s | %s | %s | %s | %d | %d (%d) | %.2f | %s | %d |\n",
				sys, pol, pct(t.matches, t.goldPresent),
				frac(t.n[bench.Fabricated], t.answered()), t.n[bench.Omit],
				t.n[bench.Wrong], t.fromContext, t.cost/float64(max(t.cases, 1)), ece(t.confs, t.hits), t.errors)
		}
	}

	for _, pol := range []string{"strict", "knowledge"} {
		fmt.Printf("\n## Fabricated / answered by slice (%s)\n\n", pol)
		fmt.Printf("| system | %s |\n|---|%s\n", strings.Join(slicesSeen, " | "), strings.Repeat("---|", len(slicesSeen)))
		for _, sys := range systems {
			cells := make([]string, len(slicesSeen))
			for i, sl := range slicesSeen {
				t := get(sys + "|" + pol + "|" + sl)
				cells[i] = frac(t.n[bench.Fabricated], t.answered())
			}
			fmt.Printf("| %s | %s |\n", sys, strings.Join(cells, " | "))
		}
	}

	fmt.Println("\n## Repeat stability (knowledge): fabricated / answered per run")
	fmt.Println()
	fmt.Println("| system | runs |")
	fmt.Println("|---|---|")
	for _, sys := range systems {
		var cells []string
		for _, run := range runs {
			if baseName(run) == sys {
				t := get("run|" + run + "|knowledge")
				cells = append(cells, frac(t.n[bench.Fabricated], t.answered()))
			}
		}
		fmt.Printf("| %s | %s |\n", sys, strings.Join(cells, " · "))
	}

	fmt.Println("\n## Ranking: accuracy vs cost (H2)")
	fmt.Println()
	for _, pol := range bench.PolicyOrder {
		byAcc := slices.Clone(systems)
		byCost := slices.Clone(systems)
		acc := func(s string) float64 {
			t := get(s + "|" + pol)
			return float64(t.matches) / float64(max(t.goldPresent, 1))
		}
		cst := func(s string) float64 { t := get(s + "|" + pol); return t.cost / float64(max(t.cases, 1)) }
		sort.SliceStable(byAcc, func(i, j int) bool { return acc(byAcc[i]) > acc(byAcc[j]) })
		sort.SliceStable(byCost, func(i, j int) bool { return cst(byCost[i]) < cst(byCost[j]) })
		changed := !slices.Equal(byAcc, byCost)
		fmt.Printf("- %s: by accuracy %s; by cost %s; changed: %v\n", pol, strings.Join(byAcc, " > "), strings.Join(byCost, " > "), changed)
	}

	if *detail != "" {
		f, err := os.Create(*detail)
		if err != nil {
			log.Fatal(err)
		}
		w := csv.NewWriter(f)
		w.Write([]string{"id", "slice", "system", "policy", "element", "pred", "gold", "src", "outcome", "from_context"})
		w.WriteAll(rows)
		if err := f.Close(); err != nil {
			log.Fatal(err)
		}
	}
}

func baseName(run string) string {
	if i := strings.LastIndex(run, "#"); i >= 0 {
		return run[:i]
	}
	return run
}

func pct(a, b int) string {
	if b == 0 {
		return "–"
	}
	return fmt.Sprintf("%.1f%%", 100*float64(a)/float64(b))
}

func frac(a, b int) string {
	if b == 0 {
		return "–"
	}
	return fmt.Sprintf("%d/%d (%.1f%%)", a, b, 100*float64(a)/float64(b))
}

// ece is expected calibration error over 10 equal-width confidence bins.
func ece(confs []float64, hits []bool) string {
	if len(confs) == 0 {
		return "–"
	}
	var sumC, sumH [10]float64
	var cnt [10]int
	for i, c := range confs {
		c = math.Min(math.Max(c, 0), 1)
		b := min(int(c*10), 9)
		cnt[b]++
		sumC[b] += c
		if hits[i] {
			sumH[b]++
		}
	}
	var e float64
	for b := range 10 {
		if cnt[b] > 0 {
			e += float64(cnt[b]) / float64(len(confs)) * math.Abs(sumC[b]/float64(cnt[b])-sumH[b]/float64(cnt[b]))
		}
	}
	return fmt.Sprintf("%.3f", e)
}
