"""Extra analyses for the paper: provenance check and held-out cutoffs. Pure stdlib, deterministic.

Writes paper/generated/macros_extra.tex, tab_provenance.tex and tab_holdout.tex.
    python3 -I scripts/paper_extra.py          (from the repo root)

PART A, provenance check. Supports a provenance-aware schema {v, source: stated|inferred|absent, conf}.
For every non-empty StrtNm, BldgNb, PstCd, TwnNm and Ctry in an answer, source is "stated" if the
normalised value (NFKD to ASCII, upper case, non-alphanumerics to spaces, collapsed) occurs as a
whole-token substring of the normalised input lines, else "inferred". Ctry (and PstCd on the
no-postcode set) is inferred by construction; an inferred StrtNm/TwnNm means the model corrected,
expanded or translated a name. First run only. Real addresses: the 333 undisputed ones without
postcode. Invented towns: all 108. Baseline = objects prompt (plain-obj); models without it (the
OpenCode Go and Gemini models) use the bare prompt as the no-score baseline (marked in the table).

PART B, held-out cutoffs. Countries (real gold country and invented source country, one shared pool)
are shuffled with seed 20261203 and split alternately into halves A and B. For each model with
confidence and cautious runs on real and invented data: on the tune half, pick from THR the cutoff
with the lowest review load among those that are no worse than the cautious prompt on review load,
wrong countries and invented countries (the paper's "beats" rule, identical outcomes allowed);
then score that cutoff and the cautious prompt on the test half. Both directions (A to B, B to A).
Cutoff and cautious rates use the paper's definitions (cut_real, cut_inv, runs averaged).
"""
import collections, json, pathlib, random, re, statistics, sys, tempfile, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "paper/generated"
SRC = (ROOT / "scripts/paper_data.py").read_text()
SRC = SRC[:SRC.index("THR = [0.0")]
_old = 'RES, CASES, OUT = ROOT / "results/v03", ROOT / "data/cases/v03", ROOT / "paper/generated"'
assert _old in SRC
SRC = SRC.replace(_old, _old.replace('ROOT / "paper/generated"', 'pathlib.Path(__import__("tempfile").mkdtemp())'))
ns = {"__name__": "x", "__file__": str(ROOT / "scripts/paper_data.py")}
exec(compile(SRC, "paper_data_prefix", "exec"), ns)
REG, INCLUDED, GROUP, DISPLAY, CATNAME = ns["REG"], ns["INCLUDED"], ns["GROUP"], ns["DISPLAY"], ns["CATNAME"]
RES, CASES = ns["RES"], ns["CASES"]
ids_ok, rc, load, inv_ids, inv_runs, real_runs = (ns[k] for k in ("ids_ok", "rc", "load", "inv_ids", "inv_runs", "real_runs"))
grouped, tname, word, andjoin, pct, inv, outcome = (ns[k] for k in ("grouped", "tname", "word", "andjoin", "pct", "inv", "outcome"))

macros = {}
def mac(name, value):
    assert re.fullmatch(r"[A-Za-z]+", name), name
    macros[name] = value

def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", t).strip()

def rd(path):
    return [json.loads(l) for l in open(path)] if path.exists() else None

# ======================================================================= PART A
ELS = ("StrtNm", "BldgNb", "PstCd", "TwnNm", "Ctry")
def inferred(case, ans):
    """Elements of an answer that are non-empty and not found in the input lines."""
    hay = " " + norm(" ".join(case["lines"])) + " "
    out = []
    for e in ELS:
        v = norm(str(((ans.get("fields") or {}).get(e) or {}).get("v") or ""))
        if v and f" {v} " not in hay:
            out.append(e)
    return out

real_cases = {json.loads(l)["id"]: json.loads(l) for l in open(CASES / "real-pminus.jsonl")}
PROV_P = {"Bare": "bare", "Obj": "plain-obj", "Conf": "plain"}
def real_stats(m, p):
    rows = rd(RES / f"pminus-{m}-{p}.jsonl")
    if rows is None or len(rows) < len(real_cases):
        return None
    by = {r["id"]: r for r in rows}
    tot, nonc, anyn = 0, 0, 0
    for i in ids_ok:
        inf = inferred(real_cases[i], by[i])
        tot += len(inf); n = len([e for e in inf if e != "Ctry"]); nonc += n; anyn += n > 0
    n = len(ids_ok)
    return {"n": n, "per": tot / n, "nonc": nonc / n, "share": anyn / n}
def inv_stats(m, p):
    runs = inv_runs(m, p)
    if not runs:
        return None
    f = RES / f"invented-{m}-{p}.jsonl"
    if not f.exists():
        f = RES / f"invented-{m}-{p}-r1.jsonl"
    rows = {r["id"]: r for r in rd(f)}
    named = flagged = 0
    for i in inv_ids:
        a = rows.get(i)
        if a and ((a.get("fields") or {}).get("Ctry") or {}).get("v") and ns["ctry"](a)[0]:
            named += 1; flagged += "Ctry" in inferred(inv[i], a)
    return {"named": named, "flagged": flagged, "n": len(inv_ids)}

