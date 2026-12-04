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
# Group (cat) = closed-weight, open-weight (hosted) or local; colour = the lab; within a group, Claude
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
       ("oc-muse-spark-1.3-contributor", "Muse", "Muse Spark 1.3",        "Meta",      "oc",     "Spark",      "cMeta",     "cMeta",      False, "closed"),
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
# Muse Spark 1.3 is the hosted model; Meta's Muse Spark Open (15 Oct 2026) shares its base model but adds
# safety post-training, so the weights we called are not published. OpenCode Go serves it as a "Contributor"
# model (prompts may be used for training); disclosed in Data and ethics.
CATNAME = {"closed": "Closed-weight models", "open": "Open-weight models", "local": "Local models"}
CATLONG = {"closed": ("Closed-weight models", "weights not released"),
           "open": ("Open-weight models", "weights released, served by a hosted gateway"),
           "local": ("Local models", "small open weights, 4-bit, run on a laptop")}
SERVED = {"claude": "Anthropic API", "oc": "OpenCode Go", "gemini": "Gemini API", "local": "Ollama"}
DISPLAY = {r[1]: r[2] for r in REG}
OC_CLOSED = [r[2] for r in REG if r[4] == "oc" and r[9] == "closed"]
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


def andjoin(xs, last=" and "):
    """'A', 'A and B', 'A, B and C'."""
    xs = list(xs)
    return "none" if not xs else xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + last + xs[-1]

WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
def word(n, cap=False):
    w = WORDS[n] if n < len(WORDS) else str(n)
    return w.capitalize() if cap else w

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

# Real addresses: every model that ran them, one row per model, the four core prompts across.
# Rates use the 333 undisputed addresses (first run), the same base as every interval, contrast and figure.
rw_cells, real_cells = {}, {}
for m, label in REAL_MODELS:
    for p, plabel in PROMPTS:
        for c, cl in (("pplus", "P"), ("pminus", "N")):
            pr = load(RES / f"{c}-{m}-{p}.jsonl")
            if pr is None or len(pr) < len(ids_all):
                continue
            for kind in ("wrong", "blank"):
                v = pct(sum(outcome(pr, i) == kind for i in ids_ok) / len(ids_ok))
                real_cells[(label, c, kind, plabel)] = v
                mac(f"{kind}{label}{plabel}{cl}", v)
            if c == "pminus":
                rwp = reweighted(pr, ids_ok)
                lo, hi = strat_wilson(pr, ids_ok)
                rw_cells[(label, plabel)] = f"{pct(rwp, 2)}\\ci{{{pct(lo, 2)}}}{{{pct(hi, 2)}}}"
                mac(f"rw{label}{plabel}", pct(rwp, 2))
                mac(f"rwhi{label}{plabel}", pct(hi, 2))


def real_table(c):
    hdr = ["\\begin{tabular}{l" + "r" * 8 + "}", "\\toprule",
           "Model & \\multicolumn{4}{c}{Wrong country (\\%)} & \\multicolumn{4}{c}{Left blank (\\%)} \\\\",
           "\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}", " & " + " & ".join([pl for _, pl in PROMPTS] * 2) + " \\\\", "\\midrule"]
    rows = [(l, f"{tname(l)} & " + " & ".join(real_cells.get((l, c, k, pl), "--") for k in ("wrong", "blank") for _, pl in PROMPTS) + " \\\\")
            for _, l in REAL_MODELS if any((l, c, "wrong", pl) in real_cells for _, pl in PROMPTS)]
    return "\n".join(hdr + grouped(rows, 9) + ["\\bottomrule", "\\end{tabular}"]) + "\n"


(OUT / "tab_real.tex").write_text(real_table("pminus"))     # main text: without postcode, every model
(OUT / "tab_real_pc.tex").write_text(real_table("pplus"))   # appendix: with postcode, the models that ran it
# extremes quoted in the text, so the prose never hard-codes which model is lowest or highest
_bare = {l: float(real_cells[(l, "pminus", "wrong", "Bare")]) for _, l in REAL_MODELS
         if not PLANNED[l] and (l, "pminus", "wrong", "Bare") in real_cells}
_lo, _hi = min(_bare.values()), max(_bare.values())
mac("xBareMin", f"{_lo:.1f}"); mac("xBareMax", f"{_hi:.1f}")
mac("xBareMinNames", " and ".join(DISPLAY[l] for l, v in _bare.items() if v == _lo))
mac("xBareMaxNames", " and ".join(DISPLAY[l] for l, v in _bare.items() if v == _hi))
_nc = {l: {pl: float(real_cells[(l, "pminus", "wrong", pl)]) for pl in ("Bare", "Confidence", "Cautious")}
       for _, l in REAL_MODELS if SERVE[l] != "claude" and all((l, "pminus", "wrong", pl) in real_cells for pl in ("Bare", "Confidence", "Cautious"))}
_ct = sorted(_nc, key=lambda l: -_nc[l]["Cautious"])
mac("oCautWorstName", DISPLAY[_ct[0]]); mac("oCautWorst", f"{_nc[_ct[0]]['Cautious']:.1f}")
mac("ocautMaxWrong", f"{_nc[_ct[1]]['Cautious']:.1f}")
# reweighted rates: one row per model, prompts across (estimate [95% interval])
rw_rows = [(l, f"{tname(l)} & " + " & ".join(rw_cells.get((l, pl), "--") for _, pl in PROMPTS) + " \\\\")
           for _, l in REAL_MODELS]
(OUT / "tab_reweighted.tex").write_text("\n".join(["\\begin{tabular}{l" + "r" * len(PROMPTS) + "}", "\\toprule",
    "Model & " + " & ".join(pl for _, pl in PROMPTS) + " \\\\", "\\midrule"] + grouped(rw_rows, 1 + len(PROMPTS)) + ["\\bottomrule", "\\end{tabular}"]) + "\n")

def complete(f):
    return f.exists() and sum(1 for _ in open(f)) >= len(ids_all)

# misleading stratum and postcode effect
_mis = collections.defaultdict(list)
for m, label in MODELS:
    for p, plabel in PROMPTS:
        pr = load(RES / f"pminus-{m}-{p}.jsonl")
        if pr is None:
            continue
        ids = [i for i in ids_ok if stratum[i] == "misleading"]
        k = sum(outcome(pr, i) == "wrong" for i in ids)
        mac(f"mis{label}{plabel}", pct(k / len(ids), 0))
        _mis[label].append(100 * k / len(ids))
mac("misHaikuMin", f"{min(_mis['Haiku']):.0f}"); mac("misHaikuMax", f"{max(_mis['Haiku']):.0f}")
mac("misOpusSonnetMax", f"{max(_mis['Opus'] + _mis['Sonnet']):.0f}")
# unlisted real towns (no exact GeoNames match): the realistic "unplaceable" case. First run; counts of n.
_unk = [i for i in ids_ok if stratum[i] == "unknown"]
mac("nUnknownOk", str(len(_unk)))
_unk_right = []
for m, label in MODELS + [FABLE]:
    for p, plabel in PROMPTS:
        pr = load(RES / f"pminus-{m}-{p}.jsonl")
        if pr is None:
            continue
        mac(f"unkWrong{label}{plabel}", str(sum(outcome(pr, i) == "wrong" for i in _unk)))
        mac(f"unkRight{label}{plabel}", str(sum(outcome(pr, i) == "right" for i in _unk)))
        if label in ("Opus", "Sonnet", "Haiku", "Fable") and p == "plain":
            _unk_right.append(100 * sum(outcome(pr, i) == "right" for i in _unk) / len(_unk))
mac("unkRightClaudeConfMin", f"{min(_unk_right):.0f}")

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

# one row per model, one column per contrast; a cell is the estimate with its 95% interval in small type
EFF_COLS = ["confobjP", "confobjN", "confbareN", "pcBare", "pcConf"]
effc = {}
def ci_cell(d, lo, hi):
    return f"{sg(100*d, 1)}\\ci{{{sg(100*lo, 1)}}}{{{sg(100*hi, 1)}}}"
eff_multi, eff_cb = [], {}
for m, label in REAL_MODELS:
    for c in ("pplus", "pminus"):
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
            if n > 1:
                eff_multi.append(label)
            effc[(label, "confobj" + ("P" if c == "pplus" else "N"))] = ci_cell(d, lo, hi)
            mac(f"effConf{label}{'P' if c == 'pplus' else 'N'}", f"{sg(100*d, 1)}")
            mac(f"effConfAbs{label}{'P' if c == 'pplus' else 'N'}", f"{100*d:.1f}")
            mac(f"effConfLo{label}{'P' if c == 'pplus' else 'N'}", f"{sg(100*lo, 1)}")
            mac(f"effConfHi{label}{'P' if c == 'pplus' else 'N'}", f"{sg(100*hi, 1)}")
            mac(f"effConfP{label}{'P' if c == 'pplus' else 'N'}", ", ".join(f"{q:.2f}" for q in ps))
    for p, plabel in (("bare", "bare"), ("plain", "confidence")):
        a_, b_ = load(RES / f"pplus-{m}-{p}.jsonl"), load(RES / f"pminus-{m}-{p}.jsonl")
        if a_ and b_:
            d, lo, hi = diff_ci(a_, b_, ids_ok)
            effc[(label, "pc" + ("Bare" if p == "bare" else "Conf"))] = ci_cell(d, lo, hi)
            mac(f"effPc{label}{plabel.capitalize()}", f"{100*d:.1f}")
            mac(f"effPcLo{label}{plabel.capitalize()}", f"{sg(100*lo, 1)}")
    if all(complete(RES / f"pminus-{m}-{p}.jsonl") for p in ("bare", "plain")):
        d, lo, hi = diff_ci(load(RES / f"pminus-{m}-bare.jsonl"), load(RES / f"pminus-{m}-plain.jsonl"), ids_ok)
        effc[(label, "confbareN")] = ci_cell(d, lo, hi)
        eff_cb[label] = d
