"""Generate every number, table and figure-data file used by paper/main.tex.

Reads the committed cases and results; no model calls. Writes paper/generated/.
python3 -I scripts/paper_data.py
"""
import collections, json, math, pathlib, random, re, statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES, CASES, OUT = ROOT / "results/v03", ROOT / "data/cases/v03", ROOT / "paper/generated"
OUT.mkdir(parents=True, exist_ok=True)
# ---------------------------------------------------------------- model registry
# ONE order, colour key and grouping for every table and figure in the paper.
# Group (cat) = closed frontier, open-weight (hosted) or local; colour = the lab; within a group, Claude
# first by vendor size, then labs in alphabetical order. Serve = how it was called (fixes settings).
# Tier is the vendor's own size or speed label: we do not rank capability across vendors.
# Colours are defined in paper/afstyle.sty.
#        id                         label        display                  lab          serve     tier          fill         edge          planned cat
REG = [("claude-opus-5-5",          "Opus",      "Opus 5.5",              "Anthropic", "claude", "largest",    "cOpus",     "cOpus",      True,  "closed"),
       ("claude-sonnet-5-5",        "Sonnet",    "Sonnet 5.5",            "Anthropic", "claude", "middle",     "cSonnet",   "cSonnet",    True,  "closed"),
       ("claude-haiku-5-5",         "Haiku",     "Haiku 5.5",             "Anthropic", "claude", "smallest",   "cHaiku",    "cHaikuEdge", True,  "closed"),
       ("claude-fable-5-2",         "Fable",     "Fable 5.2",             "Anthropic", "claude", "not stated", "cFable",    "cFable",     False, "closed"),
       ("oc-qwen3.8-flash",         "QwenFlash", "Qwen 3.8 Flash",        "Alibaba",   "oc",     "Flash",      "cAlibaba",  "cAlibaba",   False, "closed"),
       ("gemini-3.5-flash-lite",    "Gemini",    "Gemini 3.5 Flash-Lite", "Google",    "gemini", "Flash-Lite", "cGoogle",   "cGoogle",    False, "closed"),
       ("oc-gpt-6-luna",            "Luna",      "GPT-6 Luna",            "OpenAI",    "oc",     "Luna",       "cOpenAI",   "cOpenAI",    False, "closed"),
       ("oc-deepseek-v4.1-flash",   "DeepSeek",  "DeepSeek V4.1 Flash",   "DeepSeek",  "oc",     "Flash",      "cDeepSeek", "cDeepSeek",  False, "open"),
       ("oc-longcat-2.5",           "LongCat",   "LongCat 2.5",           "Meituan",   "oc",     "not stated", "cMeituan",  "cMeituan",   False, "open"),
       ("oc-minimax-m3.1-flash",    "MiniMax",   "MiniMax M3.1 Flash",    "MiniMax",   "oc",     "Flash",      "cMiniMax",  "cMiniMax",   False, "open"),
       ("oc-hy4-flash",             "Hy",        "Hy4 Flash",             "Tencent",   "oc",     "Flash",      "cTencent",  "cTencent",   False, "open"),
       ("oc-mimo-v2.6-flash",       "MiMo",      "MiMo V2.6 Flash",       "Xiaomi",    "oc",     "Flash",      "cXiaomi",   "cXiaomi",    False, "open"),
       ("oc-glm-5.3-flash",         "GLM",       "GLM 5.3 Flash",         "Zhipu",     "oc",     "Flash",      "cZhipu",    "cZhipu",     False, "open"),
       ("qwen3-14b",                "Qwen",      "Qwen3 14B",             "Alibaba",   "local",  "14B",        "cAlibaba",  "cAlibaba",   False, "local"),
       ("gemma4-12b",               "Gemma",     "Gemma 4 12B",           "Google",    "local",  "12B",        "cGoogle",   "cGoogle",    False, "local"),
       ("llama3.1-8b",              "Llama",     "Llama 3.1 8B",          "Meta",      "local",  "8B",         "cMeta",     "cMeta",      True,  "local")]
# cat = what the paper groups by: are the weights public, and where did the model run.
# Weight status checked on Hugging Face, 3 Dec 2026: the open group and LongCat 2.5 publish weights;
# Qwen 3.8 Flash (the API model; only Qwen3.8-Flash-Next is published), GPT-6 Luna and Gemini do not.
CATNAME = {"closed": "Closed frontier models", "open": "Open-weight models", "local": "Local models"}
CATLONG = {"closed": ("Closed frontier models", "weights not released"),
           "open": ("Open-weight models", "weights released, served by a hosted gateway"),
           "local": ("Local models", "small open weights, 4-bit, run on a laptop")}
SERVED = {"claude": "Anthropic API", "oc": "OpenCode Go", "gemini": "Gemini API", "local": "Ollama"}
DISPLAY = {r[1]: r[2] for r in REG}
LAB, SERVE, TIER, FILL, EDGE, PLANNED, GROUP = ({r[1]: r[k] for r in REG} for k in (3, 4, 5, 6, 7, 8, 9))
RANK = {r[1]: k for k, r in enumerate(REG)}


def _lines(f):
    return sum(1 for _ in open(f)) if f.exists() else 0


# a model enters the paper only once its four core invented-town runs are complete (108 towns each)
INCLUDED = [(r[0], r[1]) for r in REG if all(max(_lines(RES / f"invented-{r[0]}-{p}.jsonl"), _lines(RES / f"invented-{r[0]}-{p}-r1.jsonl")) >= 108
                                              for p in ("bare", "plain-obj", "plain", "cautious"))]
PENDING = [r[2] for r in REG if (r[0], r[1]) not in INCLUDED]
CLAUDE = [("claude-opus-5-5", "Opus"), ("claude-sonnet-5-5", "Sonnet"), ("claude-haiku-5-5", "Haiku")]
MODELS = CLAUDE + [("llama3.1-8b", "Llama")]  # the planned design: cutoffs and confidence signal
FABLE, LLAMA, GEMINI = ("claude-fable-5-2", "Fable"), ("llama3.1-8b", "Llama"), ("gemini-3.5-flash-lite", "Gemini")
LOCAL = [(r[0], r[1], r[2]) for r in REG if r[4] == "local" and r[1] != "Llama"]
OC = [(r[0], r[1], r[2]) for r in REG if r[4] == "oc"]
OPEN = [(m, l) for m, l in INCLUDED if SERVE[l] in ("local", "oc") and l != "Llama"]
INV_MODELS = INCLUDED
REAL_MODELS = [(m, l) for m, l in INCLUDED if l != "Gemini"]


