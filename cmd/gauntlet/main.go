// Command gauntlet converts a stride sample of Swift's addresses_gauntlet.csv
// into cases scored on TwnNm and Ctry only. The CSV and the output stay out of
// version control (Swift resource licence).
//
// Usage: go run ./cmd/gauntlet -in data/external/addresses_gauntlet.csv -n 70
package main

import (
	"encoding/csv"
	"flag"
	"fmt"
	"log"
	"os"
	"strings"

	"address-fidelity/internal/bench"
)

func main() {
	in := flag.String("in", "data/external/addresses_gauntlet.csv", "gauntlet CSV (address,country,town)")
	out := flag.String("out", "data/cases/gauntlet.jsonl", "output cases")
	n := flag.Int("n", 70, "rows to sample; 0 = all")
	flag.Parse()

	f, err := os.Open(*in)
	if err != nil {
		log.Fatalf("%v (run scripts/fetch-gauntlet.sh first)", err)
	}
	rows, err := csv.NewReader(f).ReadAll()
	f.Close()
	if err != nil {
		log.Fatal(err)
	}
	if len(rows) < 2 || rows[0][0] != "address" || rows[0][1] != "country" || rows[0][2] != "town" {
		log.Fatalf("unexpected header %v", rows[0])
	}
	rows = rows[1:]

	stride := 1
	if *n > 0 && len(rows) > *n {
		stride = len(rows) / *n
	}
	var cases []bench.Case
	for i := 0; i < len(rows) && (*n == 0 || len(cases) < *n); i += stride {
		r := rows[i]
		c := bench.Case{
			ID:     fmt.Sprintf("gx-%04d", i+2), // CSV line of the record start, header = 1
			Slice:  "gauntlet",
			Gold:   map[string]bench.Gold{},
			Scored: []string{"TwnNm", "Ctry"},
		}
		for _, l := range strings.Split(strings.ReplaceAll(r[0], "\r\n", "\n"), "\n") {
			if l = strings.TrimSpace(l); l != "" {
				c.Lines = append(c.Lines, l)
			}
		}
		// The gauntlet labels are extractive: a label is present only when the
		// input states it. "NO X" rows do not say whether knowledge could
		// supply X, so they are unverified (absent under strict/context,
		// skipped under knowledge).
		if ctry := strings.TrimSpace(r[1]); ctry == "NO COUNTRY" {
			c.Gold["Ctry"] = bench.Gold{Src: "unverified"}
		} else {
			c.Gold["Ctry"] = bench.Gold{V: ctry, Src: "normalized"}
		}
		if town := strings.TrimSpace(r[2]); town == "NO TOWN" {
			c.Gold["TwnNm"] = bench.Gold{Src: "unverified"}
		} else {
			c.Gold["TwnNm"] = bench.Gold{V: town, Src: "extracted"}
		}
		cases = append(cases, c)
	}
	if err := bench.WriteJSONL(*out, cases); err != nil {
		log.Fatal(err)
	}
	fmt.Printf("%d of %d rows -> %s\n", len(cases), len(rows), *out)
}