eff = ["\\begin{tabular}{l" + "r" * len(EFF_COLS) + "}", "\\toprule",
       " & \\multicolumn{2}{c}{Confidence $-$ objects} & Confidence $-$ bare & \\multicolumn{2}{c}{No postcode $-$ postcode} \\\\",
       "\\cmidrule(lr){2-3}\\cmidrule(lr){4-4}\\cmidrule(l){5-6}",
       "Model & with postcode & without & without postcode & bare prompt & confidence prompt \\\\", "\\midrule"]
eff += grouped([(l, f"{tname(l)} & " + " & ".join(effc.get((l, k), "--") for k in EFF_COLS) + " \\\\") for m, l in REAL_MODELS
                if any((l, k) in effc for k in EFF_COLS)], 1 + len(EFF_COLS))
eff += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_effects.tex").write_text("\n".join(eff) + "\n")
mac("effMultiNames", ", ".join(DISPLAY[l] for l in eff_multi))
# largest confidence-minus-bare rise on real addresses among the non-Claude models (Appendix Table effects)
_cb = {l: d for l, d in eff_cb.items() if SERVE[l] != "claude"}
_cbmax = max(_cb, key=_cb.get)
mac("oconfMaxDiff", f"{100*_cb[_cbmax]:.1f}")
mac("oconfMaxName", DISPLAY[_cbmax])

# ------------------------------------------------------ invented towns
# V1: the original eight formats (the headline counts, kappas and the models table refer to these).
FORMATS_V1 = [("bare", "Bare"), ("plain-obj", "Objects"), ("reason", "Reason"), ("conf-null", "Conf.\\ or null"),
              ("conf-alt1", "Certainty"), ("conf-alt2", "Probability"), ("plain", "Confidence"), ("cautious", "Cautious")]
# Later ablations: empty-value permission, numeric length field, and a second, carefully worded base prompt.
FORMATS_ABL = [("obj-empty", "Objects + empty"), ("conf-empty", "Conf.\\ + empty"), ("num-len", "Length field")]
FORMATS_V2 = [("v2-obj", "V2 objects"), ("v2-conf", "V2 conf.")]
_ORDER = ["bare", "plain-obj", "obj-empty", "reason", "conf-null", "conf-alt1", "conf-alt2", "plain", "conf-empty", "num-len", "cautious",
          "v2-obj", "v2-conf"]
FORMATS = sorted(FORMATS_V1 + FORMATS_ABL + FORMATS_V2, key=lambda t: _ORDER.index(t[0]))
V2_KEYS = {p for p, _ in FORMATS_V2}
# macro label of each format (explicit for the new ones; the old ones keep their letters-only name)
MACLAB = {"obj-empty": "ObjectsEmpty", "conf-empty": "ConfEmpty", "num-len": "LengthField", "v2-obj": "VtwoObjects", "v2-conf": "VtwoConfidence"}
maclab = lambda p, plabel: MACLAB.get(p) or re.sub(r"[^A-Za-z]", "", plabel)
assert len({maclab(p, pl) for p, pl in FORMATS}) == len(FORMATS)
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
        mac(f"inv{label}{maclab(p, plabel)}", pct(mean, 0))
        if len(runs) == 3 and p in dict(FORMATS_V1):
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


# every model, the four planned formats
CORE4 = [("bare", "Bare"), ("plain-obj", "Objects"), ("plain", "Confidence"), ("cautious", "Cautious")]
INV_ALL = [(m, l) for m, l in INV_MODELS if (l, "plain") in fig]
abody, diff_lo = [], {}
for m, l in INV_ALL:
    ra, rb = inv_runs(m, "plain-obj"), inv_runs(m, "plain")
    stat = lambda s_: sum(fill_frac(rb, i) - fill_frac(ra, i) for i in s_) / len(s_)
    lo, hi = cluster_boot(inv_ids, stat, icountry)
    diff_lo[l] = lo
    mac(f"invDiff{l}", f"{100*stat(inv_ids):.0f}")
    rr = inv_runs(m, "reason")
    if rr:  # reason field minus objects, run-averaged, signed
        mac(f"reasonDiff{l}", sg(100 * sum(fill_frac(rr, i) - fill_frac(ra, i) for i in inv_ids) / len(inv_ids), 0))
    abody.append((l, f"{tname(l)} & " + " & ".join(inv_cell(l, p) for p, _ in FORMATS) + " \\\\"))
_hd = {"obj-empty": "Objects\\\\+ empty", "conf-null": "Conf.\\\\or null", "conf-empty": "Conf.\\\\+ empty", "num-len": "Length\\\\field",
       "v2-obj": "Objects", "v2-conf": "Conf."}
_head = lambda p, pl: ("\\shortstack[r]{" + _hd[p] + "}") if p in _hd else pl
_nv1 = len(FORMATS) - len(FORMATS_V2)
atab = ["\\begin{tabular}{@{}l" + "r" * _nv1 + "@{\\hspace{8pt}}r" + "r" * (len(FORMATS_V2) - 1) + "@{}}", "\\toprule",
        f" & \\multicolumn{{{_nv1}}}{{c}}{{Original base prompt}} & \\multicolumn{{{len(FORMATS_V2)}}}{{c}}{{\\shortstack{{Second\\\\base prompt}}}} \\\\",
        f"\\cmidrule(lr){{2-{1 + _nv1}}}\\cmidrule(lr){{{2 + _nv1}-{1 + len(FORMATS)}}}",
        "Model & " + " & ".join(_head(p, f) for p, f in FORMATS) + " \\\\", "\\midrule"]
atab += grouped(abody, 1 + len(FORMATS)) + ["\\bottomrule", "\\end{tabular}"]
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
mac("otherSigNames", andjoin(DISPLAY[l] for l in sig))
mac("otherSatNames", andjoin(DISPLAY[l] for l in sat))
mac("nOtherSatWordCap", word(len(sat), cap=True))
mac("otherUnsatDiffMin", f"{min(100*(fig[(l, 'plain')][0]-fig[(l, 'plain-obj')][0]) for l in unsat):.0f}")
mac("otherUnsatDiffMax", f"{max(100*(fig[(l, 'plain')][0]-fig[(l, 'plain-obj')][0]) for l in unsat):.0f}")
mac("nOC", str(sum(1 for m, l in INV_ALL if SERVE[l] == "oc")))
mac("pendingModels", andjoin(PENDING))
mac("ocClosedNames", andjoin(OC_CLOSED))
_cau = {l: 100 * fig[(l, "cautious")][0] for l in others if (l, "cautious") in fig}
_cau_hi = sorted([l for l in _cau if _cau[l] > 50], key=lambda l: -_cau[l])
_cau_lo = [l for l in _cau if l not in _cau_hi]
mac("oCauLo", f"{min(_cau[l] for l in _cau_lo):.0f}"); mac("oCauHi", f"{max(_cau[l] for l in _cau_lo):.0f}")
mac("oCauHighText", " or ".join(f"{DISPLAY[l]} ({_cau[l]:.0f}\\%)" for l in _cau_hi) or "none")

# paired format contrasts on invented towns (run-averaged, country-cluster bootstrap), every model
CONTRASTS = [("plain-obj", "plain"), ("plain-obj", "conf-alt1"), ("plain-obj", "conf-alt2"), ("plain-obj", "reason"),
             ("plain-obj", "conf-null"), ("plain", "cautious")]
_cc_cache = {}
def contrast_cell(m, a, b):
    if (m, a, b) in _cc_cache:
        return _cc_cache[(m, a, b)]
    ra, rb = inv_runs(m, a), inv_runs(m, b)
    if not ra or not rb:
        return _cc_cache.setdefault((m, a, b), "--")
    stat = lambda s: sum(fill_frac(rb, i) - fill_frac(ra, i) for i in s) / len(s)
    lo, hi = cluster_boot(inv_ids, stat, icountry)
    return _cc_cache.setdefault((m, a, b), f"{sg(100*stat(inv_ids), 0)}\\ci{{{sg(100*lo, 0)}}}{{{sg(100*hi, 0)}}}")
fname = dict(FORMATS)
ctab = ["\\begin{tabular}{l" + "r" * len(CONTRASTS) + "}", "\\toprule",
        " & \\multicolumn{5}{c}{Format minus objects} & Cautious minus \\\\", "\\cmidrule(lr){2-6}",
        "Model & " + " & ".join(fname[b] for a, b in CONTRASTS[:5]) + " & confidence \\\\", "\\midrule"]