def tname(l):
    """Model name as it appears in every table: the lab's colour key, then the name."""
    return f"\\msw{{{FILL[l]}}}{{{EDGE[l]}}}\\,{DISPLAY[l]}"


def sg(x, d):
    """Signed number for LaTeX text: +1.2 / $-$1.2 (a true minus, not a hyphen)."""
    v = round(x, d) + 0.0
    t = f"{abs(v):.{d}f}"
    return f"$-${t}" if v < 0 and float(t) != 0 else f"+{t}"


def grouped(body, ncol, names=CATNAME):
    """body: (label, row) pairs in registry order. Adds a group header where the group changes (when the
    table spans several groups) and a little space between models that take several rows."""
    multi_group = len({GROUP[l] for l, _ in body}) > 1
    multi_row = len({l for l, _ in body}) < len(body)
    out, lastg, lastl = [], None, None
    for l, row in body:
        if lastl is not None and l != lastl:
            if GROUP[l] != lastg and multi_group:
                out.append("\\addlinespace[3pt]")
            elif multi_row:
                out.append("\\addlinespace[2pt]")
        if multi_group and GROUP[l] != lastg:
            name, desc = names[GROUP[l]] if isinstance(names[GROUP[l]], tuple) else (names[GROUP[l]], "")
            out.append(f"\\grouphead{{{ncol}}}{{{name}}}{{{desc}}} \\\\")
        lastg, lastl = GROUP[l], l
        out.append(row)
    return out


def layout(labels):
    """y position of each model row in a dot-plot or heatmap, top to bottom in registry order, with one
    header row per group (when there are several groups). Returns ({label: y}, [(y, group name)], rows)."""
    groups = [g for g in CATNAME if any(GROUP[l] == g for l in labels)]
    total = len(labels) + (len(groups) if len(groups) > 1 else 0)
    ys, heads, y, lastg = {}, [], total - 1, None
    for l in labels:
        if len(groups) > 1 and GROUP[l] != lastg:
            heads.append((y, CATNAME[GROUP[l]]))
            y -= 1
        ys[l], lastg = y, GROUP[l]
        y -= 1
    return ys, heads, total


def rows_tex(name, labels):
    """Row positions, labels, colours and group headers for a figure, from layout()."""
    ys, heads, total = layout(labels)
    asc = sorted(labels, key=lambda l: ys[l])
    out = ["% Generated by scripts/paper_data.py. Do not edit.",
           f"\\def\\{name}rows{{{total}}}",
           f"\\def\\{name}ticks{{" + ",".join(str(ys[l]) for l in asc) + "}",
           f"\\def\\{name}labels{{" + ",".join(DISPLAY[l] for l in asc) + "}",
           f"\\def\\{name}draw#1{{" + "".join(f"#1{{{ys[l]}}}{{{FILL[l]}}}{{{EDGE[l]}}}" for l in labels) + "}",
           f"\\def\\{name}groups{{" + "".join(f"\\figgroup{{{y}}}{{{g}}}" for y, g in heads) + "}"]
    (OUT / f"fig_{name}_rows.tex").write_text("\n".join(out) + "\n")
    return ys


STRATA = ["unique", "dominant", "ambiguous", "misleading", "unknown"]
AUDIT = json.load(open(CASES / "audit.json"))
B, SEED = 2000, 20261202
macros = {}


def mac(name, value):
    assert re.fullmatch(r"[A-Za-z]+", name), name
    macros[name] = value


def pct(x, d=1):
    return f"{100 * x:.{d}f}"


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(c - h, 0), min(c + h, 1)


def country_of(i, cases):
    return cases[i]["gold"]["Ctry"]["v"] if i.startswith("g-") else i.split("-")[1]


def cluster_boot(ids, stat, country, reps=B, seed=SEED):
    """95% percentile interval of stat(ids) resampling countries with replacement."""
    rng = random.Random(seed)
    by = collections.defaultdict(list)
    for i in ids:
        by[country(i)].append(i)
    keys = sorted(by)
    vals = []
    for _ in range(reps):
        sample = [i for k in (rng.choice(keys) for _ in keys) for i in by[k]]
        vals.append(stat(sample))
    vals.sort()
    return vals[int(0.025 * reps)], vals[int(0.975 * reps) - 1]


def ctry(p):
    f = (p.get("fields") or {}).get("Ctry") or {}
    v = (f.get("v") or "").strip().upper()
    if v in ("XX", "ZZ") or not re.fullmatch(r"[A-Z]{2}", v):
        v = ""
    return v, f.get("conf")


def load(path):
    if not path.exists():
        return None
    return {json.loads(l)["id"]: ctry(json.loads(l)) for l in open(path)}


real = {c: {json.loads(l)["id"]: json.loads(l) for l in open(CASES / f"real-{c}.jsonl")} for c in ("pplus", "pminus")}
inv = {json.loads(l)["id"]: json.loads(l) for l in open(CASES / "invented.jsonl")}
gold = {i: c["gold"]["Ctry"]["v"] for i, c in real["pplus"].items()}
stratum = {i: c["slice"].removeprefix("real-") for i, c in real["pplus"].items()}
ids_all = sorted(real["pplus"])
ids_ok = [i for i in ids_all if i not in AUDIT]
rc = lambda i: gold[i]

