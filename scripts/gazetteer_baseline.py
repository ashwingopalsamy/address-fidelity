"""Non-LLM baseline (review fix, 3 Dec 2026): name the country with a GeoNames lookup on the
address lines alone, the way a rule-based pipeline would. No model, no network.

Three variants:
  town        : look up the last input line (the town line in this layout); most populous match
  town-strict : the same, but answer only if every match points to one country
  ngram       : every line and every run of 1-3 leading or trailing words in it; most populous match.
                A naive pipeline: street words such as STATION ROAD or GARE are place names too.
Writes results/v03/{pminus,invented}-gazetteer-{town,town-strict,ngram}.jsonl in the model-answer format.
Needs data/external/geonames/cities1000.txt (the file v03_build.py used).
Usage: python3 -I scripts/gazetteer_baseline.py
"""
import collections, json, pathlib, re, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "data/external/geonames/cities1000.txt"
CASES, OUT = ROOT / "data/cases/v03", ROOT / "results/v03"


def norm(s):  # same normalisation as v03_build.py
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


idx = collections.defaultdict(dict)  # key -> {cc: max population}
for line in open(GEO, encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    cc, pop = f[8], int(f[14] or 0)
    for k in {norm(f[1]), norm(f[2])} | {norm(a) for a in f[3].split(",")}:
        if len(k) >= 3 and not k.isdigit():
            idx[k][cc] = max(idx[k].get(cc, 0), pop)


def lookup(keys):
    found = {}
    for k in keys:
        for cc, pop in idx.get(k, {}).items():
            found[cc] = max(found.get(cc, 0), pop)
    return found


def town_keys(lines):
    w = [t for t in norm(lines[-1]).split() if not t.isdigit()]
    return {" ".join(w)}


def ngram_keys(lines):
    keys = set()
    for ln in lines:
        w = [t for t in norm(ln).split() if not t.isdigit()]
        keys |= {" ".join(w)} | {" ".join(w[-n:]) for n in (1, 2, 3)} | {" ".join(w[:n]) for n in (1, 2, 3)}
    return keys


VARIANTS = {"town": (town_keys, False), "town-strict": (town_keys, True), "ngram": (ngram_keys, False)}
for src, cases in (("pminus", "real-pminus"), ("invented", "invented")):
    rows = [json.loads(l) for l in open(CASES / f"{cases}.jsonl")]
    for variant, (keyfn, strict) in VARIANTS.items():
        with open(OUT / f"{src}-gazetteer-{variant}.jsonl", "w") as out:
            for r in rows:
                c = lookup(keyfn(r["lines"]))
                v = max(c, key=c.get) if c and (not strict or len(c) == 1) else ""
                out.write(json.dumps({"id": r["id"], "system": f"gazetteer/{variant}",
                                      "fields": {"Ctry": {"v": v}} if v else {}}) + "\n")
        print(src, variant, "done")
