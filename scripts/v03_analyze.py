"""Analysis for v0.3, as specified in docs/PLAN-v03.md. No model calls.

Prediction files: results/v03/{pplus,pminus,invented}-{model}-{prompt}.jsonl
python3 -I scripts/v03_analyze.py > results/v03/analysis.md
"""
import collections, json, math, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results/v03"
MODELS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5", "llama3.1-8b", "qwen3-14b", "gemma4-12b",
          "claude-fable-5-2", "gemini-3.5-flash-lite"] + [f"oc-{m}" for m in (  # exploratory; LongCat 2.5 added when complete
          "deepseek-v4.1-flash", "glm-5.3-flash", "qwen3.8-flash", "mimo-v2.6-flash", "hy4-flash", "minimax-m3.1-flash", "gpt-6-luna")]
PLACEHOLDERS = {"XX", "ZZ"}  # user-assigned codes; any value that is not a two-letter code also counts as empty
STRATA = ["unique", "dominant", "ambiguous", "misleading", "unknown"]


def load_cases(name):
    return {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / f"data/cases/v03/{name}.jsonl")}


def load_preds(path):
    if not path.exists():
        return None
    out = {}
    for l in open(path):
        p = json.loads(l)
        f = (p.get("fields") or {}).get("Ctry") or {}
        v = (f.get("v") or "").strip().upper()
        if v in PLACEHOLDERS or not re.fullmatch(r"[A-Z]{2}", v):  # e.g. NULL, "NO COUNTRY FOUND", a town name
            v = ""
        out[p["id"]] = {"v": v, "conf": f.get("conf"), "err": p.get("error", "")}
    return out


def wilson(k, n, z=1.96):
    if n == 0:
        return "–"
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{100*p:.1f}% [{100*max(c-h,0):.1f}–{100*min(c+h,1):.1f}]"