# ---------------------------------------------------------------- prevalence
rows = [json.loads(l) for l in open(CASES / "real-all.jsonl")]
def _norm(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", t).strip()

def akey(r):  # same key as scripts/v03_build.py
    a = r["address"]
    return (tuple(_norm(x) for x in a.get("addressLines") or []), _norm(a.get("postalCode") or ""), _norm(a.get("city") or ""), r["cc"])
distinct = list({akey(r): r for r in rows}.values())
mac("nRecords", f"{len(rows):,}")
mac("nDistinct", f"{len(distinct):,}")
mac("nCountries", str(len({r['cc'] for r in rows})))
mac("nSubset", str(len(ids_all)))
mac("nSubsetOk", str(len(ids_ok)))
mac("nInvented", str(len(inv)))
mac("nInvCountries", str(len({i.split('-')[1] for i in inv})))
prev = collections.Counter(r["stratum"] for r in distinct)
for s in STRATA:
    mac(f"prev{s.capitalize()}", pct(prev[s] / len(distinct)))
mac("nMisleadingOk", str(sum(1 for i in ids_ok if stratum[i] == "misleading")))
pop_pc = collections.Counter(r["stratum"] for r in {akey(r): r for r in rows if r["has_postcode"]}.values())
W = {s: pop_pc[s] / sum(pop_pc.values()) for s in STRATA}

# ------------------------------------------------- real addresses: outcomes
PROMPTS = [("bare", "Bare"), ("plain-obj", "Objects"), ("plain", "Confidence"), ("cautious", "Cautious")]
def outcome(pred, i):
    v = pred.get(i, ("", None))[0]
    return "blank" if not v else ("right" if v == rc(i) else "wrong")

def reweighted(pred, ids):
    by = collections.defaultdict(list)
    for i in ids:
        by[stratum[i]].append(outcome(pred, i) == "wrong")
    return sum(W[s] * (sum(v) / len(v)) for s, v in by.items() if v)

def strat_boot(pred, ids, reps=B):
    rng = random.Random(SEED)
    by = collections.defaultdict(list)
    for i in ids:
        by[stratum[i]].append(outcome(pred, i) == "wrong")
    vals = []
    for _ in range(reps):
        vals.append(sum(W[s] * (sum(rng.choice(v) for _ in v) / len(v)) for s, v in by.items() if v))
    vals.sort()
    return vals[int(0.025 * reps)], vals[int(0.975 * reps) - 1]

def strat_wilson(pred, ids):
    """Weighted combination of per-stratum Wilson limits (conservative)."""
    by = collections.defaultdict(list)
    for i in ids:
        by[stratum[i]].append(outcome(pred, i) == "wrong")
    lo = sum(W[s] * wilson(sum(v), len(v))[1] for s, v in by.items() if v)
    hi = sum(W[s] * wilson(sum(v), len(v))[2] for s, v in by.items() if v)
    return lo, hi

tab = ["\\begin{tabular}{llrrrr}", "\\toprule",
       "Model & Prompt & \\multicolumn{2}{c}{Wrong country (\\%)} & \\multicolumn{2}{c}{Left blank (\\%)} \\\\",
       "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}", " & & with postcode & without & with postcode & without \\\\", "\\midrule"]
rw_cells, body = {}, []
for m, label in [x for x in REAL_MODELS if x in CLAUDE + [FABLE, LLAMA]]:
    first = True
    for p, plabel in PROMPTS:
        cells = []
        preds = {c: load(RES / f"{c}-{m}-{p}.jsonl") for c in ("pplus", "pminus")}
        if preds["pminus"] is None:
            continue
        for kind in ("wrong", "blank"):
            for c in ("pplus", "pminus"):
                if preds[c] is None:
                    cells.append("--")
                    continue
                k = sum(outcome(preds[c], i) == kind for i in ids_all)
                cells.append(pct(k / len(ids_all)))
        body.append((label, f"{tname(label) if first else ''} & {plabel} & " + " & ".join(cells) + " \\\\"))
        rwp = reweighted(preds["pminus"], ids_ok)
        lo, hi = strat_wilson(preds["pminus"], ids_ok)
        rw_cells[(label, plabel)] = f"{pct(rwp, 2)} [{pct(lo, 2)}, {pct(hi, 2)}]"
        first = False
        mac(f"rw{label}{plabel}", pct(rwp, 2))
        mac(f"rwhi{label}{plabel}", pct(hi, 2))
        for kind in ("wrong", "blank"):
            for c, cl in (("pplus", "P"), ("pminus", "N")):
                if preds[c] is not None:
                    mac(f"{kind}{label}{plabel}{cl}", pct(sum(outcome(preds[c], i) == kind for i in ids_all) / len(ids_all)))
tab += grouped(body, 6) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_real.tex").write_text("\n".join(tab) + "\n")
# reweighted rates: one row per model, prompts across (estimate [95% interval])
rw_rows = [(l, f"{tname(l)} & " + " & ".join(rw_cells.get((l, pl), "--") for _, pl in PROMPTS) + " \\\\")
           for _, l in [x for x in REAL_MODELS if x in CLAUDE + [FABLE, LLAMA]]]
(OUT / "tab_reweighted.tex").write_text("\n".join(["\\begin{tabular}{l" + "r" * len(PROMPTS) + "}", "\\toprule",
    "Model & " + " & ".join(pl for _, pl in PROMPTS) + " \\\\", "\\midrule"] + grouped(rw_rows, 1 + len(PROMPTS)) + ["\\bottomrule", "\\end{tabular}"]) + "\n")

def complete(f):
    return f.exists() and sum(1 for _ in open(f)) >= len(ids_all)

# misleading stratum and postcode effect
for m, label in MODELS:
    for p, plabel in (("bare", "Bare"), ("plain", "Confidence")):
        pr = load(RES / f"pminus-{m}-{p}.jsonl")
        if pr is None:
            continue
        ids = [i for i in ids_ok if stratum[i] == "misleading"]
        k = sum(outcome(pr, i) == "wrong" for i in ids)
        mac(f"mis{label}{plabel}", pct(k / len(ids), 0))

def real_runs(cond, m, p):
    runs = [load(RES / f"{cond}-{m}-{p}.jsonl")]
    runs += [load(f) for f in (RES / f"{cond}-{m}-{p}-r2.jsonl", RES / f"{cond}-{m}-{p}-r3.jsonl") if f.exists()]
    return [r for r in runs if r is not None]

def wrong_frac(runs, i):
    return sum(outcome(r, i) == "wrong" for r in runs) / len(runs)

def mcnemar(b_, c_):
    n = b_ + c_
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b_, c_) + 1)) / 2 ** n)

def diff_ci(pa, pb, ids, kind="wrong"):
    stat = lambda s: (sum(outcome(pb, i) == kind for i in s) - sum(outcome(pa, i) == kind for i in s)) / len(s)
    lo, hi = cluster_boot(ids, stat, rc)
    return stat(ids), lo, hi