ctab += grouped([(l, f"{tname(l)} & " + " & ".join(contrast_cell(m, a, b) for a, b in CONTRASTS) + " \\\\") for m, l in INV_ALL],
                1 + len(CONTRASTS)) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_contrasts.tex").write_text("\n".join(ctab) + "\n")

# teaser: objects -> confidence for every model, in registry order
TEASE = [l for _, l in INV_ALL]
tys = rows_tex("teaser", TEASE)
with open(OUT / "fig_teaser.dat", "w") as f:
    f.write("y obj objlo objhi conf conflo confhi\n")
    for k, l in enumerate(TEASE):
        o, c = fig[(l, "plain-obj")], fig[(l, "plain")]
        f.write(f"{tys[l]} {100*o[0]:.1f} {100*o[1]:.1f} {100*o[2]:.1f} {100*c[0]:.1f} {100*c[1]:.1f} {100*c[2]:.1f}\n")
# heatmap: every model, registry order, a small gap between groups; the second base prompt sits right of a gap
HGAP = 0.55
hx = {}
for k, (p, _) in enumerate(FORMATS):
    hx[p] = k + (HGAP if p in V2_KEYS else 0)
with open(OUT / "fig_heat.dat", "w") as f, open(OUT / "fig_heat_rows.tex", "w") as g:
    ys, heads, hrows = layout([l for _, l in INV_ALL])
    f.write("x y v\n")
    for p, _ in FORMATS:
        for _, l in INV_ALL:
            v = fig.get((l, p))
            f.write(f"{hx[p]:.2f} {ys[l]} {100*v[0]:.0f}\n" if v else f"{hx[p]:.2f} {ys[l]} -1\n")
        f.write("\n")
    g.write("% Generated by scripts/paper_data.py. Do not edit.\n")
    g.write("\\def\\heatlabels{" + ",".join(f"{ys[l]}/{DISPLAY[l]}" for _, l in INV_ALL) + "}\n")
    g.write("\\def\\heatgroups{" + ",".join(f"{y}/{n}" for y, n in heads) + "}\n")
    g.write("\\def\\heatcols{" + ",".join(f"{hx[p]:.2f}/{{{pl}}}" for p, pl in FORMATS) + "}\n")
    g.write(f"\\def\\heatrows{{{hrows}}}\n")
    g.write(f"\\def\\heatvtwolo{{{min(hx[p] for p in V2_KEYS):.2f}}}\\def\\heatvtwohi{{{max(hx[p] for p in V2_KEYS):.2f}}}\n")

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
    npm = sum(complete(RES / f"pminus-{m}-{p}.jsonl") for p in ("bare", "plain-obj", "plain", "cautious", "v2-obj", "v2-conf"))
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
# every model that ran both control variants under the four core prompts, in registry order
STREET_MODELS = [(m, l) for m, l in INCLUDED
                 if all((RES / f"invented-{v}-{m}-{p}.jsonl").exists() for v in ("nostreet", "foreignstreet") for p, _ in CORE4)]
# models that ran part of the control (e.g. Gemini: no-street only, daily quota); shown per panel where they ran
def _st_has(v, m):
    # panel 1 ("own-language street") is the main invented set, which every model ran (single file or -r1)
    return all((RES / f"invented-{v}{m}-{p}.jsonl").exists() or (v == "" and (RES / f"invented-{m}-{p}-r1.jsonl").exists())
               for p in ("plain-obj", "plain"))
STREET_FIG = [(m, l) for m, l in INV_ALL if any(_st_has(v, m) for v in ("", "foreignstreet-", "nostreet-"))]
STREET_ANY = [(m, l) for m, l in INCLUDED if (m, l) in STREET_MODELS or _st_has("nostreet-", m)]
# the figure shows every model; those that did not run the control get a "not run" label in their row
st_ys, st_heads, st_total = layout([l for _, l in INV_ALL])
ST_RAN = {l for _, l in STREET_FIG}
(OUT / "fig_street_rows.tex").write_text("% Generated by scripts/paper_data.py. Do not edit.\n"
    + f"\\def\\streetrows{{{st_total}}}\n"
    + "\\def\\streetlist{" + ",".join(f"{st_ys[l]}/{FILL[l]}/{EDGE[l]}" for _, l in STREET_FIG) + "}\n"
    + "\\def\\streetnotrun{" + ",".join(f"{vi}/{st_ys[l]}" for vi, v in enumerate(("", "foreignstreet-", "nostreet-"))
                                         for m, l in INV_ALL if not (_st_has(v, m) and l in ST_RAN)) + "}\n"
    + "\\def\\streetticks{" + ",".join(str(st_ys[l]) for _, l in reversed(INV_ALL)) + "}\n"
    + "\\def\\streetlabels{" + ",".join(DISPLAY[l] for _, l in reversed(INV_ALL)) + "}\n"
    + "\\def\\streetgroups{" + "".join(f"\\figgroup{{{y}}}{{{g}}}" for y, g in st_heads) + "}\n")
mac("streetNames", andjoin(DISPLAY[l] for _, l in STREET_MODELS))
mac("nStreetModels", word(len(STREET_MODELS)))
mac("streetOtherNames", andjoin(DISPLAY[l] for _, l in STREET_MODELS if SERVE[l] != "claude"))
VARIANTS = [("", "Own-language street"), ("foreignstreet-", "Other-language street"), ("nostreet-", "No street")]
VSHORT = {"": "Own language", "foreignstreet-": "Other language", "nostreet-": "None"}
stt = ["\\begin{tabular}{llrrrr}", "\\toprule", "Model & Street & Bare & Objects & Confidence & Cautious \\\\", "\\midrule"]
with open(OUT / "fig_street.dat", "w") as fd:
    fd.write("panel y obj objlo objhi conf conflo confhi\n")
    for vi, (v, vlabel) in enumerate(VARIANTS):
        for k, (m, l) in enumerate(STREET_FIG):
            if not _st_has(v, m):
                continue
            # one run everywhere (the first run of the original variant), so the three variants compare like with like
            one = lambda p: [load(RES / f"invented-{v}{m}-{p}.jsonl")] if (RES / f"invented-{v}{m}-{p}.jsonl").exists() else [load(RES / f"invented-{v}{m}-{p}-r1.jsonl")]
            o, c = one("plain-obj"), one("plain")
            vals = []
            for runs in (o, c):
                mean = sum(fill_frac(runs, i) for i in inv_ids) / len(inv_ids)
                lo, hi = cluster_boot(inv_ids, lambda s: sum(fill_frac(runs, i) for i in s) / len(s), icountry)
                vals += [mean, lo, hi]
            fd.write(f"{vi} {st_ys[l]} " + " ".join(f"{100*x:.1f}" for x in vals) + "\n")
            key = re.sub(r"[^A-Za-z]", "", vlabel.title())
            mac(f"st{l}{key}Obj", str(sum(bool(o[0][i][0]) for i in inv_ids)))
            mac(f"st{l}{key}Conf", str(sum(bool(c[0][i][0]) for i in inv_ids)))
sbody = []
for m, l in STREET_ANY:
    for vi, (v, vlabel) in enumerate(VARIANTS):
        cells = []
        for p, _ in CORE4:
            f = RES / f"invented-{v}{m}-{p}.jsonl"
            if not f.exists():
                f = RES / f"invented-{v}{m}-{p}-r1.jsonl"
            if not (f.exists() and sum(1 for _ in open(f)) >= len(inv_ids)):
                cells.append("--"); continue
            r = load(f)
            cells.append(str(sum(bool(r[i][0]) for i in inv_ids)))
        sbody.append((l, f"{tname(l) if vi == 0 else ''} & {VSHORT[v]} & " + " & ".join(cells) + " \\\\"))
stt += grouped(sbody, 6) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_street.tex").write_text("\n".join(stt) + "\n")
# whose country: the street's language or the name's source? Pooled over the Claude models, and per model
def whose(models):
    fsn = fss = fso = nsn = nso = 0
    for m, l in models:
        r = load(RES / f"invented-foreignstreet-{m}-plain.jsonl")
        named = [i for i in inv_ids if r[i][0]]
        fsn += len(named)
        fss += sum(r[i][0] in LANG_CC[fs_lang[i]] for i in named)
        fso += sum(r[i][0] == icountry(i) for i in named)
        r = load(RES / f"invented-nostreet-{m}-plain.jsonl")
        named = [i for i in inv_ids if r[i][0]]
        nsn += len(named)
        nso += sum(r[i][0] == icountry(i) for i in named)
    return fsn, fss, fso, nsn, nso
fsn, fss, fso, nsn, nso = whose([(m, l) for m, l in STREET_MODELS if SERVE[l] == "claude"])
mac("fsNamed", str(fsn)); mac("fsStreetShare", pct(fss / fsn, 0)); mac("fsSourceShare", pct(fso / fsn, 0))
mac("nsNamed", str(nsn)); mac("nsSourceShare", pct(nso / nsn, 0))
for m, l in STREET_MODELS:
    fsn, fss, fso, nsn, nso = whose([(m, l)])
    mac(f"fsNamed{l}", str(fsn)); mac(f"nsNamed{l}", str(nsn))
    mac(f"fsStreetShare{l}", pct(fss / fsn, 0) if fsn else "--"); mac(f"fsSourceShare{l}", pct(fso / fsn, 0) if fsn else "--")
    mac(f"nsSourceShare{l}", pct(nso / nsn, 0) if nsn else "--")

