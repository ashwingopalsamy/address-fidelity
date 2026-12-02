"""Generate every number, table and figure-data file used by paper/main.tex.

Reads the committed cases and results; no model calls. Writes paper/generated/.
python3 -I scripts/paper_data.py
"""
import collections, json, math, pathlib, random, re, statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES, CASES, OUT = ROOT / "results/v03", ROOT / "data/cases/v03", ROOT / "paper/generated"
OUT.mkdir(parents=True, exist_ok=True)
CLAUDE = [("claude-opus-5-5", "Opus"), ("claude-sonnet-5-5", "Sonnet"), ("claude-haiku-5-5", "Haiku")]
MODELS = CLAUDE + [("llama3.1-8b", "Llama")]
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

tab = ["\\begin{tabular}{@{}llrrrr@{}}", "\\toprule",
       "Model & Prompt & \\multicolumn{2}{c}{Wrong (\\%)} & \\multicolumn{2}{c@{}}{Blank (\\%)} \\\\",
       "\\cmidrule(lr){3-4}\\cmidrule(l){5-6}", " & & PC & no PC & PC & no PC \\\\", "\\midrule"]
rw_lines = []
for m, label in MODELS:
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
        tab.append(f"{label if p == 'bare' else ''} & {plabel} & " + " & ".join(cells) + " \\\\")
        rwp = reweighted(preds["pminus"], ids_ok)
        lo, hi = strat_wilson(preds["pminus"], ids_ok)
        rw_lines.append(f"{label if p == 'bare' else ''} & {plabel} & {pct(rwp, 2)} & [{pct(lo, 2)}, {pct(hi, 2)}] \\\\")
        mac(f"rw{label}{plabel}", pct(rwp, 2))
        mac(f"rwhi{label}{plabel}", pct(hi, 2))
        for kind in ("wrong", "blank"):
            for c, cl in (("pplus", "P"), ("pminus", "N")):
                if preds[c] is not None:
                    mac(f"{kind}{label}{plabel}{cl}", pct(sum(outcome(preds[c], i) == kind for i in ids_all) / len(ids_all)))
    tab.append("\\addlinespace")
    rw_lines.append("\\addlinespace")
rw_lines = rw_lines[:-1]
tab[-1:] = ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_real.tex").write_text("\n".join(tab) + "\n")
(OUT / "tab_reweighted.tex").write_text("\\begin{tabular}{@{}llrr@{}}\n\\toprule\nModel & Prompt & Estimate (\\%) & Interval (\\%) \\\\\n\\midrule\n" + "\n".join(rw_lines) + "\n\\bottomrule\n\\end{tabular}\n")

# misleading stratum and postcode effect
for m, label in MODELS:
    for p, plabel in (("bare", "Bare"), ("plain", "Confidence")):
        pr = load(RES / f"pminus-{m}-{p}.jsonl")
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

eff = ["\\begin{tabular}{@{}lllrc@{}}", "\\toprule", "Model & Contrast & Condition & $\\Delta$ wrong (pp) & 95\\% CI \\\\", "\\midrule"]
for m, label in MODELS:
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
            eff.append(f"{label if c == 'pplus' else ''} & confidence $-$ objects & {cl}, {runs_note} & {100*d:+.1f} & [{100*lo:+.1f}, {100*hi:+.1f}] \\\\")
            mac(f"effConf{label}{'P' if c == 'pplus' else 'N'}", f"{100*d:+.1f}")
            mac(f"effConfAbs{label}{'P' if c == 'pplus' else 'N'}", f"{100*d:.1f}")
            mac(f"effConfLo{label}{'P' if c == 'pplus' else 'N'}", f"{100*lo:+.1f}")
            mac(f"effConfHi{label}{'P' if c == 'pplus' else 'N'}", f"{100*hi:+.1f}")
            mac(f"effConfP{label}{'P' if c == 'pplus' else 'N'}", ", ".join(f"{q:.2f}" for q in ps))
    for p, plabel in (("bare", "bare"), ("plain", "confidence")):
        a, b = load(RES / f"pplus-{m}-{p}.jsonl"), load(RES / f"pminus-{m}-{p}.jsonl")
        if a and b:
            d, lo, hi = diff_ci(a, b, ids_ok)
            eff.append(f" & no postcode $-$ postcode & {plabel} prompt & {100*d:+.1f} & [{100*lo:+.1f}, {100*hi:+.1f}] \\\\")
            mac(f"effPc{label}{plabel.capitalize()}", f"{100*d:.1f}")
            mac(f"effPcLo{label}{plabel.capitalize()}", f"{100*lo:+.1f}")
    eff.append("\\addlinespace")