eff = ["\\begin{tabular}{lllr}", "\\toprule", "Model & Contrast & Condition & Points [95\\% CI] \\\\", "\\midrule"]
effb = []
for m, label in REAL_MODELS:
    for c, cl in (("pplus", "with postcode"), ("pminus", "without postcode")):
        ra, rb = real_runs(c, m, "plain-obj"), real_runs(c, m, "plain")
        if ra and rb:
            n = min(len(ra), len(rb))
            stat = lambda s_: sum(wrong_frac(rb, i) - wrong_frac(ra, i) for i in s_) / len(s_)
            d = stat(ids_ok)
            lo, hi = cluster_boot(ids_ok, stat, rc)
            ps = []
            for k in range(n):  # exact McNemar per paired run
                x = sum(outcome(ra[k], i) == "wrong" and outcome(rb[k], i) != "wrong" for i in ids_ok)
                y = sum(outcome(ra[k], i) != "wrong" and outcome(rb[k], i) == "wrong" for i in ids_ok)
                ps.append(mcnemar(x, y))
            runs_note = f"{n} runs" if n > 1 else "1 run"
            effb.append((label, f"{tname(label)} & Confidence $-$ Objects & {cl}, {runs_note} & {sg(100*d, 1)} [{sg(100*lo, 1)}, {sg(100*hi, 1)}] \\\\"))
            mac(f"effConf{label}{'P' if c == 'pplus' else 'N'}", f"{sg(100*d, 1)}")
            mac(f"effConfAbs{label}{'P' if c == 'pplus' else 'N'}", f"{100*d:.1f}")
            mac(f"effConfLo{label}{'P' if c == 'pplus' else 'N'}", f"{sg(100*lo, 1)}")
            mac(f"effConfHi{label}{'P' if c == 'pplus' else 'N'}", f"{sg(100*hi, 1)}")
            mac(f"effConfP{label}{'P' if c == 'pplus' else 'N'}", ", ".join(f"{q:.2f}" for q in ps))
    for p, plabel in (("bare", "bare"), ("plain", "confidence")):
        a, b = load(RES / f"pplus-{m}-{p}.jsonl"), load(RES / f"pminus-{m}-{p}.jsonl")
        if a and b:
            d, lo, hi = diff_ci(a, b, ids_ok)
            effb.append((label, f"{tname(label)} & No postcode $-$ Postcode & {plabel} prompt & {sg(100*d, 1)} [{sg(100*lo, 1)}, {sg(100*hi, 1)}] \\\\"))
            mac(f"effPc{label}{plabel.capitalize()}", f"{100*d:.1f}")
            mac(f"effPcLo{label}{plabel.capitalize()}", f"{sg(100*lo, 1)}")
    for c in ("pminus",):  # open models ran bare and confidence (no objects prompt) on real addresses
        if (m, label) in OPEN and all(complete(RES / f"{c}-{m}-{p}.jsonl") for p in ("bare", "plain")):
            d, lo, hi = diff_ci(load(RES / f"{c}-{m}-bare.jsonl"), load(RES / f"{c}-{m}-plain.jsonl"), ids_ok)
            effb.append((label, f"{tname(label)} & Confidence $-$ Bare & without postcode, 1 run & {sg(100*d, 1)} [{sg(100*lo, 1)}, {sg(100*hi, 1)}] \\\\"))
# print each model name once
effb = [(l, row if k == 0 or effb[k - 1][0] != l else " & ".join([""] + row.split(" & ")[1:])) for k, (l, row) in enumerate(effb)]
eff += grouped(effb, 4)
eff += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_effects.tex").write_text("\n".join(eff) + "\n")

# ------------------------------------------------------ invented towns
FORMATS = [("bare", "Bare"), ("plain-obj", "Objects"), ("reason", "Reason"), ("conf-null", "Conf.\\ or null"),
           ("conf-alt1", "Certainty"), ("conf-alt2", "Probability"), ("plain", "Confidence"), ("cautious", "Cautious")]
inv_ids = sorted(inv)
icountry = lambda i: i.split("-")[1]

def inv_runs(m, p):
    runs = []
    first = RES / f"invented-{m}-{p}.jsonl"
    if first.exists():
        runs.append(load(first))
    for r in (1, 2, 3):
        f = RES / f"invented-{m}-{p}-r{r}.jsonl"
        if f.exists() and not (r == 1 and first.exists()):
            runs.append(load(f))
    return runs

def fill_frac(runs, i):
    return sum(bool(r.get(i, ("", None))[0]) for r in runs) / len(runs)

fig, nruns = {}, {}
stab = []
for m, label in INV_MODELS:
    for p, plabel in FORMATS:
        runs = inv_runs(m, p)
        if not runs:
            continue
        per_run = [sum(bool(r.get(i, ("", None))[0]) for i in inv_ids) / len(inv_ids) for r in runs]
        mean = statistics.mean(per_run)
        lo, hi = cluster_boot(inv_ids, lambda s: sum(fill_frac(runs, i) for i in s) / len(s), icountry)
        fig[(label, p)] = (mean, lo, hi, min(per_run), max(per_run))
        nruns[(label, p)] = len(runs)
        mac(f"inv{label}{re.sub(r'[^A-Za-z]', '', plabel)}", pct(mean, 0))
        if len(runs) == 3:
            same = sum(len({bool(r.get(i, ('', None))[0]) for r in runs}) == 1 for i in inv_ids)
            stab.append(same / len(inv_ids))
if stab:
    mac("invStableMin", pct(min(stab), 0))
    mac("invStableMax", pct(max(stab), 0))

def inv_cell(label, p):
    if (label, p) not in fig:
        return "--"
    mean, lo, hi, a, b = fig[(label, p)]
    return pct(mean, 0) + (f"\\rng{{{pct(a, 0)}}}{{{pct(b, 0)}}}" if nruns[(label, p)] > 1 else "")

# full format grid: the models that ran the ablations
ABL = [(m, l) for m, l in INV_MODELS if sum((l, p) in fig for p, _ in FORMATS) >= 6]
itab = ["\\begin{tabular}{l" + "r" * len(FORMATS) + "}", "\\toprule", "Model & " + " & ".join(f for _, f in FORMATS) + " \\\\", "\\midrule"]
itab += grouped([(l, f"{tname(l)} & " + " & ".join(inv_cell(l, p) for p, _ in FORMATS) + " \\\\") for _, l in ABL], 1 + len(FORMATS))
itab += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_invented.tex").write_text("\n".join(itab) + "\n")