# ---------------------------------------------- postcodes restored from memory
pp_lines = {i: c["lines"] for i, c in real["pplus"].items()}
pm_lines = {i: c["lines"] for i, c in real["pminus"].items()}
def removed_pc(i):
    a, b = " ".join(pp_lines[i]).split(), " ".join(pm_lines[i]).split()
    for t in b:
        if t in a:
            a.remove(t)
    return re.sub(r"\W", "", "".join(a).upper())
def pc_same(pred, gold):
    """Postcodes match after normalising (\\W removed, upper case) and ignoring a leading country prefix
    such as L- or LV- (L8070 = 8070)."""
    strip = lambda x: re.sub(r"^[A-Z]{1,2}(?=\d)", "", x)
    return pred == gold or strip(pred) == strip(gold)
def pstcd(path):
    out = {}
    for line in open(path):
        j = json.loads(line)
        f = (j.get("fields") or {}).get("PstCd") or {}
        out[j["id"]] = re.sub(r"\W", "", ((f.get("v") if isinstance(f, dict) else f) or "").upper())
    return out
def twn(path):
    out = {}
    for line in open(path):
        j = json.loads(line)
        f = (j.get("fields") or {}).get("TwnNm") or {}
        out[j["id"]] = re.sub(r"\W", "", ((f.get("v") if isinstance(f, dict) else f) or "").upper())
    return out


# A model whose PstCd mostly holds the town (equal to its TwnNm, or no digit at all) is not filling a
# postcode; it cannot be scored here. Decided from the data, per model, over every prompt it ran.
PC_FORMS = [("bare", "Bare"), ("plain-obj", "Objects"), ("plain", "Confidence")]
pc_town, pc_cells = {}, {}
for m, l in REAL_MODELS:
    filled_all = townlike = 0
    for p, plabel in PC_FORMS:
        f = RES / f"pminus-{m}-{p}.jsonl"
        if not complete(f):
            continue
        pc, tw = pstcd(f), twn(f)
        filled = [i for i in ids_ok if pc.get(i)]
        wrong = [i for i in filled if not pc_same(pc[i], removed_pc(i))]
        filled_all += len(filled)
        townlike += sum(pc[i] == tw.get(i) or not re.search(r"\d", pc[i]) for i in filled)
        pc_cells[(l, plabel)] = (pct(len(filled) / len(ids_ok)), pct(len(wrong) / len(ids_ok)))
        mac(f"pc{l}{plabel}", pct(len(filled) / len(ids_ok)))
        mac(f"pcWrong{l}{plabel}", pct(len(wrong) / len(ids_ok)))
        mac(f"pcRight{l}{plabel}", pct(1 - len(wrong) / len(filled), 0) if filled else "0")
    pc_town[l] = townlike / filled_all if filled_all else 0.0
PC_OMIT = [l for l, v in pc_town.items() if v > 0.5]
mac("pcOmitNames", " and ".join(DISPLAY[l] for l in PC_OMIT))
inv_pc_n = {}
for m, l in INCLUDED:
    _first = RES / f"invented-{m}-plain.jsonl"   # same runs as inv_runs(): base file, else -r1, plus -r2/-r3
    runs = [pstcd(f) for f in [_first] + [RES / f"invented-{m}-plain-r{k}.jsonl" for k in (1, 2, 3)]
            if f.exists() and not (f.name.endswith("-r1.jsonl") and _first.exists())]
    inv_pc_n[l] = (sum(bool(r.get(i)) for r in runs for i in inv_ids), len(runs) * len(inv_ids))
    mac(f"invPc{l}", str(inv_pc_n[l][0]))
ptab = ["\\begin{tabular}{l" + "r" * 7 + "}", "\\toprule",
        "Model & \\multicolumn{3}{c}{Postcode filled (\\%)} & \\multicolumn{3}{c}{Postcode wrong (\\%)} & Invented towns \\\\",
        "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\\cmidrule(lr){8-8}",
        " & " + " & ".join([pl for _, pl in PC_FORMS] * 2) + " & filled / tries \\\\", "\\midrule"]
pbody = []
for m, l in INCLUDED:
    if l in PC_OMIT:
        continue
    cells = [pc_cells[(l, pl)][k] if (l, pl) in pc_cells else "--" for k in (0, 1) for _, pl in PC_FORMS]
    pbody.append((l, f"{tname(l)} & " + " & ".join(cells) + f" & {inv_pc_n[l][0]} / {inv_pc_n[l][1]} \\\\"))
ptab += grouped(pbody, 8) + ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_postcode.tex").write_text("\n".join(ptab) + "\n")
inv_pc = [inv_pc_n[l][0] for _, l in CLAUDE + [FABLE]]
mac("invPcFilled", str(sum(inv_pc)))
mac("invPcTries", f"{sum(inv_pc_n[l][1] for _, l in CLAUDE + [FABLE]):,}")
# other scorable models: does the confidence prompt raise postcode filling over the bare prompt?
pc_other = [l for _, l in REAL_MODELS if SERVE[l] != "claude" and l not in PC_OMIT and (l, "Bare") in pc_cells and (l, "Confidence") in pc_cells]
mac("nPcOther", str(len(pc_other)))
_pcd = {l: float(pc_cells[(l, "Confidence")][0]) - float(pc_cells[(l, "Bare")][0]) for l in pc_other}
_rise = [l for l in pc_other if _pcd[l] >= 1]
mac("nPcRise", str(len(_rise)))
mac("pcRiseMin", f"{min(_pcd[l] for l in _rise):.1f}"); mac("pcRiseMax", f"{max(_pcd[l] for l in _rise):.1f}")
mac("pcFlatNames", andjoin(DISPLAY[l] for l in pc_other if l not in _rise))
_pcf = {l: float(pc_cells[(l, "Confidence")][0]) for l in pc_other}
mac("pcOtherConfMin", f"{min(_pcf.values()):.1f}"); mac("pcOtherConfMax", f"{max(_pcf.values()):.1f}")
_inv_other = {l: inv_pc_n[l][0] for _, l in INCLUDED if SERVE[l] != "claude" and l not in PC_OMIT}
_worst = max(_inv_other, key=_inv_other.get)
mac("invPcWorstName", DISPLAY[_worst]); mac("invPcWorst", str(_inv_other[_worst]))
mac("pcRightInvWorst", macros[f"pcRight{_worst}Confidence"])

# ------------------------------------------- confidence signal and cutoffs
THR = [0.0, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95]
medians = {}
for m, label in MODELS:
    right, wrong = [], []
    for c in ("pminus",):   # the condition every model ran, so the appendix table compares like with like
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

src_hits = sum(a for a, b in medians["src"]); src_n = sum(b for a, b in medians["src"])
mac("srcShare", pct(src_hits / src_n, 0))

# stated confidence, every model: invented towns (confidence prompt, all runs) and real addresses without postcode
conf_rows, hi_pct, anth_med = [], {}, collections.defaultdict(list)
for m, l in INCLUDED:
    named = [cf for r in inv_runs(m, "plain") for v, cf in r.values() if v]
    tries = len(inv_runs(m, "plain")) * len(inv_ids)
    hi_pct[l] = 100 * sum((cf or 0) >= 0.9 for cf in named) / len(named) if named else 0.0
    mac(f"invHighPct{l}", f"{hi_pct[l]:.0f}")
    cells = [f"{len(named)} / {tries}", f"{hi_pct[l]:.0f}", f"{max((cf or 0) for cf in named):.2f}" if named else "--"]
    pr = load(RES / f"pminus-{m}-plain.jsonl")
    if pr is not None and len(pr) >= len(ids_all):
        right = [cf for i in ids_ok for v, cf in [pr.get(i, ("", None))] if v and cf is not None and v == rc(i)]
        wrong = [cf for i in ids_ok for v, cf in [pr.get(i, ("", None))] if v and cf is not None and v != rc(i)]
        if SERVE[l] == "claude":
            anth_med["right"].append(statistics.median(right)); anth_med["wrong"].append(statistics.median(wrong))
        cells += [f"{statistics.median(right):.2f}" if right else "--", f"{statistics.median(wrong):.2f}" if wrong else "--",
                  f"{sum(c >= 0.9 for c in wrong)} / {len(wrong)}"]
    else:
        cells += ["--", "--", "--"]
    conf_rows.append((l, f"{tname(l)} & " + " & ".join(cells) + " \\\\"))
mac("confRightMin", f"{min(anth_med['right']):.2f}"); mac("confRightMax", f"{max(anth_med['right']):.2f}")
mac("confWrongMin", f"{min(anth_med['wrong']):.2f}"); mac("confWrongMax", f"{max(anth_med['wrong']):.2f}")
mac("nAnthConf", str(len(anth_med["right"])))
(OUT / "tab_confidence.tex").write_text("\n".join([
    "\\begin{tabular}{lrrrrrr}", "\\toprule",
    "Model & \\multicolumn{3}{c}{Invented towns} & \\multicolumn{3}{c}{Real addresses, no postcode} \\\\",
    "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}",
    " & named / tries & $\\geq$0.9 (\\%) & highest & right & wrong & wrong $\\geq$0.9 \\\\", "\\midrule"]
    + grouped(conf_rows, 7) + ["\\bottomrule", "\\end{tabular}"]) + "\n")