eff[-1:] = ["\\bottomrule", "\\end{tabular}"]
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

icell = {}
fig = {}
stab = []
for m, label in MODELS:
    cells = []
    for p, plabel in FORMATS:
        runs = inv_runs(m, p)
        if not runs:
            cells.append("--")
            continue
        per_run = [sum(bool(r.get(i, ("", None))[0]) for i in inv_ids) / len(inv_ids) for r in runs]
        mean = statistics.mean(per_run)
        lo, hi = cluster_boot(inv_ids, lambda s: sum(fill_frac(runs, i) for i in s) / len(s), icountry)
        fig[(label, p)] = (mean, lo, hi)
        rng = f"\\rng{{{pct(min(per_run), 0)}}}{{{pct(max(per_run), 0)}}}" if len(runs) > 1 else ""
        icell[(label, p)] = f"\\heat{{{pct(mean, 0)}}}{{{pct(mean, 0)}{rng}}}"
        mac(f"inv{label}{re.sub(r'[^A-Za-z]', '', plabel)}", pct(mean, 0))
        if len(runs) == 3:
            same = sum(len({bool(r.get(i, ('', None))[0]) for r in runs}) == 1 for i in inv_ids)
            stab.append(same / len(inv_ids))
itab = ["\\begin{tabular}{@{}l" + "c" * len(FORMATS) + "@{}}", "\\toprule",
        "Model & " + " & ".join(f for _, f in FORMATS) + " \\\\", "\\midrule"]
for _, l in MODELS:
    itab.append(f"{l} & " + " & ".join(icell.get((l, p), "\\na") for p, _ in FORMATS) + " \\\\")
itab += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_invented.tex").write_text("\n".join(itab) + "\n")
if stab:
    mac("invStableMin", pct(min(stab), 0))
    mac("invStableMax", pct(max(stab), 0))

# paired format contrasts on invented towns (run-averaged, country-cluster bootstrap)
ctab = ["\\begin{tabular}{@{}llr@{}}", "\\toprule", "Model & Contrast & $\\Delta$, pp [95\\% CI] \\\\", "\\midrule"]
for m, label in MODELS:
    for a, b in (("plain-obj", "plain"), ("plain-obj", "conf-alt1"), ("plain-obj", "conf-alt2"), ("plain-obj", "reason"), ("plain-obj", "conf-null"), ("plain", "cautious")):
        ra, rb = inv_runs(m, a), inv_runs(m, b)
        if not ra or not rb:
            continue
        stat = lambda s: sum(fill_frac(rb, i) - fill_frac(ra, i) for i in s) / len(s)
        d = stat(inv_ids)
        lo, hi = cluster_boot(inv_ids, stat, icountry)
        name = dict(FORMATS)
        ctab.append(f"{label if (a, b) == ('plain-obj', 'plain') else ''} & {name[b]} $-$ {name[a]} & {100*d:+.0f} [{100*lo:+.0f}, {100*hi:+.0f}] \\\\")
    ctab.append("\\addlinespace")
ctab[-1:] = ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_contrasts.tex").write_text("\n".join(ctab) + "\n")

with open(OUT / "fig_invented.dat", "w") as f:
    f.write("format " + " ".join(f"{l} {l}lo {l}hi" for _, l in MODELS) + "\n")
    for k, (p, plabel) in enumerate(FORMATS):
        vals = []
        for _, l in MODELS:
            mean, lo, hi = fig.get((l, p), (float("nan"),) * 3)
            vals += [f"{100*mean:.1f}", f"{100*(mean-lo):.1f}", f"{100*(hi-mean):.1f}"]
        f.write(f"{k} " + " ".join(vals) + "\n")