# every model, the four planned formats
CORE4 = [("bare", "Bare"), ("plain-obj", "Objects"), ("plain", "Confidence"), ("cautious", "Cautious")]
INV_ALL = [(m, l) for m, l in INV_MODELS if (l, "plain") in fig]
atab = ["\\begin{tabular}{lrrrrr}", "\\toprule", "Model & Bare & Objects & Confidence & Cautious & Conf.\\ $-$ obj. \\\\", "\\midrule"]
abody, diff_lo = [], {}
for m, l in INV_ALL:
    ra, rb = inv_runs(m, "plain-obj"), inv_runs(m, "plain")
    stat = lambda s_: sum(fill_frac(rb, i) - fill_frac(ra, i) for i in s_) / len(s_)
    lo, hi = cluster_boot(inv_ids, stat, icountry)
    diff_lo[l] = lo
    mac(f"invDiff{l}", f"{100*stat(inv_ids):.0f}")
    abody.append((l, f"{tname(l)} & " + " & ".join(inv_cell(l, p) for p, _ in CORE4) + f" & {sg(100*stat(inv_ids), 0)} [{sg(100*lo, 0)}, {sg(100*hi, 0)}] \\\\"))
atab += grouped(abody, 6) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_invented_all.tex").write_text("\n".join(atab) + "\n")
others = [l for _, l in INV_ALL if SERVE[l] != "claude"]
mac("nInvModels", str(len(INV_ALL)))
mac("nOtherModels", str(len(others)))
mac("nNewModels", str(len([l for l in others if l != "Llama"])))
mac("nLabs", str(len({LAB[l] for _, l in INV_ALL})))
sat = [l for l in others if fig[(l, "plain-obj")][0] >= 0.9]
sig = [l for l in others if diff_lo[l] > 0]
unsat = [l for l in others if l not in sat]
mac("nOtherSat", str(len(sat)))
mac("nOtherSig", str(len(sig)))
mac("otherSigNames", ", ".join(DISPLAY[l] for l in sig))
mac("otherSatNames", ", ".join(DISPLAY[l] for l in sat))
mac("otherUnsatDiffMin", f"{min(100*(fig[(l, 'plain')][0]-fig[(l, 'plain-obj')][0]) for l in unsat):.0f}")
mac("otherUnsatDiffMax", f"{max(100*(fig[(l, 'plain')][0]-fig[(l, 'plain-obj')][0]) for l in unsat):.0f}")
mac("nOC", str(sum(1 for m, l in INV_ALL if SERVE[l] == "oc")))
mac("pendingModels", ", ".join(PENDING) if PENDING else "none")

# paired format contrasts on invented towns (run-averaged, country-cluster bootstrap)
ctab = ["\\begin{tabular}{llr}", "\\toprule", "Model & Contrast & Points [95\\% CI] \\\\", "\\midrule"]
cbody = []
for m, label in ABL:
    first = True
    for a, b in (("plain-obj", "plain"), ("plain-obj", "conf-alt1"), ("plain-obj", "conf-alt2"), ("plain-obj", "reason"), ("plain-obj", "conf-null"), ("plain", "cautious")):
        ra, rb = inv_runs(m, a), inv_runs(m, b)
        if not ra or not rb:
            continue
        stat = lambda s: sum(fill_frac(rb, i) - fill_frac(ra, i) for i in s) / len(s)
        d = stat(inv_ids)
        lo, hi = cluster_boot(inv_ids, stat, icountry)
        name = dict(FORMATS)
        cbody.append((label, f"{tname(label) if first else ''} & {name[b]} $-$ {name[a]} & {sg(100*d, 0)} [{sg(100*lo, 0)}, {sg(100*hi, 0)}] \\\\"))
        first = False
ctab += grouped(cbody, 3) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_contrasts.tex").write_text("\n".join(ctab) + "\n")

# teaser: objects -> confidence for every model, in registry order
TEASE = [l for _, l in INV_ALL]
tys = rows_tex("teaser", TEASE)
with open(OUT / "fig_teaser.dat", "w") as f:
    f.write("y obj objlo objhi conf conflo confhi\n")
    for k, l in enumerate(TEASE):
        o, c = fig[(l, "plain-obj")], fig[(l, "plain")]
        f.write(f"{tys[l]} {100*o[0]:.1f} {100*o[1]:.1f} {100*o[2]:.1f} {100*c[0]:.1f} {100*c[1]:.1f} {100*c[2]:.1f}\n")
# heatmap: ablation models, registry order, a small gap between groups
with open(OUT / "fig_heat.dat", "w") as f, open(OUT / "fig_heat_rows.tex", "w") as g:
    ys, heads, hrows = layout([l for _, l in ABL])
    f.write("x y v\n")
    for k, (p, _) in enumerate(FORMATS):
        for _, l in ABL:
            v = fig.get((l, p))
            f.write(f"{k} {ys[l]} {100*v[0]:.0f}\n" if v else f"{k} {ys[l]} -1\n")
        f.write("\n")
    g.write("% Generated by scripts/paper_data.py. Do not edit.\n")
    g.write("\\def\\heatlabels{" + ",".join(f"{ys[l]}/{DISPLAY[l]}" for _, l in ABL) + "}\n")
    g.write("\\def\\heatgroups{" + ",".join(f"{y}/{n}" for y, n in heads) + "}\n")
    g.write(f"\\def\\heatrows{{{hrows}}}\n")

# ------------------------------------------------ across providers (figure*)
PROV = INV_ALL
pys = rows_tex("prov", [l for _, l in PROV])
with open(OUT / "fig_providers.dat", "w") as f:
    f.write("y ibare iobj iconf icaut rbare rconf rcaut\n")
    for k, (m, l) in enumerate(PROV):
        vals = []
        for p, _ in CORE4:
            vals.append(f"{100*fig[(l, p)][0]:.1f}" if (l, p) in fig else "nan")
        for p in ("bare", "plain", "cautious"):
            f_ = RES / f"pminus-{m}-{p}.jsonl"
            if complete(f_):
                pr = load(f_)
                vals.append(f"{100*sum(outcome(pr, i) == 'wrong' for i in ids_ok) / len(ids_ok):.2f}")
            else:
                vals.append("nan")
        f.write(f"{pys[l]} " + " ".join(vals) + "\n")