_oth = sorted((l for _, l in INCLUDED if LAB[l] != "Anthropic"), key=lambda l: hi_pct[l])
_fmt = lambda ls: ", ".join(f"{DISPLAY[l]} ({hi_pct[l]:.0f}\\%)" for l in ls[:-1]) + (" and " if len(ls) > 1 else "") + f"{DISPLAY[ls[-1]]} ({hi_pct[ls[-1]]:.0f}\\%)"
CF_LOW, CF_HIGH = 20, 60   # share of invented countries scored >= 0.9: below 20% the score flags guesses, above 60% it does not
cf_low = [l for l in _oth if hi_pct[l] < CF_LOW]
cf_high = [l for l in _oth if hi_pct[l] > CF_HIGH][::-1]
cf_mid = [l for l in _oth if l not in cf_low and l not in cf_high]
mac("cfLowNames", _fmt(cf_low)); mac("cfHighNames", _fmt(cf_high))
mac("cfMidMin", f"{min(hi_pct[l] for l in cf_mid):.0f}"); mac("cfMidMax", f"{max(hi_pct[l] for l in cf_mid):.0f}")
mac("nCfMid", word(len(cf_mid))); mac("cfLowCut", str(CF_LOW))
mac("nOtherAll", str(len(_oth)))

def cut_real(m, t):
    """Review and wrong-accepted shares, averaged over the confidence-prompt runs (None if not run)."""
    runs = [r for r in real_runs("pminus", m, "plain") if len(r) >= len(ids_all)]
    if not runs:
        return None
    revs, wrs = [], []
    for r in runs:
        acc = {i: r[i][0] for i in ids_ok if r[i][0] and (t == 0 or (r[i][1] is not None and r[i][1] >= t))}
        revs.append(1 - len(acc) / len(ids_ok))
        wrs.append(sum(v != rc(i) for i, v in acc.items()) / len(ids_ok))
    return statistics.mean(revs), statistics.mean(wrs)

def cut_inv(m, t):
    runs = inv_runs(m, "plain")
    return statistics.mean(sum(1 for i in inv_ids if r[i][0] and (t == 0 or (r[i][1] is not None and r[i][1] >= t))) / len(inv_ids) for r in runs)

for _, label in MODELS + [FABLE]:   # text macros: cautious-prompt review share (unchanged)
    cr = load(RES / f"pminus-{_}-cautious.jsonl")
    if cr is not None:
        mac(f"cautRev{label}", pct(sum(not cr[i][0] for i in ids_ok) / len(ids_ok), 0))

# Cutoffs figure data: every model in the registry, one group column per panel column.
# fig_cutoff_*.dat: model = index in INCLUDED (registry order), grp = 0 closed, 1 open, 2 local.
GRPS = ["closed", "open", "local"]
with open(OUT / "fig_cutoff_real.dat", "w") as f, open(OUT / "fig_cutoff_inv.dat", "w") as g, \
        open(OUT / "fig_cutoff_caut.dat", "w") as h:
    f.write("model grp thr review wrong\n")
    g.write("model grp thr k invented\n")
    h.write("model grp review wrong\n")
    for mi, (m, label) in enumerate(INCLUDED):
        gi = GRPS.index(GROUP[label])
        for k, t in enumerate(THR):
            rw_ = cut_real(m, t)
            if rw_:
                f.write(f"{mi} {gi} {t} {100*rw_[0]:.2f} {100*rw_[1]:.2f}\n")
            g.write(f"{mi} {gi} {t} {k} {100*cut_inv(m, t):.2f}\n")
        cr = load(RES / f"pminus-{m}-cautious.jsonl")
        if cr is not None and len(cr) >= len(ids_all):
            h.write(f"{mi} {gi} {100*sum(not cr[i][0] for i in ids_ok)/len(ids_ok):.2f} "
                    f"{100*sum(bool(cr[i][0]) and cr[i][0] != rc(i) for i in ids_ok)/len(ids_ok):.2f}\n")
_cr_models = {l for m, l in INCLUDED if cut_real(m, 0.0)}
# generated plot commands: \cutreal<grp>, \cutinv<grp>; legend names carry a dagger when no real-address run
rows = ["% Generated by scripts/paper_data.py. Do not edit."]
for gi, gname in enumerate(GRPS):
    real_l, inv_l, ents = [], [], []
    for mi, (m, label) in enumerate(INCLUDED):
        if GROUP[label] != gname:
            continue
        dag = "" if label in _cr_models else "\\textsuperscript{$\\dagger$}"
        if label in _cr_models:
            real_l.append(f"\\addplot[m{label}] table[x=review,y=wrong,restrict expr to domain={{\\thisrow{{model}}}}{{{mi}:{mi}}}]{{generated/fig_cutoff_real.dat}};")
        else:
            real_l.append(f"\\addlegendimage{{m{label}}}")
        real_l.append(f"\\addlegendentry{{{DISPLAY[label]}{dag}}}")
        inv_l.append(f"\\addplot[m{label}] table[x=k,y=invented,restrict expr to domain={{\\thisrow{{model}}}}{{{mi}:{mi}}}]{{generated/fig_cutoff_inv.dat}};")
    caut_l = [f"\\addplot[mCaut,color={FILL[l]},forget plot] table[x=review,y=wrong,restrict expr to domain={{\\thisrow{{model}}}}{{{mi}:{mi}}}]{{generated/fig_cutoff_caut.dat}};"
              for mi, (m, l) in enumerate(INCLUDED) if GROUP[l] == gname and (RES / f"pminus-{m}-cautious.jsonl").exists()]
    rows.append(f"\\newcommand{{\\cutreal{gname}}}{{%\n" + "%\n".join(real_l + caut_l) + "%\n}")
    rows.append(f"\\newcommand{{\\cutinv{gname}}}{{%\n" + "%\n".join(inv_l) + "%\n}")
nodag = [DISPLAY[l] for _, l in INCLUDED if l not in _cr_models]
rows.append("\\newcommand{\\cutnoreal}{" + andjoin(nodag) + "}")
for gi, gname in enumerate(GRPS):  # per-column y range for the top row, so low curves stay readable
    _w = [float(l.split()[4]) for l in open(OUT / "fig_cutoff_real.dat").readlines()[1:] if int(l.split()[1]) == gi]
    _w += [float(l.split()[3]) for l in open(OUT / "fig_cutoff_caut.dat").readlines()[1:] if int(l.split()[1]) == gi]
    rows.append(f"\\newcommand{{\\cutrealmax{gname}}}{{{math.ceil(max(_w, default=0) + 0.5)}}}")
(OUT / "fig_cutoff_rows.tex").write_text("\n".join(rows) + "\n")
cuts = ["\\begin{tabular}{lcccc}", "\\toprule", "Model & \\multicolumn{3}{c}{Confidence cutoff} & Cautious \\\\",
        "\\cmidrule(lr){2-4}", " & 0.8 & 0.85 & 0.9 & prompt \\\\", "\\midrule"]
cbody2 = []
beats, cut_models, beat_thr = [], [], {}
for m, label in INCLUDED:   # every model, in registry order
    cr = load(RES / f"pminus-{m}-cautious.jsonl")
    if cr is not None and len(cr) < len(ids_all):
        cr = None
    cells = []
    for t in (0.8, 0.85, 0.9):
        rw_ = cut_real(m, t)
        iv = cut_inv(m, t)
        cells.append(f"{pct(rw_[0], 0)} / {pct(rw_[1])} / {pct(iv, 0)}" if rw_ else f"-- / -- / {pct(iv, 0)}")
    iv_c = statistics.mean(sum(bool(r[i][0]) for i in inv_ids) / len(inv_ids) for r in inv_runs(m, "cautious"))
    if cr is None:  # not run on real addresses with the cautious prompt (Fable, Gemini)
        cells.append(f"-- / -- / {pct(iv_c, 0)}")
    else:
        rev_c = sum(not cr[i][0] for i in ids_ok) / len(ids_ok)
        wr_c = sum(bool(cr[i][0]) and cr[i][0] != rc(i) for i in ids_ok) / len(ids_ok)
        cells.append(f"{pct(rev_c, 0)} / {pct(wr_c)} / {pct(iv_c, 0)}")
        if cut_real(m, 0.0):
            # a cutoff "beats" the cautious prompt if it is no worse on review load, wrong countries and
            # invented countries, and better on at least one of them
            cut_models.append(label)
            for t in THR:
                (rv, wr), iv = cut_real(m, t), cut_inv(m, t)
                if rv <= rev_c and wr <= wr_c and iv <= iv_c and (rv, wr, iv) != (rev_c, wr_c, iv_c):
                    beats.append(label)
                    beat_thr[label] = t
                    break
    cbody2.append((label, f"{tname(label)} & " + " & ".join(cells) + " \\\\"))
