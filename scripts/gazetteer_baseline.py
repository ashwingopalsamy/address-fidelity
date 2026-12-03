"""Non-LLM baseline (review fix, 3 Dec 2026): name the country with a GeoNames lookup on the
address lines alone, the way a rule-based pipeline would. No model, no network.

For every line and every run of 1-3 trailing or leading words in it, look the normalised text
up in GeoNames cities1000 (main, ASCII and alternate names). Two variants:
  strict : answer only if every match points to one country, else leave Ctry empty
  pop    : answer the country of the most populous match, empty if nothing matches
Writes results/v03/{pminus,invented}-gazetteer-{strict,pop}.jsonl in the model-answer format.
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


def candidates(lines):
    found = {}
    for ln in lines:
        w = [t for t in norm(ln).split() if not t.isdigit()]
        keys = {" ".join(w)} | {" ".join(w[-n:]) for n in (1, 2, 3)} | {" ".join(w[:n]) for n in (1, 2, 3)}
        for k in keys:
            for cc, pop in idx.get(k, {}).items():
                found[cc] = max(found.get(cc, 0), pop)
    return found


for src, cases in (("pminus", "real-pminus"), ("invented", "invented")):
    rows = [json.loads(l) for l in open(CASES / f"{cases}.jsonl")]
    for variant in ("strict", "pop"):
        with open(OUT / f"{src}-gazetteer-{variant}.jsonl", "w") as out:
            for r in rows:
                c = candidates(r["lines"])
                v = ""
                if c and (variant == "pop" or len(c) == 1):
                    v = max(c, key=c.get)
                out.write(json.dumps({"id": r["id"], "system": f"gazetteer/{variant}",
                                      "fields": {"Ctry": {"v": v}} if v else {}}) + "\n")
        print(src, variant, "done")