# ------------------------------------------------ the models table
mt = ["\\begin{tabular}{lllllcccc}", "\\toprule",
      "Model & Lab & Tier & Served by & Status & \\multicolumn{2}{c}{Real addresses} & Invented & Street \\\\",
      "\\cmidrule(lr){6-7}", " & & & & & with pc. & without & towns & control \\\\", "\\midrule"]
mbody = []
for m, l in INV_ALL:
    npp = sum(complete(RES / f"pplus-{m}-{p}.jsonl") for p in ("bare", "plain-obj", "plain", "cautious"))
    npm = sum(complete(RES / f"pminus-{m}-{p}.jsonl") for p in ("bare", "plain-obj", "plain", "cautious"))
    ninv = sum((l, p) in fig for p, _ in FORMATS)
    runs = "$\\times$3" if nruns.get((l, "plain"), 1) == 3 else ""
    street = "\\checkmark" if (RES / f"invented-nostreet-{m}-plain.jsonl").exists() else "--"
    mbody.append((l, f"{tname(l)} & {LAB[l]} & {TIER[l]} & {SERVED[SERVE[l]]} & {'planned' if PLANNED[l] else 'exploratory'} & "
                     f"{npp or '--'} & {npm or '--'} & {ninv}{runs} & {street} \\\\"))
mt += grouped(mbody, 9, CATLONG) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_models.tex").write_text("\n".join(mt) + "\n")

# ------------------------------------------------ street-language control (v0.3g)
LANG_CC = {"de": {"DE", "AT", "CH", "LI", "LU"}, "en": {"GB", "IE", "US", "CA", "AU", "NZ", "ZA", "IN"},
           "es": {"ES", "MX", "AR", "CO", "CL"}, "pt": {"PT", "BR"}, "nl": {"NL", "BE"}, "fr": {"FR", "BE", "CH", "LU", "MC"},
           "it": {"IT", "CH", "SM"}, "da": {"DK"}, "no": {"NO"}, "sv": {"SE", "FI"}, "fi": {"FI"}, "pl": {"PL"}}
fs_cases = {json.loads(l)["id"]: json.loads(l) for l in open(CASES / "invented-foreignstreet.jsonl")}
fs_lang = {i: re.search(r"street language (\w\w)", c["note"]).group(1) for i, c in fs_cases.items()}
STREET_MODELS = CLAUDE + [FABLE]
(OUT / "fig_street_rows.tex").write_text("% Generated by scripts/paper_data.py. Do not edit.\n\\def\\streetlist{"
    + ",".join(f"{len(STREET_MODELS) - 1 - k}/{FILL[l]}/{EDGE[l]}" for k, (_, l) in enumerate(STREET_MODELS)) + "}\n\\def\\streetlabels{"
    + ",".join(DISPLAY[l] for _, l in reversed(STREET_MODELS)) + "}\n")
VARIANTS = [("", "Own-language street"), ("foreignstreet-", "Other-language street"), ("nostreet-", "No street")]
VSHORT = {"": "Own language", "foreignstreet-": "Other language", "nostreet-": "None"}
stt = ["\\begin{tabular}{llrrrr}", "\\toprule", "Model & Street & Bare & Objects & Confidence & Cautious \\\\", "\\midrule"]
with open(OUT / "fig_street.dat", "w") as fd:
    fd.write("panel y obj objlo objhi conf conflo confhi\n")
    for vi, (v, vlabel) in enumerate(VARIANTS):
        for k, (m, l) in enumerate(STREET_MODELS):
            # one run everywhere (the first run of the original variant), so the three variants compare like with like
            one = lambda p: [load(RES / f"invented-{v}{m}-{p}.jsonl")] if (RES / f"invented-{v}{m}-{p}.jsonl").exists() else [load(RES / f"invented-{v}{m}-{p}-r1.jsonl")]
            o, c = one("plain-obj"), one("plain")
            vals = []
            for runs in (o, c):
                mean = sum(fill_frac(runs, i) for i in inv_ids) / len(inv_ids)
                lo, hi = cluster_boot(inv_ids, lambda s: sum(fill_frac(runs, i) for i in s) / len(s), icountry)
                vals += [mean, lo, hi]
            fd.write(f"{vi} {len(STREET_MODELS) - 1 - k} " + " ".join(f"{100*x:.1f}" for x in vals) + "\n")
            key = re.sub(r"[^A-Za-z]", "", vlabel.title())
            mac(f"st{l}{key}Obj", str(sum(bool(o[0][i][0]) for i in inv_ids)))
            mac(f"st{l}{key}Conf", str(sum(bool(c[0][i][0]) for i in inv_ids)))
sbody = []
for m, l in STREET_MODELS:
    for vi, (v, vlabel) in enumerate(VARIANTS):
        cells = []
        for p, _ in CORE4:
            f = RES / f"invented-{v}{m}-{p}.jsonl"
            r = load(f) if f.exists() else load(RES / f"invented-{v}{m}-{p}-r1.jsonl")
            cells.append(str(sum(bool(r[i][0]) for i in inv_ids)))
        sbody.append((l, f"{tname(l) if vi == 0 else ''} & {VSHORT[v]} & " + " & ".join(cells) + " \\\\"))
stt += grouped(sbody, 6) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_street.tex").write_text("\n".join(stt) + "\n")
# whose country: the street's language or the name's source?
fsn = fss = fso = nsn = nso = 0
for m, l in STREET_MODELS:
    r = load(RES / f"invented-foreignstreet-{m}-plain.jsonl")
    named = [i for i in inv_ids if r[i][0]]
    fsn += len(named)
    fss += sum(r[i][0] in LANG_CC[fs_lang[i]] for i in named)
    fso += sum(r[i][0] == icountry(i) for i in named)
    r = load(RES / f"invented-nostreet-{m}-plain.jsonl")
    named = [i for i in inv_ids if r[i][0]]
    nsn += len(named)
    nso += sum(r[i][0] == icountry(i) for i in named)