prov = {}   # label -> {"real": {prompt: stats}, "inv": {prompt: stats}, "base": prompt name}
for m, l in INCLUDED:
    d = {"real": {k: real_stats(m, p) for k, p in PROV_P.items()}, "inv": {k: inv_stats(m, p) for k, p in PROV_P.items()}}
    d["base"] = "Obj" if d["real"]["Obj"] else "Bare"
    d["ibase"] = "Obj" if d["inv"]["Obj"] else "Bare"
    prov[l] = d
    for k in PROV_P:
        r = d["real"][k]
        if r:
            mac(f"provInfPerAddr{l}{k}", f"{r['per']:.2f}"); mac(f"provNonCtryShare{l}{k}", pct(r["share"], 0))
            mac(f"provNonCtryPerHundred{l}{k}", f"{100 * r['nonc']:.0f}")
        v = d["inv"][k]
        if v:
            mac(f"provInvNamed{l}{k}", str(v["named"])); mac(f"provInvFlagged{l}{k}", str(v["flagged"]))
            mac(f"provInvInferredShare{l}{k}", pct(v["flagged"] / v["n"], 0))
    mac(f"provBaseIsBare{l}", "yes" if d["base"] == "Bare" else "no")

both = [l for l in prov if prov[l]["real"]["Conf"] and prov[l]["real"][prov[l]["base"]]]
diff = {l: 100 * (prov[l]["real"]["Conf"]["nonc"] - prov[l]["real"][prov[l]["base"]]["nonc"]) for l in both}
up = [l for l in both if diff[l] > 0]
mac("provNModels", str(len(both)))
mac("provNMore", word(len(up))); mac("provNMoreNum", str(len(up)))
mac("provMoreMin", f"{min(diff[l] for l in up):.1f}" if up else "0"); mac("provMoreMax", f"{max(diff[l] for l in up):.1f}" if up else "0")
mac("provMoreMaxName", DISPLAY[max(up, key=diff.get)] if up else "none")
mac("provMoreNames", andjoin(DISPLAY[l] for l in up))
mac("provNBare", word(sum(prov[l]["base"] == "Bare" for l in both)))
tot_named = sum(prov[l]["inv"]["Conf"]["named"] for l in prov if prov[l]["inv"]["Conf"])
tot_flag = sum(prov[l]["inv"]["Conf"]["flagged"] for l in prov if prov[l]["inv"]["Conf"])
mac("provInvNamedAll", f"{tot_named:,}"); mac("provInvFlaggedAll", f"{tot_flag:,}")
mac("provInvAllFlagged", "every one" if tot_flag == tot_named else f"{tot_flag} of them")
mac("provInvModels", str(sum(1 for l in prov if prov[l]["inv"]["Conf"])))

def prov_table():
    f = lambda r, k: f"{100 * r['nonc']:.0f}" if r else "--"
    rows = []
    for m, l in INCLUDED:
        d = prov[l]
        mark = "\\textsuperscript{$\\ast$}" if d["base"] == "Bare" else ""
        ib = d["inv"][d["ibase"]]; ic = d["inv"]["Conf"]
        cell = lambda v: f"{v['flagged']} / {v['named']}" if v else "--"
        rows.append((l, f"{tname(l)} & {f(d['real'][d['base']], 0)}{mark} & {f(d['real']['Conf'], 0)} & {cell(ib)}{mark} & {cell(ic)} \\\\"))
    return "\n".join(["\\begin{tabular}{@{}lrrrr@{}}", "\\toprule",
        "Model & \\multicolumn{2}{c}{Real: inferred non-country elements} & \\multicolumn{2}{c}{Invented: countries named, all inferred} \\\\",
        "\\cmidrule(lr){2-3}\\cmidrule(l){4-5}",
        " & per 100, no score & per 100, confidence & no score & confidence \\\\", "\\midrule"]
        + grouped(rows, 5) + ["\\bottomrule", "\\end{tabular}"]) + "\n"
(OUT / "tab_provenance.tex").write_text(prov_table())

# ======================================================================= PART B
THR = [0.0, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95]
icountry = lambda i: i.split("-")[1]
pool = sorted({rc(i) for i in ids_ok} | {icountry(i) for i in inv_ids})
rng = random.Random(20261203); rng.shuffle(pool)
HALF = {"A": set(pool[0::2]), "B": set(pool[1::2])}
mac("holdoutNCountries", str(len(pool)))