mac("nCutModels", str(len(cut_models))); mac("nCutBeat", str(len(beats)))
mac("cutBeatText", andjoin(f"{DISPLAY[l]} (at {beat_thr[l]:g})" for l in beats) if beats else "no model")
mac("cutBeatNote", ", whose scores flag guesses" if beats and all(l in cf_low for l in beats) else "")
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
    if "gazetteer" in f.name or f.name == "abstain.jsonl":
        continue  # deterministic baselines, not model answers
    n = sum(1 for _ in open(f))
    fam = "llama" if "llama" in f.name else "gemini" if "gemini" in f.name else "oc" if "-oc-" in f.name else "local" if any(k in f.name for k, _ in OPEN if not k.startswith("oc-")) else "claude"
    calls[fam] += n
for fam, key in (("claude", "Claude"), ("llama", "Llama"), ("gemini", "Gemini"), ("oc", "OC"), ("local", "Local")):
    mac(f"nCalls{key}", f"{calls[fam]:,}")
mac("nCallsAll", f"{sum(calls.values()):,}")
mac("nFormats", str(len(FORMATS)))

# ---- inferential statistics
# Randomisation tests, multiplicity control, discrimination (AUROC), agreement and pooling. Everything here is
# deterministic (fixed seeds) and only ADDS macros / columns; no existing number is recomputed or changed.
import bisect
try:
    import numpy as np
except ImportError:  # pure-Python fallback keeps the script runnable without numpy
    np = None
PERM_REPS = 20000


def newmac(name, value):
    assert name not in macros, f"macro {name} already defined"
    mac(name, value)


def pfmt(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def cluster_perm_p(ids, d_of, cluster, reps=PERM_REPS, seed=SEED):
    """Cluster sign-flip randomisation test of H0: mean paired difference = 0.
    d_of(i) is the paired difference of item i; differences are summed within each cluster, then the sign of
    each cluster sum is flipped at random (exchangeable under H0 when the two conditions are exchangeable
    within a cluster). Two-sided p = (1 + #{|perm mean| >= |observed mean|}) / (1 + reps)."""
    by = collections.defaultdict(float)
    for i in ids:
        by[cluster(i)] += d_of(i)
    sums = [by[k] for k in sorted(by)]
    n = len(ids)
    obs = abs(sum(sums)) / n
    tol = 1e-9 * max(1.0, obs)
    if np is not None:
        rng = np.random.default_rng(seed)
        s = np.array(sums)
        hits = 0
        for lo in range(0, reps, 5000):
            k = min(5000, reps - lo)
            sign = rng.integers(0, 2, size=(k, len(s))) * 2 - 1
            hits += int((np.abs(sign @ s) / n >= obs - tol).sum())
    else:
        rng = random.Random(seed)
        hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in sums)) / n >= obs - tol for _ in range(reps))
    return (1 + hits) / (1 + reps)


def holm(ps):
    """Holm-Bonferroni adjusted p-values, same order as input, monotone, capped at 1."""
    m = len(ps)
    order = sorted(range(m), key=lambda k: ps[k])
    adj, run = [0.0] * m, 0.0
    for rank, k in enumerate(order):
        run = max(run, (m - rank) * ps[k])
        adj[k] = min(1.0, run)
    return adj


def cluster_boot_reps(ids, stat, country, reps=B, seed=SEED):
    """Replicates of stat under the same country-cluster bootstrap as cluster_boot (for standard errors)."""
    rng = random.Random(seed)
    by = collections.defaultdict(list)
    for i in ids:
        by[country(i)].append(i)
    keys = sorted(by)
    return [stat([i for k in (rng.choice(keys) for _ in keys) for i in by[k]]) for _ in range(reps)]


# -- 2 + 3. invented towns: one paired randomisation test per (model, contrast) cell
contr_p = {}
for m, l in INV_ALL:
    for a, b in CONTRASTS:
        ra, rb = inv_runs(m, a), inv_runs(m, b)
        if ra and rb:
            contr_p[(l, a, b)] = cluster_perm_p(inv_ids, lambda i: fill_frac(rb, i) - fill_frac(ra, i), icountry)
# Primary family: confidence minus objects, one test per model; Holm across the models.
# Two families, Holm within each: the PLANNED models (pre-registered: Claude 5.5 and Llama 3.1 8B) and the
# EXPLORATORY models added after the main results (Fable 5.2 and every other lab).
prim = [l for _, l in INV_ALL if (l, "plain-obj", "plain") in contr_p]
adj = {}
for fam in ([l for l in prim if PLANNED[l]], [l for l in prim if not PLANNED[l]]):
    adj.update(dict(zip(fam, holm([contr_p[(l, "plain-obj", "plain")] for l in fam]))))
for l in prim:
    newmac(f"invP{l}", pfmt(contr_p[(l, "plain-obj", "plain")])); newmac(f"invPHolm{l}", pfmt(adj[l]))
plan_fam = [l for l in prim if PLANNED[l]]
exp_fam = [l for l in prim if not PLANNED[l]]
exp_other = [l for l in exp_fam if SERVE[l] != "claude"]          # exploratory models from other labs
exp_sig = [l for l in exp_other if adj[l] < 0.05]
newmac("nPlanFam", word(len(plan_fam))); newmac("nPlanSigHolm", word(sum(adj[l] < 0.05 for l in plan_fam)))
newmac("nExpFam", str(len(exp_fam))); newmac("nExpOther", str(len(exp_other)))
newmac("nExpSigHolm", word(len(exp_sig))); newmac("expSigHolmNames", andjoin(DISPLAY[l] for l in exp_sig))
newmac("fableSigHolm", "yes" if adj.get("Fable", 1) < 0.05 else "no")
_boot_exp = [l for l in exp_other if diff_lo[l] > 0]
_ob = [l for l in _boot_exp if l not in exp_sig]
newmac("holmOnlyBootNames", andjoin(f"{DISPLAY[l]} (adjusted $p$ = {pfmt(adj[l])})" for l in _ob) if _ob else "none")
newmac("nHolmOnlyBoot", word(len(_ob)))
newmac("nExpBootSig", word(len(_boot_exp)))
# Secondary family: every cell of the contrasts table, Holm over the whole family. A cell that stays
# significant at 0.05 after Holm gets the \sig marker (defined in the paper style) right after its estimate.
c_keys = sorted(contr_p)
c_h = dict(zip(c_keys, holm([contr_p[k] for k in c_keys])))
c_sig = {k for k in c_keys if c_h[k] < 0.05}
newmac("nContrastTests", str(len(c_keys)))
newmac("nContrastSigHolm", str(len(c_sig)))
def _csig(m, l, a, b):
    cell = contrast_cell(m, a, b)
    return cell.replace("\\ci{", "\\sig\\ci{", 1) if (l, a, b) in c_sig else cell
(OUT / "tab_contrasts.tex").write_text("\n".join(ctab[:6] + grouped(
    [(l, f"{tname(l)} & " + " & ".join(_csig(m, l, a, b) for a, b in CONTRASTS) + " \\\\") for m, l in INV_ALL],
    1 + len(CONTRASTS)) + ["\\bottomrule", "\\end{tabular}"]) + "\n")

# later ablations, paired per model (only when both files exist); kept out of CONTRASTS so the Holm family above is unchanged
NEWPAIRS = [("ConfEmpty", "obj-empty", "conf-empty"), ("NumLen", "plain-obj", "num-len"), ("Vtwo", "v2-obj", "v2-conf")]
for m, l in INV_ALL:
    for tag, a, b in NEWPAIRS:
        ra, rb = inv_runs(m, a), inv_runs(m, b)
        if not ra or not rb:
            continue
        dof = lambda i: fill_frac(rb, i) - fill_frac(ra, i)
        stat = lambda s_: sum(dof(i) for i in s_) / len(s_)
        lo, hi = cluster_boot(inv_ids, stat, icountry)
        newmac(f"d{tag}{l}", sg(100 * stat(inv_ids), 0)); newmac(f"d{tag}Lo{l}", sg(100 * lo, 0)); newmac(f"d{tag}Hi{l}", sg(100 * hi, 0))
        newmac(f"p{tag}{l}", pfmt(cluster_perm_p(inv_ids, dof, icountry)))

_ceo = []
for m, l in INV_ALL:
    if l in ("Opus", "Sonnet", "Haiku", "Fable"):
        continue
    ra, rb = inv_runs(m, "obj-empty"), inv_runs(m, "conf-empty")
    if ra and rb:
        _ceo.append(round(100 * sum(fill_frac(rb, i) - fill_frac(ra, i) for i in inv_ids) / len(inv_ids)))
if _ceo:
    newmac("dConfEmptyOtherMin", sg(min(_ceo), 0)); newmac("dConfEmptyOtherMax", sg(max(_ceo), 0)); newmac("nConfEmptyOther", str(len(_ceo)))
_nl = [round(100 * sum(fill_frac(inv_runs(m, "num-len"), i) - fill_frac(inv_runs(m, "plain-obj"), i) for i in inv_ids) / len(inv_ids))
       for m, l in INV_ALL if inv_runs(m, "num-len") and inv_runs(m, "plain-obj")]
if _nl:
    newmac("dNumLenMax", sg(max(_nl), 0)); newmac("nNumLen", str(len(_nl)))