# teaser: objects vs confidence on invented towns, one row per model (top to bottom)
with open(OUT / "fig_teaser.dat", "w") as f:
    f.write("y obj objlo objhi conf conflo confhi\n")
    for k, (_, l) in enumerate(MODELS):
        o, c = fig[(l, "plain-obj")], fig[(l, "plain")]
        f.write(f"{len(MODELS) - 1 - k} {100*o[0]:.1f} {100*o[1]:.1f} {100*o[2]:.1f} {100*c[0]:.1f} {100*c[1]:.1f} {100*c[2]:.1f}\n")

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
    for mi, (m, label) in enumerate(MODELS):
        for k, t in enumerate(THR):
            rev, wr = cut_real(m, t)
            f.write(f"{mi} {t} {100*rev:.2f} {100*wr:.2f}\n")
            g.write(f"{mi} {t} {k} {100*cut_inv(m, t):.2f}\n")
        cr = load(RES / f"pminus-{m}-cautious.jsonl")
        mac(f"cautRev{label}", pct(sum(not cr[i][0] for i in ids_ok) / len(ids_ok), 0))
cuts = ["\\begin{tabular}{@{}l" + "rrr" * 4 + "@{}}", "\\toprule",
        " & \\multicolumn{3}{c}{Cutoff 0.8} & \\multicolumn{3}{c}{Cutoff 0.85} & \\multicolumn{3}{c}{Cutoff 0.9} & \\multicolumn{3}{c@{}}{Cautious prompt} \\\\",
        "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\\cmidrule(lr){8-10}\\cmidrule(l){11-13}",
        "Model" + " & Rev. & Wrong & Inv." * 4 + " \\\\", "\\midrule"]
for m, label in MODELS:
    cr = load(RES / f"pminus-{m}-cautious.jsonl")
    cells = []
    for t in (0.8, 0.85, 0.9):
        rev, wr = cut_real(m, t)
        iv = cut_inv(m, t)
        cells.append(f"{pct(rev, 0)} & {pct(wr)} & {pct(iv, 0)}")
    rev = sum(not cr[i][0] for i in ids_ok) / len(ids_ok)
    wr = sum(bool(cr[i][0]) and cr[i][0] != rc(i) for i in ids_ok) / len(ids_ok)
    iv = statistics.mean(sum(bool(r[i][0]) for i in inv_ids) / len(inv_ids) for r in inv_runs(m, "cautious"))
    cells.append(f"{pct(rev, 0)} & {pct(wr)} & {pct(iv, 0)}")
    cuts.append(f"{label} & " + " & ".join(cells) + " \\\\")
cuts += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_cutoffs.tex").write_text("\n".join(cuts) + "\n")

claude_rw = [float(macros[k]) for k in macros if k.startswith("rw") and not k.startswith("rwhi") and "Llama" not in k]
claude_rwhi = [float(macros[k]) for k in macros if k.startswith("rwhi") and "Llama" not in k]
mac("rwClaudeMax", f"{max(claude_rw):.1f}")
mac("rwClaudeHiMax", f"{max(claude_rwhi):.1f}")
opus_wrong = [sum(outcome(r, i) == "wrong" for i in ids_ok) for r in real_runs("pminus", "claude-opus-5-5", "plain")]
mac("opusWrongRuns", ", ".join(str(x) for x in opus_wrong))
prevtxt = (ROOT / "results/v03/prevalence.md").read_text()
mac("nPrivacy", re.search(r"possible home address \(AU/NZ trust\)': (\d+)", prevtxt).group(1))
calls = collections.Counter()
for f in (ROOT / "results").glob("v0*/*.jsonl"):
    n = sum(1 for _ in open(f))
    calls["llama" if "llama" in f.name else "claude"] += n
mac("nCallsClaude", f"{calls['claude']:,}")
mac("nCallsLlama", f"{calls['llama']:,}")

with open(OUT / "macros.tex", "w") as f:
    f.write("% Generated by scripts/paper_data.py. Do not edit.\n")
    for k in sorted(macros):
        f.write(f"\\newcommand{{\\{k}}}{{{macros[k]}}}\n")
print(f"{len(macros)} macros, tables and figure data -> {OUT}")