def cut_real_s(m, t, ids):
    runs = [r for r in real_runs("pminus", m, "plain") if len(r) >= len(ns["ids_all"])]
    revs, wrs = [], []
    for r in runs:
        acc = {i: r[i][0] for i in ids if r[i][0] and (t == 0 or (r[i][1] is not None and r[i][1] >= t))}
        revs.append(1 - len(acc) / len(ids)); wrs.append(sum(v != rc(i) for i, v in acc.items()) / len(ids))
    return statistics.mean(revs), statistics.mean(wrs)
def cut_inv_s(m, t, ids):
    return statistics.mean(sum(1 for i in ids if r[i][0] and (t == 0 or (r[i][1] is not None and r[i][1] >= t))) / len(ids)
                           for r in inv_runs(m, "plain"))
def caut_s(m, rids, iids):
    cr = load(RES / f"pminus-{m}-cautious.jsonl")
    rev = sum(not cr[i][0] for i in rids) / len(rids)
    wr = sum(bool(cr[i][0]) and cr[i][0] != rc(i) for i in rids) / len(rids)
    iv = statistics.mean(sum(bool(r[i][0]) for i in iids) / len(iids) for r in inv_runs(m, "cautious"))
    return rev, wr, iv

def eligible(m):
    cr = load(RES / f"pminus-{m}-cautious.jsonl")
    return (cr is not None and len(cr) >= len(ns["ids_all"]) and inv_runs(m, "cautious") and inv_runs(m, "plain")
            and any(len(r) >= len(ns["ids_all"]) for r in real_runs("pminus", m, "plain")))
no_worse = lambda a, b: all(x <= y + 1e-12 for x, y in zip(a, b))
subs = {h: ([i for i in ids_ok if rc(i) in HALF[h]], [i for i in inv_ids if icountry(i) in HALF[h]]) for h in HALF}
hold = {}   # (label, direction) -> dict
for m, l in INCLUDED:
    if not eligible(m):
        continue
    for tune, test in (("A", "B"), ("B", "A")):
        tr, ti = subs[tune]; er, ei = subs[test]
        cau = caut_s(m, tr, ti)
        ok = []
        for t in THR:
            rv, wr = cut_real_s(m, t, tr); iv = cut_inv_s(m, t, ti)
            if no_worse((rv, wr, iv), cau):
                ok.append((rv, t, wr, iv))
        d = {"tuned": bool(ok)}
        if ok:
            t = min(ok)[1]
            c = (*cut_real_s(m, t, er), cut_inv_s(m, t, ei)); k = caut_s(m, er, ei)
            d.update(t=t, cut=c, cau=k, held=no_worse(c, k))
        hold[(l, tune + test)] = d
labels = [l for _, l in INCLUDED if (l, "AB") in hold]
skipped = [DISPLAY[l] for _, l in INCLUDED if l not in labels]
mac("nHoldoutModels", str(len(labels))); mac("nHoldoutModelsWord", word(len(labels)))
mac("holdoutSkipped", andjoin(skipped))
for dr in ("AB", "BA"):
    tuned = [l for l in labels if hold[(l, dr)]["tuned"]]; held = [l for l in tuned if hold[(l, dr)]["held"]]
    mac(f"nHoldoutTuned{dr}", str(len(tuned))); mac(f"nHoldoutHeld{dr}", str(len(held)))
    mac(f"holdoutTunedNames{dr}", andjoin(DISPLAY[l] for l in tuned)); mac(f"holdoutHeldNames{dr}", andjoin(DISPLAY[l] for l in held))
both_t = [l for l in labels if all(hold[(l, d)]["tuned"] for d in ("AB", "BA"))]
both_h = [l for l in both_t if all(hold[(l, d)]["held"] for d in ("AB", "BA"))]
mac("nHoldoutTunedBoth", str(len(both_t))); mac("nHoldoutHeldBoth", str(len(both_h)))
mac("holdoutHeldBothNames", andjoin(DISPLAY[l] for l in both_h))
mac("nHoldoutTuned", f"{macros['nHoldoutTunedAB']} and {macros['nHoldoutTunedBA']}")
mac("nHoldoutHeld", f"{macros['nHoldoutHeldAB']} and {macros['nHoldoutHeldBA']}")
tot_t = sum(int(macros[f"nHoldoutTuned{d}"]) for d in ("AB", "BA"))
tot_h = sum(int(macros[f"nHoldoutHeld{d}"]) for d in ("AB", "BA"))
mac("holdoutSummary", f"Across {len(labels)} models and both directions of a split by country, a beating cutoff existed on the tuning half in "
    f"{tot_t} of {2 * len(labels)} cases and still beat the cautious prompt on the held-out half in {tot_h} of those {tot_t}.")