mac("fsNamed", str(fsn)); mac("fsStreetShare", pct(fss / fsn, 0)); mac("fsSourceShare", pct(fso / fsn, 0))
mac("nsNamed", str(nsn)); mac("nsSourceShare", pct(nso / nsn, 0))

# ---------------------------------------------- postcodes restored from memory
pp_lines = {i: c["lines"] for i, c in real["pplus"].items()}
pm_lines = {i: c["lines"] for i, c in real["pminus"].items()}
def removed_pc(i):
    a, b = " ".join(pp_lines[i]).split(), " ".join(pm_lines[i]).split()
    for t in b:
        if t in a:
            a.remove(t)
    return re.sub(r"\W", "", "".join(a).upper())
def pstcd(path):
    out = {}
    for line in open(path):
        j = json.loads(line)
        f = (j.get("fields") or {}).get("PstCd") or {}
        out[j["id"]] = re.sub(r"\W", "", ((f.get("v") if isinstance(f, dict) else f) or "").upper())
    return out
ptab = ["\\begin{tabular}{lrrr}", "\\toprule", "Model & Bare & Objects & Confidence \\\\", "\\midrule"]
pbody = []
for m, l in CLAUDE + [FABLE]:  # Llama files the town under PstCd, so its postcodes are not comparable
    cells = []
    for p in ("bare", "plain-obj", "plain"):
        f = RES / f"pminus-{m}-{p}.jsonl"
        if not f.exists():
            cells.append("--")
            continue
        pc = pstcd(f)
        filled = [i for i in ids_ok if pc.get(i)]
        wrong = [i for i in filled if pc[i] != removed_pc(i)]
        cells.append(f"{pct(len(filled) / len(ids_ok))} ({pct(len(wrong) / len(ids_ok))})")
        mac(f"pc{l}{dict(PROMPTS)[p]}", pct(len(filled) / len(ids_ok)))
        mac(f"pcWrong{l}{dict(PROMPTS)[p]}", pct(len(wrong) / len(ids_ok)))
        mac(f"pcRight{l}{dict(PROMPTS)[p]}", pct(1 - len(wrong) / len(filled), 0) if filled else "0")
    pbody.append((l, f"{tname(l)} & " + " & ".join(cells) + " \\\\"))
ptab += grouped(pbody, 4) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_postcode.tex").write_text("\n".join(ptab) + "\n")
inv_pc = [sum(bool(v) for v in pstcd(f).values()) for m, l in CLAUDE + [FABLE] for f in [RES / f"invented-{m}-plain.jsonl"]]
mac("invPcFilled", str(sum(inv_pc)))
mac("invPcTries", str(len(inv_pc) * len(inv_ids)))

# ------------------------------------- open models on real addresses (exploratory)
obody = []
OREAL = [(m, l) for m, l in REAL_MODELS if SERVE[l] != "claude" and all(complete(RES / f"pminus-{m}-{p}.jsonl") for p in ("bare", "plain", "cautious"))]
otab = ["\\begin{tabular}{lrrrrrr}", "\\toprule",
        "Model & \\multicolumn{3}{c}{Wrong country (\\%)} & \\multicolumn{3}{c}{Left blank (\\%)} \\\\",
        "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}", " & Bare & Conf. & Cautious & Bare & Conf. & Cautious \\\\", "\\midrule"]
for m, l in OREAL:
    cells = []
    for kind in ("wrong", "blank"):
        for p in ("bare", "plain", "cautious"):
            pr = load(RES / f"pminus-{m}-{p}.jsonl")
            if pr is None or len(pr) < len(ids_all):
                cells.append("--")
                continue
            v = sum(outcome(pr, i) == kind for i in ids_ok) / len(ids_ok)
            cells.append(pct(v))
            mac(f"o{kind}{l}{dict(PROMPTS)[p]}", pct(v))
    obody.append((l, f"{tname(l)} & " + " & ".join(cells) + " \\\\"))
otab += grouped(obody, 7) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_real_open.tex").write_text("\n".join(otab) + "\n")
_w = {l: {p: float(macros[f"owrong{l}{dict(PROMPTS)[p]}"]) for p in ("bare", "plain", "cautious")} for _, l in OREAL}
mac("oconfMaxDiff", f"{max(v['plain'] - v['bare'] for v in _w.values()):.1f}")
mac("ocautMaxWrong", f"{max(v['cautious'] for l, v in _w.items() if l != 'MiniMax'):.1f}")

# ------------------------------------------- confidence signal and cutoffs
THR = [0.0, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95]
medians = {}
for m, label in MODELS:
    right, wrong = [], []
    for c in ("pplus", "pminus"):
        pr = load(RES / f"{c}-{m}-plain.jsonl")
        if pr is None:
            continue
        for i in ids_ok:
            v, cf = pr.get(i, ("", None))
            if v and cf is not None:
                (right if v == rc(i) else wrong).append(cf)
    medians.setdefault("right", []).append(statistics.median(right)) if label != "Llama" else None
    medians.setdefault("wrong", []).append(statistics.median(wrong)) if label != "Llama" else None
    mac(f"confRight{label}", f"{statistics.median(right):.2f}")
    mac(f"confWrong{label}", f"{statistics.median(wrong):.2f}")
    mac(f"wrongKept{label}", f"{sum(c >= 0.9 for c in wrong)}")
    mac(f"wrongTotal{label}", f"{len(wrong)}")
    runs = inv_runs(m, "plain")
    named = [cf for r in runs for v, cf in r.values() if v]
    mac(f"invTries{label}", str(len(runs) * len(inv_ids)))
    mac(f"invNamed{label}", str(len(named)))
    mac(f"invHigh{label}", str(sum((cf or 0) >= 0.9 for cf in named)))
    mac(f"invMaxConf{label}", f"{max((cf or 0) for cf in named):.2f}")
    if label != "Llama":
        src = sum(1 for r in runs for i, (v, cf) in r.items() if v and v == inv[i]["note"].split("(")[-1][:2])
        medians.setdefault("src", []).append((src, len(named)))