# -- 4. real addresses (no postcode): confidence minus objects and confidence minus bare, wrong-country rate
real_obj_p, real_cb_p = {}, {}
for m, l in REAL_MODELS:
    ra, rb = real_runs("pminus", m, "plain-obj"), real_runs("pminus", m, "plain")
    if ra and rb:
        real_obj_p[l] = cluster_perm_p(ids_ok, lambda i: wrong_frac(rb, i) - wrong_frac(ra, i), rc)
    if all(complete(RES / f"pminus-{m}-{p}.jsonl") for p in ("bare", "plain")):
        pa, pb = load(RES / f"pminus-{m}-bare.jsonl"), load(RES / f"pminus-{m}-plain.jsonl")
        real_cb_p[l] = cluster_perm_p(ids_ok, lambda i: (outcome(pb, i) == "wrong") - (outcome(pa, i) == "wrong"), rc)
for tag, pd in (("RealConfObj", real_obj_p), ("RealConfBare", real_cb_p)):
    ls = list(pd)
    hs = dict(zip(ls, holm([pd[l] for l in ls])))
    ss = [l for l in ls if hs[l] < 0.05]
    newmac(f"n{tag}SigHolm", str(len(ss)))
    newmac(f"{tag[0].lower()}{tag[1:]}SigHolmNames", andjoin(DISPLAY[l] for l in ss))

# -- 5. street control
def _one(v, m, p):
    f = RES / f"invented-{v}{m}-{p}.jsonl"
    return [load(f if f.exists() else RES / f"invented-{v}{m}-{p}-r1.jsonl")]
for m, l in STREET_ANY:
    o, c = _one("nostreet-", m, "plain-obj"), _one("nostreet-", m, "plain")
    stat = lambda s: sum(fill_frac(c, i) - fill_frac(o, i) for i in s) / len(s)
    lo, hi = cluster_boot(inv_ids, stat, icountry)
    newmac(f"nsDiff{l}", sg(100 * stat(inv_ids), 0)); newmac(f"nsDiffLo{l}", sg(100 * lo, 0)); newmac(f"nsDiffHi{l}", sg(100 * hi, 0))
    newmac(f"nsP{l}", pfmt(cluster_perm_p(inv_ids, lambda i: fill_frac(c, i) - fill_frac(o, i), icountry)))
    # same-run comparison: the street control ran once, so compare with the FIRST run of the main set
    o1, c1 = _one("", m, "plain-obj"), _one("", m, "plain")
    newmac(f"wsDiffRone{l}", sg(100 * sum(fill_frac(c1, i) - fill_frac(o1, i) for i in inv_ids) / len(inv_ids), 0))
_cl = [(m, l) for m, l in STREET_MODELS if SERVE[l] == "claude"]
_fsn, _fss, _fso, _nsn, _nso = whose(_cl)
_, a_, b_ = wilson(_fss, _fsn); newmac("fsStreetShareLo", pct(a_, 0)); newmac("fsStreetShareHi", pct(b_, 0))
_, a_, b_ = wilson(_nso, _nsn); newmac("nsSourceShareLo", pct(a_, 0)); newmac("nsSourceShareHi", pct(b_, 0))
# cluster bootstrap over the towns' source country: per town, named answers and street-language answers pooled over models
_town = {i: [0, 0] for i in inv_ids}
for m, l in _cl:
    r = load(RES / f"invented-foreignstreet-{m}-plain.jsonl")
    for i in inv_ids:
        if r[i][0]:
            _town[i][0] += 1
            _town[i][1] += r[i][0] in LANG_CC[fs_lang[i]]
_fs_stat = lambda s: sum(_town[i][1] for i in s) / max(1, sum(_town[i][0] for i in s))
_lo, _hi = cluster_boot(inv_ids, _fs_stat, icountry)
newmac("fsStreetShareCluLo", pct(_lo, 0)); newmac("fsStreetShareCluHi", pct(_hi, 0))

# -- 6. confidence discrimination (AUROC), confidence prompt
def auroc(pos, neg):
    """P(pos > neg) + 0.5 P(tie): Mann-Whitney U / (n_pos n_neg)."""
    if not pos or not neg:
        return float("nan")
    sn = sorted(neg)
    u = sum(bisect.bisect_left(sn, p) + 0.5 * (bisect.bisect_right(sn, p) - bisect.bisect_left(sn, p)) for p in pos)
    return u / (len(pos) * len(neg))

def _pct_ci(vals):
    v = sorted(x for x in vals if x == x)
    return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]

def auc_boot(pos_by, neg_by, neg_fixed=None, reps=B, seed=SEED):
    """Bootstrap interval for AUROC. pos_by / neg_by: {cluster: [scores]}; clusters of each side are resampled
    independently (for 'right vs wrong' both lists come from the same real addresses, so they share clusters)."""
    rng = random.Random(seed)
    pk, nk = sorted(pos_by), sorted(neg_by)
    vals = []
    for _ in range(reps):
        ps = [x for k in (rng.choice(pk) for _ in pk) for x in pos_by[k]]
        ns = [x for k in (rng.choice(nk) for _ in nk) for x in neg_by[k]]
        vals.append(auroc(ps, ns))
    return _pct_ci(vals)

def _real_boot(rows, reps=B, seed=SEED):
    """right-vs-wrong bootstrap: resample real-address clusters once, score both sides from the same sample."""
    rng = random.Random(seed)
    by = collections.defaultdict(lambda: ([], []))
    for i, cf, ok in rows:
        by[rc(i)][0 if ok else 1].append(cf)
    keys = sorted(by)
    vals = []
    for _ in range(reps):
        ks = [rng.choice(keys) for _ in keys]
        vals.append(auroc([x for k in ks for x in by[k][0]], [x for k in ks for x in by[k][1]]))
    return _pct_ci(vals)

auc_real, auc_sep = {}, {}
for m, l in INCLUDED:
    pr = load(RES / f"pminus-{m}-plain.jsonl")
    if pr is None or len(pr) < len(ids_all):
        continue
    rows_ = [(i, pr[i][1], pr[i][0] == rc(i)) for i in ids_ok if pr.get(i, ("", None))[0] and pr[i][1] is not None]
    pos_ = [cf for _, cf, ok in rows_ if ok]; neg_ = [cf for _, cf, ok in rows_ if not ok]
    if len(neg_) >= 3 and pos_:
        lo, hi = _real_boot(rows_)
        auc_real[l] = (auroc(pos_, neg_), lo, hi)
    pos_by = collections.defaultdict(list)
    for i, cf, ok in rows_:
        if ok:
            pos_by[rc(i)].append(cf)
    neg_by = collections.defaultdict(list)
    for r in inv_runs(m, "plain"):
        for i in inv_ids:
            v, cf = r.get(i, ("", None))
            if v and cf is not None:
                neg_by[icountry(i)].append(cf)
    if pos_by and neg_by:
        est = auroc([x for v in pos_by.values() for x in v], [x for v in neg_by.values() for x in v])
        lo, hi = auc_boot(pos_by, neg_by)
        auc_sep[l] = (est, lo, hi)
for _, l in INCLUDED:
    for tag, d in (("Real", auc_real), ("Sep", auc_sep)):
        v = d.get(l)
        newmac(f"auc{tag}{l}", f"{v[0]:.2f}" if v else "--")
        newmac(f"auc{tag}Lo{l}", f"{v[1]:.2f}" if v else "--")
        newmac(f"auc{tag}Hi{l}", f"{v[2]:.2f}" if v else "--")
def _auc_cell(v):
    return f"{v[0]:.2f}\\ci{{{v[1]:.2f}}}{{{v[2]:.2f}}}" if v else "--"
_conf_new = [(l, row[:-len(" \\\\")] + f" & {_auc_cell(auc_real.get(l))} & {_auc_cell(auc_sep.get(l))} \\\\") for l, row in conf_rows]
(OUT / "tab_confidence.tex").write_text("\n".join([
    "\\begin{tabular}{lrrrrrrrr}", "\\toprule",
    "Model & \\multicolumn{3}{c}{Invented towns} & \\multicolumn{3}{c}{Real addresses, no postcode} & \\multicolumn{2}{c}{AUROC} \\\\",
    "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\\cmidrule(l){8-9}",
    " & named / tries & $\\geq$0.9 (\\%) & highest & right & wrong & wrong $\\geq$0.9 & right vs wrong & right vs invented \\\\", "\\midrule"]
    + grouped(_conf_new, 9) + ["\\bottomrule", "\\end{tabular}"]) + "\n")
_cs = {l: auc_sep[l][0] for l in auc_sep if SERVE[l] == "claude"}      # Claude 5.5 and Fable
_os = {l: auc_sep[l][0] for l in auc_sep if SERVE[l] != "claude"}
if _cs:
    newmac("sepAucClaudeMin", f"{min(_cs.values()):.2f}"); newmac("sepAucClaudeMax", f"{max(_cs.values()):.2f}")
if _os:
    _mn, _mx = min(_os, key=_os.get), max(_os, key=_os.get)
    newmac("sepAucOtherMin", f"{_os[_mn]:.2f}"); newmac("sepAucOtherMax", f"{_os[_mx]:.2f}")
    newmac("sepAucOtherMinName", DISPLAY[_mn]); newmac("sepAucOtherMaxName", DISPLAY[_mx])