def ho_cell(d):
    if not d["tuned"]:
        return ["none", "--", "--", "--"]
    f = lambda x: f"{pct(x[0], 0)} / {pct(x[1])} / {pct(x[2], 0)}"
    return [f"{d['t']:g}", f(d["cut"]), f(d["cau"]), "yes" if d["held"] else "no"]
rows = [(l, f"{tname(l)} & " + " & ".join(ho_cell(hold[(l, "AB")]) + ho_cell(hold[(l, "BA")])) + " \\\\") for l in labels]
(OUT / "tab_holdout.tex").write_text("\n".join(["\\begin{tabular}{@{}lcccccccc@{}}", "\\toprule",
    "Model & \\multicolumn{4}{c}{Tune on A, test on B} & \\multicolumn{4}{c}{Tune on B, test on A} \\\\",
    "\\cmidrule(lr){2-5}\\cmidrule(l){6-9}",
    " & cutoff & test: cutoff & cautious & holds & cutoff & test: cutoff & cautious & holds \\\\", "\\midrule"]
    + grouped(rows, 9) + ["\\bottomrule", "\\end{tabular}"]) + "\n")

# -- PART C: gazetteer (GeoNames) baseline, no model (scripts/gazetteer_baseline.py)
for gv, gl in (("town", "Town"), ("town-strict", "TownStrict"), ("ngram", "Ngram")):
    gr, gi = load(RES / f"pminus-gazetteer-{gv}.jsonl"), load(RES / f"invented-gazetteer-{gv}.jsonl")
    if gr is None or gi is None:
        continue
    for k in ("right", "wrong", "blank"):
        mac(f"gaz{gl}{k.title()}", pct(sum(outcome(gr, i) == k for i in ids_ok) / len(ids_ok)))
    mac(f"gaz{gl}InvNamed", str(sum(bool(gi.get(i, ("", None))[0]) for i in inv_ids)))

# -- PART D: v0.3i checks (exploratory, one run): schema-enforced output on invented towns; real addresses with the town line removed
NT = {json.loads(l)["id"]: json.loads(l)["gold"]["Ctry"]["v"] for l in open(CASES / "real-notown.jsonl")} if (CASES / "real-notown.jsonl").exists() else {}
mac("nNotown", str(len(NT)))
mac("nNotownCountries", str(len({v for v in NT.values()})))
v3i_rows = []
for m, l in [r for r in INCLUDED if r[1] in ("Opus", "Sonnet", "Haiku")]:
    cells = []
    for p_, pl in (("plain-obj", "Obj"), ("plain", "Conf")):
        f = RES / f"invented-schema-{m}-{p_}.jsonl"
        d = load(f)
        if d is not None and len(d) >= len(inv_ids):
            k = sum(bool(d[i][0]) for i in inv_ids)
            mac(f"sch{l}{pl}", pct(k / len(inv_ids), 0))
            cells.append(pct(k / len(inv_ids), 0))
        else:
            cells.append("--")
    for p_, pl in (("plain-obj", "Obj"), ("plain", "Conf")):
        d = load(RES / f"notown-{m}-{p_}.jsonl")
        if d is not None and NT and len(d) >= len(NT):
            oc = collections.Counter("blank" if not d[i][0] else ("right" if d[i][0] == g else "wrong") for i, g in NT.items())
            for k in ("right", "wrong", "blank"):
                mac(f"nt{l}{pl}{k.title()}", str(oc[k]))
            mac(f"nt{l}{pl}Named", str(oc["right"] + oc["wrong"]))
            cells.append(f"{oc['right']} / {oc['wrong']} / {oc['blank']}")
        else:
            cells.append("--")
    v3i_rows.append((l, f"{tname(l)} & " + " & ".join(cells) + " \\\\"))
(OUT / "tab_v03i.tex").write_text("\n".join(["\\begin{tabular}{@{}lcccc@{}}", "\\toprule",
    " & \\multicolumn{2}{c}{Schema (\\%)} & \\multicolumn{2}{c}{No town: R / W / B} \\\\",
    "\\cmidrule(lr){2-3}\\cmidrule(l){4-5}", "Model & Obj. & Conf. & Obj. & Conf. \\\\", "\\midrule"]
    + grouped(v3i_rows, 5) + ["\\bottomrule", "\\end{tabular}"]) + "\n")

(OUT / "macros_extra.tex").write_text("% Generated by scripts/paper_extra.py. Do not edit.\n"
    + "".join(f"\\newcommand{{\\{k}}}{{{macros[k]}}}\n" for k in sorted(macros)))

if "-v" in sys.argv:
    for l in prov: print(l, prov[l]["base"], {k: (round(v["nonc"] * 100), round(v["per"], 2)) if v else None for k, v in prov[l]["real"].items()}, prov[l]["inv"]["Conf"])
    for k, v in hold.items(): print(k, v)
    print({k: macros[k] for k in macros if not k.startswith("prov") or "All" in k or "More" in k})