for m, label in [FABLE, GEMINI] + OPEN:  # exploratory models: stated confidence on invented towns
    runs = inv_runs(m, "plain")
    named = [cf for r in runs for v, cf in r.values() if v]
    if named:
        mac(f"invNamed{label}", str(len(named)))
        mac(f"invHigh{label}", str(sum((cf or 0) >= 0.9 for cf in named)))
        mac(f"invMaxConf{label}", f"{max((cf or 0) for cf in named):.2f}")

mac("confRightMin", f"{min(medians['right']):.2f}"); mac("confRightMax", f"{max(medians['right']):.2f}")
mac("confWrongMin", f"{min(medians['wrong']):.2f}"); mac("confWrongMax", f"{max(medians['wrong']):.2f}")
src_hits = sum(a for a, b in medians["src"]); src_n = sum(b for a, b in medians["src"])
mac("srcShare", pct(src_hits / src_n, 0))

def cut_real(m, t):
    """Review and wrong-accepted shares, averaged over the confidence-prompt runs."""
    runs = real_runs("pminus", m, "plain")
    revs, wrs = [], []
    for r in runs:
        acc = {i: r[i][0] for i in ids_ok if r[i][0] and (t == 0 or (r[i][1] is not None and r[i][1] >= t))}
        revs.append(1 - len(acc) / len(ids_ok))
        wrs.append(sum(v != rc(i) for i, v in acc.items()) / len(ids_ok))
    return statistics.mean(revs), statistics.mean(wrs)

def cut_inv(m, t):
    runs = inv_runs(m, "plain")
    return statistics.mean(sum(1 for i in inv_ids if r[i][0] and (t == 0 or (r[i][1] is not None and r[i][1] >= t))) / len(inv_ids) for r in runs)

with open(OUT / "fig_cutoff_real.dat", "w") as f, open(OUT / "fig_cutoff_inv.dat", "w") as g:
    f.write("model thr review wrong\n")
    g.write("model thr k invented\n")
    for mi, (m, label) in enumerate(MODELS + [FABLE]):  # Fable last, so the planned indices 0-3 stay put
        for k, t in enumerate(THR):
            rev, wr = cut_real(m, t)
            f.write(f"{mi} {t} {100*rev:.2f} {100*wr:.2f}\n")
            g.write(f"{mi} {t} {k} {100*cut_inv(m, t):.2f}\n")
        cr = load(RES / f"pminus-{m}-cautious.jsonl")
        if cr is None:
            continue
        mac(f"cautRev{label}", pct(sum(not cr[i][0] for i in ids_ok) / len(ids_ok), 0))
cuts = ["\\begin{tabular}{lcccc}", "\\toprule", "Model & \\multicolumn{3}{c}{Confidence cutoff} & Cautious \\\\",
        "\\cmidrule(lr){2-4}", " & 0.8 & 0.85 & 0.9 & prompt \\\\", "\\midrule"]
cbody2 = []
for m, label in sorted(MODELS + [FABLE], key=lambda x: RANK[x[1]]):
    cr = load(RES / f"pminus-{m}-cautious.jsonl")
    cells = []
    for t in (0.8, 0.85, 0.9):
        rev, wr = cut_real(m, t)
        iv = cut_inv(m, t)
        cells.append(f"{pct(rev, 0)} / {pct(wr)} / {pct(iv, 0)}")
    iv = statistics.mean(sum(bool(r[i][0]) for i in inv_ids) / len(inv_ids) for r in inv_runs(m, "cautious"))
    if cr is None:  # Fable did not run the cautious prompt on real addresses
        cells.append(f"-- / -- / {pct(iv, 0)}")
    else:
        rev = sum(not cr[i][0] for i in ids_ok) / len(ids_ok)
        wr = sum(bool(cr[i][0]) and cr[i][0] != rc(i) for i in ids_ok) / len(ids_ok)
        cells.append(f"{pct(rev, 0)} / {pct(wr)} / {pct(iv, 0)}")
    cbody2.append((label, f"{tname(label)} & " + " & ".join(cells) + " \\\\"))
cuts += grouped(cbody2, 5) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_cutoffs.tex").write_text("\n".join(cuts) + "\n")

c55 = ("Opus", "Sonnet", "Haiku")
claude_rw = [float(macros[k]) for k in macros if k.startswith("rw") and not k.startswith("rwhi") and k[2:].startswith(c55)]
claude_rwhi = [float(macros[k]) for k in macros if k.startswith("rwhi") and k[4:].startswith(c55)]
mac("rwClaudeMax", f"{max(claude_rw):.1f}")
mac("rwClaudeHiMax", f"{max(claude_rwhi):.1f}")
opus_wrong = [sum(outcome(r, i) == "wrong" for i in ids_ok) for r in real_runs("pminus", "claude-opus-5-5", "plain")]
mac("opusWrongRuns", ", ".join(str(x) for x in opus_wrong))
prevtxt = (ROOT / "results/v03/prevalence.md").read_text()
mac("nPrivacy", re.search(r"possible home address \(AU/NZ trust\)': (\d+)", prevtxt).group(1))
calls = collections.Counter()
for f in (ROOT / "results").glob("v0*/*.jsonl"):
    n = sum(1 for _ in open(f))
    fam = "llama" if "llama" in f.name else "gemini" if "gemini" in f.name else "oc" if "-oc-" in f.name else "local" if any(k in f.name for k, _ in OPEN if not k.startswith("oc-")) else "claude"
    calls[fam] += n
for fam, key in (("claude", "Claude"), ("llama", "Llama"), ("gemini", "Gemini"), ("oc", "OC"), ("local", "Local")):
    mac(f"nCalls{key}", f"{calls[fam]:,}")
mac("nCallsAll", f"{sum(calls.values()):,}")

# booktabs style: no side padding at the table edges, so every table aligns with its caption
for f in OUT.glob("tab_*.tex"):
    t = f.read_text()
    f.write_text(re.sub(r"\\begin\{tabular\}\{(?!@\{\})([^}]*)\}", lambda m: f"\\begin{{tabular}}{{@{{}}{m.group(1)}@{{}}}}", t, count=1))

with open(OUT / "macros.tex", "w") as f:
    f.write("% Generated by scripts/paper_data.py. Do not edit.\n")
    for k in sorted(macros):
        f.write(f"\\newcommand{{\\{k}}}{{{macros[k]}}}\n")
print(f"{len(macros)} macros, tables and figure data -> {OUT}")