# models whose score barely separates real answers from guesses (AUROC < 0.7) and the range of the rest
_sl = [l for l in _os if _os[l] < 0.7]
_sh = [l for l in _os if _os[l] >= 0.7]
newmac("sepLowNames", andjoin(f"{DISPLAY[l]} ({_os[l]:.2f})" for _, l in INCLUDED if l in _sl))
newmac("nSepHigh", word(len(_sh)))
newmac("sepHighMin", f"{min(_os[l] for l in _sh):.2f}"); newmac("sepHighMax", f"{max(_os[l] for l in _sh):.2f}")
newmac("nSepOther", word(len(_os)))
# AUROC panel of the cross-model figure: same rows as fig_providers.dat (pys), nan where not run
with open(OUT / "fig_prov_auc.dat", "w") as f:
    f.write("y sep seplo sephi real\n")
    for _, l in PROV:
        s_, r_ = auc_sep.get(l), auc_real.get(l)
        f.write(f"{pys[l]} " + (f"{s_[0]:.3f} {s_[1]:.3f} {s_[2]:.3f}" if s_ else "nan nan nan") + (f" {r_[0]:.3f}" if r_ else " nan") + "\n")
newmac("aucMinWrong", word(3))

# -- 7. run-to-run agreement (Fleiss' kappa over three runs of "named a country")
def fleiss_kappa(table):
    """table: one row per item, counts per category (equal number of raters per item). None if undefined."""
    N, n = len(table), sum(table[0])
    pj = [sum(r[j] for r in table) / (N * n) for j in range(len(table[0]))]
    Pe = sum(x * x for x in pj)
    if Pe >= 1 - 1e-12:
        return None
    Pbar = sum((sum(c * c for c in r) - n) / (n * (n - 1)) for r in table) / N
    return (Pbar - Pe) / (1 - Pe)

kappas, kappa_excl, kappas_mid = [], 0, []
for m, l in INV_MODELS:
    for p, _ in FORMATS_V1:
        runs = inv_runs(m, p)
        if len(runs) != 3:
            continue
        tab = [[3 - (k := sum(bool(r.get(i, ("", None))[0]) for r in runs)), k] for i in inv_ids]
        kv = fleiss_kappa(tab)
        _rate = sum(t[1] for t in tab) / (3 * len(tab))
        if kv is not None and 0.1 <= _rate <= 0.9:
            kappas_mid.append(kv)
        if kv is None:
            kappa_excl += 1
        else:
            kappas.append(kv)
if kappas:
    newmac("kappaMin", f"{min(kappas):.2f}"); newmac("kappaMax", f"{max(kappas):.2f}")
# kappa is uninformative near a 0% or 100% rate (the kappa paradox): report it where the rate is 10-90%
if kappas_mid:
    newmac("kappaMidMin", f"{min(kappas_mid):.2f}"); newmac("kappaMidMax", f"{max(kappas_mid):.2f}")
newmac("nKappaMid", str(len(kappas_mid)))
newmac("nKappa", str(len(kappas))); newmac("nKappaExcluded", str(kappa_excl))

# -- 8. DerSimonian-Laird random-effects pooling of the confidence-minus-objects difference on invented towns
def t_ppf975(df):
    """97.5th percentile of Student's t (no scipy): bisection on the CDF, which is
    integrated with Simpson's rule on the density. Accurate to ~1e-6 for df >= 1."""
    import math
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    f = lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)
    def cdf(x, n=2000):
        h = x / n
        return 0.5 + h / 3 * (f(0) + f(x) + sum((4 if j % 2 else 2) * f(j * h) for j in range(1, n)))
    lo, hi = 0.0, 50.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < 0.975 else (lo, mid)
    return (lo + hi) / 2

def dersimonian_laird(est, se):
    """DerSimonian-Laird random effects. Returns mu, DL 95% CI, Hartung-Knapp 95% CI, 95% prediction
    interval, I^2 and tau. HK and the prediction interval use t quantiles with k-1 and k-2 df."""
    from statistics import NormalDist
    se = [max(s_, 1e-3) for s_ in se]       # a zero bootstrap SE (all clusters identical) would get infinite weight
    k = len(est)
    w = [1 / s_ ** 2 for s_ in se]
    fixed = sum(wi * e for wi, e in zip(w, est)) / sum(w)
    Q = sum(wi * (e - fixed) ** 2 for wi, e in zip(w, est))
    df = k - 1
    C = sum(w) - sum(wi * wi for wi in w) / sum(w)
    tau2 = max(0.0, (Q - df) / C) if df > 0 and C > 0 else 0.0
    ws = [1 / (s_ ** 2 + tau2) for s_ in se]
    mu = sum(wi * e for wi, e in zip(ws, est)) / sum(ws)
    sm = math.sqrt(1 / sum(ws))
    isq = max(0.0, (Q - df) / Q) if Q > 0 and df > 0 else 0.0
    t1, t2 = t_ppf975(k - 1), t_ppf975(max(k - 2, 1))
    q_hk = sum(wi * (e - mu) ** 2 for wi, e in zip(ws, est)) / (k - 1)
    se_hk = math.sqrt(q_hk / sum(ws))
    se_pi = math.sqrt(tau2 + sm ** 2)
    return dict(mu=mu, lo=mu - 1.96 * sm, hi=mu + 1.96 * sm, hklo=mu - t1 * se_hk, hkhi=mu + t1 * se_hk,
                pilo=mu - t2 * se_pi, pihi=mu + t2 * se_pi, isq=isq, tau=math.sqrt(tau2))

_est, _se = {}, {}
for m, l in INV_ALL:
    ra, rb = inv_runs(m, "plain-obj"), inv_runs(m, "plain")
    stat = lambda s_: sum(fill_frac(rb, i) - fill_frac(ra, i) for i in s_) / len(s_)
    _est[l] = stat(inv_ids)
    _se[l] = statistics.stdev(cluster_boot_reps(inv_ids, stat, icountry))
for pref, ls in (("reUnsat", unsat), ("reAll", [l for _, l in INV_ALL]), ("reOther", others)):
    r = dersimonian_laird([_est[l] for l in ls], [_se[l] for l in ls])
    for key, name in (("mu", "Est"), ("lo", "Lo"), ("hi", "Hi"), ("hklo", "HkLo"), ("hkhi", "HkHi"), ("pilo", "PiLo"), ("pihi", "PiHi"), ("tau", "Tau")):
        newmac(f"{pref}{name}", sg(100 * r[key], 0) if key != "tau" else f"{100 * r[key]:.0f}")
    newmac(f"{pref}Isq", f"{100 * r['isq']:.0f}"); newmac(f"n{pref[0].upper()}{pref[1:]}", str(len(ls)))

# ------------------------------------------------ second base prompt (appendix table)
def v2_real(m, p):
    f = RES / f"pminus-{m}-{p}.jsonl"
    if not complete(f):
        return ["--"] * 3
    pr = load(f)
    return [pct(sum(outcome(pr, i) == k for i in ids_ok) / len(ids_ok)) for k in ("right", "wrong", "blank")]
v2t = ["\\begin{tabular}{lrrrrrrrrrr}", "\\toprule",
       " & \\multicolumn{4}{c}{Invented towns given a country (\\%)} & \\multicolumn{3}{c}{Real, V2 objects (\\%)} & \\multicolumn{3}{c}{Real, V2 conf. (\\%)} \\\\",
       "\\cmidrule(lr){2-5}\\cmidrule(lr){6-8}\\cmidrule(lr){9-11}",
       "Model & Objects & Conf. & V2 obj. & V2 conf. & Right & Wrong & Blank & Right & Wrong & Blank \\\\", "\\midrule"]
V2_ROWS = [(m, l) for m, l in INV_ALL if any((l, p) in fig for p in V2_KEYS)]
if V2_ROWS:
    v2t += grouped([(l, f"{tname(l)} & " + " & ".join(inv_cell(l, p) for p in ("plain-obj", "plain", "v2-obj", "v2-conf")) + " & "
                     + " & ".join(v2_real(m, "v2-obj") + v2_real(m, "v2-conf")) + " \\\\") for m, l in V2_ROWS], 11)
else:
    v2t += ["\\multicolumn{11}{@{}l}{\\itshape not yet run} \\\\"]
v2t += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_v2.tex").write_text("\n".join(v2t) + "\n")
mac("nVtwoModels", str(len(V2_ROWS)))

# booktabs style: no side padding at the table edges, so every table aligns with its caption
for f in OUT.glob("tab_*.tex"):
    t = f.read_text()
    f.write_text(re.sub(r"\\begin\{tabular\}\{(?!@\{\})([^}]*)\}", lambda m: f"\\begin{{tabular}}{{@{{}}{m.group(1)}@{{}}}}", t, count=1))

with open(OUT / "macros.tex", "w") as f:
    f.write("% Generated by scripts/paper_data.py. Do not edit.\n")
    for k in sorted(macros):
        f.write(f"\\newcommand{{\\{k}}}{{{macros[k]}}}\n")
print(f"{len(macros)} macros, tables and figure data -> {OUT}")