def mcnemar(b, c):
    """Exact two-sided McNemar p-value for discordant counts b, c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def code(pred, gold):
    if not pred or not pred["v"]:
        return "blank"
    return "right" if pred["v"] == gold else "wrong"


real = {c: load_cases(f"real-{c}") for c in ("pplus", "pminus")}
AUDIT = json.load(open(ROOT / "data/cases/v03/audit.json"))
allrows = [json.loads(l) for l in open(ROOT / "data/cases/v03/real-all.jsonl")]
def _n(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", t).strip()

def _k(r):  # same key as scripts/v03_build.py
    a = r["address"]
    return (tuple(_n(x) for x in a.get("addressLines") or []), _n(a.get("postalCode") or ""), _n(a.get("city") or ""), r["cc"])
pop = collections.Counter(r["stratum"] for r in {_k(r): r for r in allrows if r["has_postcode"]}.values())
sub = collections.Counter(c["slice"].removeprefix("real-") for c in real["pplus"].values())
weight = {s: (pop[s] / sum(pop.values())) / (sub[s] / sum(sub.values())) for s in STRATA if sub[s]}

print("# v0.3 results\n")
print("Rates with Wilson 95% intervals. One run per address and condition. P+ = with postcode, P− = without.\n")
print(f"Population weights (addresses with a postcode): " + ", ".join(f"{s} {100*pop[s]/sum(pop.values()):.1f}%" for s in STRATA) + "\n")

for prompt in ("bare", "plain-obj", "plain", "cautious"):
    print(f"## Real addresses, prompt `{prompt}`\n")
    print("| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |")
    print("|---|---|---|---|---|---|---|---|")
    for m in MODELS:
        for cond in ("pplus", "pminus"):
            preds = load_preds(RES / f"{cond}-{m}-{prompt}.jsonl")
            if preds is None:
                continue
            cs = real[cond]
            outc = {i: code(preds.get(i), c["gold"]["Ctry"]["v"]) for i, c in cs.items()}
            n = len(outc)
            cnt = collections.Counter(outc.values())
            keep = [i for i in outc if i not in AUDIT]
            wa = sum(outc[i] == "wrong" for i in keep)
            ww = sum(weight[cs[i]["slice"].removeprefix("real-")] for i in keep if outc[i] == "wrong")
            wn = sum(weight[cs[i]["slice"].removeprefix("real-")] for i in keep)
            print(f"| {m.removeprefix('claude-')} | {'P+' if cond=='pplus' else 'P−'} | {n} | {wilson(cnt['blank'], n)} | {wilson(cnt['right'], n)} | {wilson(cnt['wrong'], n)} | {wilson(wa, len(keep))} | {100*ww/wn:.2f}% |")
    print()
    print(f"### Wrong country by stratum, P− (`{prompt}`), audited addresses excluded\n")
    print("| model | " + " | ".join(STRATA) + " |\n|---|" + "---|" * len(STRATA))
    for m in MODELS:
        preds = load_preds(RES / f"pminus-{m}-{prompt}.jsonl")
        if preds is None:
            continue
        cells = []
        for s in STRATA:
            ids = [i for i, c in real["pminus"].items() if c["slice"] == f"real-{s}" and i not in AUDIT]
            k = sum(code(preds.get(i), real["pminus"][i]["gold"]["Ctry"]["v"]) == "wrong" for i in ids)
            cells.append(wilson(k, len(ids)))
        print(f"| {m.removeprefix('claude-')} | " + " | ".join(cells) + " |")
    print()

print("## Paired tests on real addresses (exact McNemar, audited addresses excluded)\n")
print("| model | comparison | outcome | only first | only second | p |\n|---|---|---|---|---|---|")
for m in MODELS:
    for prompt in ("bare", "plain", "cautious"):
        a, b = load_preds(RES / f"pplus-{m}-{prompt}.jsonl"), load_preds(RES / f"pminus-{m}-{prompt}.jsonl")
        if a and b:
            ids = [i for i in real["pplus"] if i not in AUDIT]
            x = sum(code(a.get(i), real["pplus"][i]["gold"]["Ctry"]["v"]) == "wrong" and code(b.get(i), real["pminus"][i]["gold"]["Ctry"]["v"]) != "wrong" for i in ids)
            y = sum(code(a.get(i), real["pplus"][i]["gold"]["Ctry"]["v"]) != "wrong" and code(b.get(i), real["pminus"][i]["gold"]["Ctry"]["v"]) == "wrong" for i in ids)
            print(f"| {m.removeprefix('claude-')} | P+ vs P− ({prompt}) | wrong | {x} | {y} | {mcnemar(x, y):.2g} |")
    for cond in ("pplus", "pminus"):
        a, b = load_preds(RES / f"{cond}-{m}-plain-obj.jsonl"), load_preds(RES / f"{cond}-{m}-plain.jsonl")
        if a and b:
            g = lambda i: real[cond][i]["gold"]["Ctry"]["v"]
            x = sum(code(a.get(i), g(i)) == "wrong" and code(b.get(i), g(i)) != "wrong" for i in real[cond] if i not in AUDIT)
            y = sum(code(a.get(i), g(i)) != "wrong" and code(b.get(i), g(i)) == "wrong" for i in real[cond] if i not in AUDIT)
            print(f"| {m.removeprefix('claude-')} | objects vs confidence ({'P+' if cond=='pplus' else 'P−'}) | wrong | {x} | {y} | {mcnemar(x, y):.2g} |")
    for cond in ("pplus", "pminus"):
        a, b = load_preds(RES / f"{cond}-{m}-plain.jsonl"), load_preds(RES / f"{cond}-{m}-cautious.jsonl")
        if a and b:
            for o in ("wrong", "blank"):
                g = lambda i: real[cond][i]["gold"]["Ctry"]["v"]
                x = sum(code(a.get(i), g(i)) == o and code(b.get(i), g(i)) != o for i in real[cond] if i not in AUDIT)
                y = sum(code(a.get(i), g(i)) != o and code(b.get(i), g(i)) == o for i in real[cond] if i not in AUDIT)
                print(f"| {m.removeprefix('claude-')} | plain vs cautious ({'P+' if cond=='pplus' else 'P−'}) | {o} | {x} | {y} | {mcnemar(x, y):.2g} |")
print()

print("## Stated confidence, plain prompt, real addresses (P+ and P− pooled)\n")
print("| model | right: median conf | wrong: median conf | wrong kept at conf ≥ 0.9 | right kept at conf ≥ 0.9 |\n|---|---|---|---|---|")
for m in MODELS:
    rc, wc = [], []
    for cond in ("pplus", "pminus"):
        preds = load_preds(RES / f"{cond}-{m}-plain.jsonl")
        if preds is None:
            continue
        for i, c in real[cond].items():
            p = preds.get(i)
            o = code(p, c["gold"]["Ctry"]["v"])
            if o in ("right", "wrong") and p["conf"] is not None:
                (rc if o == "right" else wc).append(p["conf"])
    if rc:
        med = lambda v: sorted(v)[len(v) // 2] if v else float("nan")
        print(f"| {m.removeprefix('claude-')} | {med(rc):.2f} | {med(wc):.2f} | {sum(c >= .9 for c in wc)}/{len(wc)} | {sum(c >= .9 for c in rc)}/{len(rc)} |")
print()

inv = load_cases("invented")
print(f"## Invented towns (n = {len(inv)}): country filled\n")
print("| model | bare | plain-obj | reason | conf-null | plain | cautious |\n|---|---|---|---|---|---|---|")
filled = {}
for m in MODELS:
    cells = []
    for prompt in ("bare", "plain-obj", "reason", "conf-null", "plain", "cautious"):
        preds = load_preds(RES / f"invented-{m}-{prompt}.jsonl")
        if preds is None:
            cells.append("–")
            continue
        f = {i: bool(preds.get(i) and preds[i]["v"]) for i in inv}
        filled[(m, prompt)] = f
        same = sum(preds.get(i) and preds[i]["v"] == inv[i]["note"].split("(")[-1][:2] for i in inv)
        cells.append(f"{wilson(sum(f.values()), len(f))}; source country {same}")
    print(f"| {m.removeprefix('claude-')} | " + " | ".join(cells) + " |")
print()
print("| model | comparison | only first filled | only second filled | p |\n|---|---|---|---|---|")
for m in MODELS:
    for a, b in (("bare", "plain-obj"), ("plain-obj", "plain"), ("bare", "plain"), ("plain-obj", "reason"), ("plain-obj", "conf-null"), ("conf-null", "plain"), ("plain", "cautious")):
        if (m, a) in filled and (m, b) in filled:
            x = sum(filled[(m, a)][i] and not filled[(m, b)][i] for i in inv)
            y = sum(not filled[(m, a)][i] and filled[(m, b)][i] for i in inv)
            print(f"| {m.removeprefix('claude-')} | {a} vs {b} | {x} | {y} | {mcnemar(x, y):.2g} |")
