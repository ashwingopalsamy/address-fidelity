"""Experiment 3: accept the country only at confidence >= t, else send to review.

Uses the confidence ("plain") prompt answers already in results/v03; no model calls.
Writes results/v03/thresholds.md and results/v03/thresholds.svg.
python3 -I scripts/v03_thresholds.py
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results/v03"
MODELS = [("claude-opus-5-5", "Opus 5.5"), ("claude-sonnet-5-5", "Sonnet 5.5"),
          ("claude-haiku-5-5", "Haiku 5.5"), ("llama3.1-8b", "Llama 3.1 8B"),
          ("qwen3-14b", "Qwen3 14B"), ("gemma4-12b", "Gemma 4 12B")]
THRESHOLDS = [0.0, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95]
PLACEHOLDERS = {"XX", "ZZ"}  # user-assigned codes; any value that is not a two-letter code also counts as empty
AUDIT = json.load(open(ROOT / "data/cases/v03/audit.json"))


def cases(name):
    return {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / f"data/cases/v03/{name}.jsonl")}


def preds(path):
    if not path.exists():
        return None
    out = {}
    for l in open(path):
        p = json.loads(l)
        f = (p.get("fields") or {}).get("Ctry") or {}
        v = (f.get("v") or "").strip().upper()
        out[p["id"]] = ("" if v in PLACEHOLDERS or not re.fullmatch(r"[A-Z]{2}", v) else v, f.get("conf"))
    return out


def runs_of(prefix):
    """The base file plus any -r2/-r3 repeats; rates are averaged over runs."""
    out = [preds(RES / f"{prefix}.jsonl")]
    out += [preds(RES / f"{prefix}-r{r}.jsonl") for r in (2, 3) if (RES / f"{prefix}-r{r}.jsonl").exists()]
    return [x for x in out if x is not None]


def real_curve(cond, m):
    cs = {i: c for i, c in cases(f"real-{cond}").items() if i not in AUDIT}
    runs, ca = runs_of(f"{cond}-{m}-plain"), preds(RES / f"{cond}-{m}-cautious.jsonl")
    if not runs:
        return None
    n = len(cs)
    pts = []
    for t in THRESHOLDS:
        revs, wrongs = [], []
        for pl in runs:
            ok = {i: v for i, (v, c) in ((i, pl.get(i, ("", None))) for i in cs) if v and (t == 0 or (c is not None and c >= t))}
            revs.append(100 * (n - len(ok)) / n)
            wrongs.append(100 * sum(v != cs[i]["gold"]["Ctry"]["v"] for i, v in ok.items()) / n)
        pts.append((t, sum(revs) / len(revs), sum(wrongs) / len(wrongs)))
    caut = None
    if ca:
        got = {i: ca.get(i, ("", None))[0] for i in cs}
        caut = (100 * sum(not v for v in got.values()) / n, 100 * sum(bool(v) and v != cs[i]["gold"]["Ctry"]["v"] for i, v in got.items()) / n)
    return n, pts, caut


def invented_curve(m):
    cs = cases("invented")
    runs = runs_of(f"invented-{m}-plain") + [preds(RES / f"invented-{m}-plain-r{r}.jsonl") for r in (1,) if (RES / f"invented-{m}-plain-r1.jsonl").exists()]
    cruns = runs_of(f"invented-{m}-cautious")
    n = len(cs)
    pts = []
    for t in THRESHOLDS:
        named = sum(sum(1 for i in cs if pl.get(i, ("", None))[0] and (t == 0 or (pl[i][1] is not None and pl[i][1] >= t))) for pl in runs) / len(runs)
        pts.append((t, 100 * (n - named) / n, 100 * named / n))
    cn = sum(sum(bool(ca.get(i, ("", None))[0]) for i in cs) for ca in cruns) / len(cruns)
    caut = (100 * (n - cn) / n, 100 * cn / n)
    return n, pts, caut


lines = ["# Experiment 3: confidence cutoff versus the cautious prompt", "",
         "Accept the model's country only if its stated confidence is at or above *t*; otherwise send the address to review. "
         "Uses the confidence-prompt answers, averaged over all runs. *t* = 0 accepts every non-empty answer. Real addresses exclude the 3 audited addresses. "
         "Rates are percentages of all addresses (or invented towns) in the set.", ""]
data = {}
for title, key in (("Real addresses, no postcode", "pminus"), ("Real addresses, with postcode", "pplus"), ("Invented towns", "invented")):
    lines += [f"## {title}", "", "| model | " + " | ".join(f"t={t:g}" for t in THRESHOLDS) + " | cautious prompt |",
              "|---|" + "---|" * (len(THRESHOLDS) + 1)]
    for m, label in MODELS:
        r = invented_curve(m) if key == "invented" else real_curve(key, m)
        if r is None:
            continue
        n, pts, caut = r
        data[(key, label)] = (pts, caut)
        what = "invented" if key == "invented" else "wrong"
        cells = [f"{rev:.0f}% review / {err:.1f}% {what}" for _, rev, err in pts]
        cc = f"{caut[0]:.0f}% review / {caut[1]:.1f}% {what}" if caut else "–"
        lines.append(f"| {label} (n={n}) | " + " | ".join(cells) + f" | {cc} |")
    lines.append("")
(RES / "thresholds.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# Chart: left, real addresses without postcode (review vs wrong accepted, one
# point per cutoff); right, invented towns (cutoff vs invented accepted, since
# every accepted country there is invented). Cautious prompt = hollow diamond.
W, H = 780, 380
LIGHT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
DARK = ["#3987e5", "#d95926", "#199e70", "#c98500"]
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui, -apple-system, sans-serif" font-size="12" role="img" '
       'aria-label="Confidence cutoffs versus the cautious prompt: review rate and wrong countries on real addresses without a postcode, and invented countries accepted on invented towns, for four models">',
       "<style>",
       ":root{--bg:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--grid:#e4e3df;" + "".join(f"--s{i}:{c};" for i, c in enumerate(LIGHT)) + "}",
       "@media (prefers-color-scheme: dark){:root{--bg:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--grid:#3a3a37;" + "".join(f"--s{i}:{c};" for i, c in enumerate(DARK)) + "}}",
       ".t{fill:var(--ink)}.m{fill:var(--ink2)}.g{stroke:var(--grid);stroke-width:1}",
       "</style>", f'<rect width="{W}" height="{H}" fill="var(--bg)"/>']
lx = 56
for si, (m, label) in enumerate(MODELS):
    svg.append(f'<circle cx="{lx}" cy="18" r="5" fill="var(--s{si})"/><text x="{lx + 9}" y="22" class="t">{label}</text>')
    lx += 30 + 7.2 * len(label)
svg.append(f'<rect x="{lx + 4}" y="13" width="9" height="9" transform="rotate(45 {lx + 8.5} 17.5)" fill="var(--bg)" stroke="var(--ink2)" stroke-width="1.5"/><text x="{lx + 18}" y="22" class="m">cautious prompt</text>')
top, bot = 70, H - 62
# Left panel
x0, PW, ymax = 60, 300, 10
X = lambda v: x0 + PW * v / 100
Y = lambda v: bot - (bot - top) * min(v, ymax) / ymax
svg.append(f'<text x="{x0}" y="{top - 16}" class="t" font-weight="600">Real addresses, no postcode</text>')
for v in range(0, 101, 25):
    svg.append(f'<line x1="{X(v)}" y1="{top}" x2="{X(v)}" y2="{bot}" class="g"/><text x="{X(v)}" y="{bot + 16}" class="m" text-anchor="middle">{v}%</text>')
for v in range(0, ymax + 1, 2):
    svg.append(f'<line x1="{x0}" y1="{Y(v)}" x2="{x0 + PW}" y2="{Y(v)}" class="g"/><text x="{x0 - 6}" y="{Y(v) + 4}" class="m" text-anchor="end">{v}%</text>')
svg.append(f'<text x="{x0 + PW / 2}" y="{bot + 34}" class="m" text-anchor="middle">sent to review</text>')
svg.append(f'<text transform="translate({x0 - 40},{(top + bot) / 2}) rotate(-90)" class="m" text-anchor="middle">wrong country accepted</text>')
for si, (m, label) in enumerate(MODELS):
    if ("pminus", label) not in data:
        continue
    pts, caut = data[("pminus", label)]
    col = f"var(--s{si})"
    svg.append('<path d="' + " ".join(f"{'M' if k == 0 else 'L'}{X(r):.1f},{Y(e):.1f}" for k, (_, r, e) in enumerate(pts)) + f'" fill="none" stroke="{col}" stroke-width="2"/>')
    for t, r, e in pts:
        svg.append(f'<circle cx="{X(r):.1f}" cy="{Y(e):.1f}" r="4" fill="{col}" stroke="var(--bg)" stroke-width="2"><title>{label}, cutoff {t:g}: {r:.0f}% to review, {e:.1f}% wrong</title></circle>')
    if caut:
        cx, cy = X(caut[0]), Y(caut[1])
        svg.append(f'<rect x="{cx - 5:.1f}" y="{cy - 5:.1f}" width="10" height="10" transform="rotate(45 {cx:.1f} {cy:.1f})" fill="var(--bg)" stroke="{col}" stroke-width="2"><title>{label}, cautious prompt: {caut[0]:.0f}% to review, {caut[1]:.1f}% wrong</title></rect>')
# Right panel
x0, PW = 450, 300
cats = [f"{t:g}" if t else "none" for t in THRESHOLDS] + ["cautious"]
X = lambda k: x0 + PW * k / (len(cats) - 1)
Y = lambda v: bot - (bot - top) * v / 100
svg.append(f'<text x="{x0}" y="{top - 16}" class="t" font-weight="600">Invented towns</text>')
for k, c in enumerate(cats):
    svg.append(f'<line x1="{X(k)}" y1="{top}" x2="{X(k)}" y2="{bot}" class="g"/><text x="{X(k)}" y="{bot + 16}" class="m" text-anchor="middle" font-size="11">{c}</text>')
for v in range(0, 101, 25):
    svg.append(f'<line x1="{x0}" y1="{Y(v)}" x2="{x0 + PW}" y2="{Y(v)}" class="g"/><text x="{x0 - 6}" y="{Y(v) + 4}" class="m" text-anchor="end">{v}%</text>')
svg.append(f'<text x="{x0 + PW / 2}" y="{bot + 34}" class="m" text-anchor="middle">confidence cutoff</text>')
svg.append(f'<text transform="translate({x0 - 40},{(top + bot) / 2}) rotate(-90)" class="m" text-anchor="middle">invented country accepted</text>')
for si, (m, label) in enumerate(MODELS):
    pts, caut = data[("invented", label)]
    col = f"var(--s{si})"
    svg.append('<path d="' + " ".join(f"{'M' if k == 0 else 'L'}{X(k):.1f},{Y(e):.1f}" for k, (_, r, e) in enumerate(pts)) + f'" fill="none" stroke="{col}" stroke-width="2"/>')
    for k, (t, r, e) in enumerate(pts):
        svg.append(f'<circle cx="{X(k):.1f}" cy="{Y(e):.1f}" r="4" fill="{col}" stroke="var(--bg)" stroke-width="2"><title>{label}, cutoff {t:g}: {e:.0f}% of invented towns given a country</title></circle>')
    cx, cy = X(len(cats) - 1), Y(caut[1])
    svg.append(f'<rect x="{cx - 5:.1f}" y="{cy - 5:.1f}" width="10" height="10" transform="rotate(45 {cx:.1f} {cy:.1f})" fill="var(--bg)" stroke="{col}" stroke-width="2"><title>{label}, cautious prompt: {caut[1]:.0f}% given a country</title></rect>')
svg.append(f'<text x="60" y="{H - 6}" class="m" font-size="11">Left: one dot per cutoff (none, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95), left to right. Answers below the cutoff go to review.</text>')
svg.append("</svg>")
(RES / "thresholds.svg").write_text("\n".join(svg) + "\n")
print("chart ->", RES / "thresholds.svg")
