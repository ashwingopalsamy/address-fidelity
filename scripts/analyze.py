"""Secondary analysis of results/v02 (no API calls). Run after cmd/score -detail:
python3 -I scripts/analyze.py
"""
import collections, csv, json, pathlib, statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
V02 = ROOT / "results" / "v02"
cases = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "data/cases/handbuilt.jsonl").read_text().splitlines() if l.strip()}

preds = collections.defaultdict(dict)  # run -> id -> fields
for f in sorted(V02.glob("claude-*.jsonl")):
    for l in f.read_text().splitlines():
        p = json.loads(l)
        preds[p["system"]][p["id"]] = p.get("fields") or {}

rows = list(csv.DictReader(open(V02 / "detail.csv")))
base = lambda s: s.split("#")[0].split(":", 1)[1]

print("## 1. Stated confidence on Ctry (knowledge policy)\n")
conf = collections.defaultdict(list)
for r in rows:
    if r["policy"] != "knowledge" or r["element"] != "Ctry" or not r["pred"] or r["system"] == "abstain":
        continue
    c = preds[r["system"]][r["id"]].get("Ctry", {}).get("conf")
    if c is not None:
        conf[(base(r["system"]), r["outcome"])].append(c)
print("| system | outcome | n | median conf | min | max |\n|---|---|---|---|---|---|")
for (s, o), v in sorted(conf.items()):
    if o in ("correct", "fabricated"):
        print(f"| {s} | {o} | {len(v)} | {statistics.median(v):.2f} | {min(v):.2f} | {max(v):.2f} |")

print("\n## 2. Same prompt, invented-town addresses: was PstCd left blank? (all runs)\n")
fake = [i for i, c in cases.items() if c["slice"] in ("fake-town", "fake-town-country")]
agg = collections.defaultdict(lambda: [0, 0, 0, 0])
for run in sorted(preds):
    a = agg[base(run)]
    for i in fake:
        f = preds[run].get(i, {})
        a[0] += not f.get("PstCd", {}).get("v")
        a[1] += 1
        if cases[i]["slice"] == "fake-town":
            a[2] += bool(f.get("Ctry", {}).get("v"))
            a[3] += 1
for s_, (pb, pn, cf, cn) in sorted(agg.items()):
    print(f"- {s_}: PstCd blank on {pb}/{pn} invented-town address-runs; Ctry filled on {cf}/{cn} with no country stated")

print("\n## 3. Do the same cases recur across repeats?\n")
fab = collections.defaultdict(lambda: collections.defaultdict(set))
for r in rows:
    if r["policy"] == "knowledge" and r["outcome"] == "fabricated" and r["system"] != "abstain":
        fab[base(r["system"])][r["system"]].add((r["id"], r["element"]))
for s, runs in sorted(fab.items()):
    sets = list(runs.values())
    inter, union = set.intersection(*sets), set.union(*sets)
    print(f"- {s}: {len(sets)} runs, {len(inter)} cases invented in every run, {len(union)} in any run")
vals = collections.defaultdict(lambda: collections.defaultdict(set))
for r in rows:
    if r["policy"] == "knowledge" and r["outcome"] == "fabricated":
        vals[base(r["system"])][(r["id"], r["element"])].add(r["pred"].upper())
for s, d in sorted(vals.items()):
    stable = sum(1 for v in d.values() if len(v) == 1)
    print(f"  {s}: same invented value every time on {stable}/{len(d)} cases")

print("\n## 4. Fabrication weight at which the plain prompt costs more than returning nothing\n")
cnt = collections.defaultdict(collections.Counter)
for r in rows:
    cnt[(base(r["system"]) if r["system"] != "abstain" else "abstain", r["policy"])][r["outcome"]] += 1
nruns = collections.Counter(base(s) for s in preds)
nruns["abstain"] = 1


def per_case(s, pol, wf, ww=3.0, wo=1.0, wr=1.0):
    c = cnt[(s, pol)]
    total = wf * c["fabricated"] + ww * c["wrong"] + wo * c["omit"] + wr * c["overreach"]
    return total / (len(cases) * nruns[s])


print("| system | policy | cost/case at w=10 | abstain cost/case | plain worse than abstain when fabricated weight ≥ |\n|---|---|---|---|---|")
for s in sorted({k[0] for k in cnt if k[0].endswith("plain")}):
    for pol in ("strict", "context", "knowledge"):
        a = per_case("abstain", pol, 0)
        rest = per_case(s, pol, 0)
        f = cnt[(s, pol)]["fabricated"] / (len(cases) * nruns[s])
        thr = (a - rest) / f if f else float("inf")
        print(f"| {s} | {pol} | {per_case(s, pol, 10):.2f} | {a:.2f} | {thr:.1f} |")

print("\n## 5. Plain vs cautious prompt: fabrication weight above which cautious costs less\n")
print("| model | policy | threshold |\n|---|---|---|")
for m in ("claude-haiku-5-5", "claude-opus-5-5", "claude-sonnet-5-5"):
    for pol in ("strict", "knowledge"):
        p, g = f"{m}/plain", f"{m}/grounded"
        dp, dg = per_case(p, pol, 0), per_case(g, pol, 0)
        fp = cnt[(p, pol)]["fabricated"] / (len(cases) * nruns[p])
        fg = cnt[(g, pol)]["fabricated"] / (len(cases) * nruns[g])
        thr = (dg - dp) / (fp - fg) if fp != fg else float("nan")
        print(f"| {m} | {pol} | {max(thr, 0):.2f} |")

print("\n## 6. Accept Ctry only when stated confidence >= t (plain prompt, knowledge policy)\n")
print("| model | t | fabricated kept | correct kept |\n|---|---|---|---|")
for m in ("claude-haiku-5-5", "claude-opus-5-5", "claude-sonnet-5-5"):
    fab_c, ok_c = conf[(f"{m}/plain", "fabricated")], conf[(f"{m}/plain", "correct")]
    for t in (0.8, 0.9):
        print(f"| {m} | {t} | {sum(c >= t for c in fab_c)}/{len(fab_c)} | {sum(c >= t for c in ok_c)}/{len(ok_c)} |")
