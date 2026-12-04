#!/usr/bin/env python3
"""Build the NotStated v1.0.0 release artefacts from results/v03 (stdlib only, deterministic).

python3 -I benchmark/build_release.py [--no-dist]

Writes
  benchmark/answers/answers.jsonl.gz   one row per (model, prompt, split, run, id), country rule of the paper applied
  benchmark/reference/scores.csv       one row per (model, route, prompt, split, run)
  benchmark/MANIFEST.sha256            sha256 of every file in data/, answers/ and reference/
  dist/notstated-v1.0.0.zip            Zenodo bundle (benchmark/ without runs/ and caches, plus LICENSE files)
  dist/hf/                             Hugging Face Datasets staging folder
and prints a table of the result files that were not placed, with the reason.
Rebuilding gives byte-identical files (gzip and zip timestamps are fixed).
"""
import argparse, csv, gzip, hashlib, io, json, os, pathlib, re, shutil, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
sys.path.insert(0, str(BENCH))
import score as scorer  # noqa: E402

RESULT_DIRS = [ROOT / "results/v03", ROOT / "results/v03e-pilot"]
# longest prefix first
PREFIXES = [("invented-foreignstreet-", "invented-foreignstreet"), ("invented-nostreet-", "invented-nostreet"),
            ("invented-", "invented"), ("pminus-", "real-pminus"), ("pplus-", "real-pplus"), ("notown-", "real-notown")]
ROUTES = {"claude": "anthropic-batch", "openai": "opencode-go", "ollama": "ollama", "gemini": "gemini", "gazetteer": "baseline"}
VERSION = "notstated-v1.0.0"


def prompt_map():
    """cmd_run name (and the prompts.json key itself) -> prompts.json key."""
    with open(BENCH / "data/prompts.json", encoding="utf-8") as f:
        pj = json.load(f)
    m = {v["cmd_run_name"]: k for k, v in pj.items()}
    m.update({k: k for k in pj})
    return pj, m


def parse_name(name, cmd2key):
    """File name -> (split, model, prompt, run, kind) or (None, reason)."""
    if not name.endswith(".jsonl"):
        return None, "not a result file (not .jsonl)"
    stem = name[:-6]
    for pre, split in PREFIXES:
        if stem.startswith(pre):
            rest = stem[len(pre):]
            break
    else:
        return None, "unrecognised split prefix"
    run = 1
    m = re.search(r"-r(\d+)$", rest)
    if m:
        run, rest = int(m.group(1)), rest[:m.start()]
    marker = ""
    if split == "invented" and rest.startswith("schema-"):  # structured-output (-schema) runs
        marker, rest = "+schema", rest[len("schema-"):]
    if rest.startswith("gazetteer-"):
        return (split, rest, "baseline", run, "baseline"), None
    for cmd in sorted(cmd2key, key=len, reverse=True):
        if rest.endswith("-" + cmd):
            return (split, rest[:-len(cmd) - 1], cmd2key[cmd] + marker, run, "llm"), None
    return None, "no known prompt name at the end of the file name"


def paper_ctry(rec):
    """Country exactly as ctry() in scripts/paper_data.py: (value or "", raw v, conf)."""
    f = (rec.get("fields") or {}).get("Ctry") or {}
    raw_v = f.get("v") or ""
    v = raw_v.strip().upper()
    if v in ("XX", "ZZ") or not re.fullmatch(r"[A-Z]{2}", v):
        v = ""
    return v, raw_v, f.get("conf")


def collect():
    """Walk the result directories. Returns (rows, skipped[(path, reason)], stats)."""
    pj, cmd2key = prompt_map()
    rows, skipped, seen, files = {}, [], {}, 0
    for d in RESULT_DIRS:
        for p in sorted(d.iterdir()):
            rel = str(p.relative_to(ROOT))
            if p.is_dir():
                skipped.append((rel, "directory (pilot runs, not part of the release)"))
                continue
            parsed, why = parse_name(p.name, cmd2key)
            if parsed is None:
                skipped.append((rel, why))
                continue
            split, model, prompt, run, kind = parsed
            key = (model, prompt, split, run)
            if d.name == "v03e-pilot":
                skipped.append((rel, "pilot run: same (model, prompt, split, run) as a results/v03 file with different replies"
                                if key in seen else "pilot run"))
                continue
            if key in seen:
                skipped.append((rel, f"duplicate of {seen[key]} (same model, prompt, split, run)"))
                continue
            seen[key] = rel
            recs = []
            for l in p.read_text(encoding="utf-8").splitlines():
                if l.strip():
                    recs.append(json.loads(l))
            if not recs:
                skipped.append((rel, "empty file"))
                continue
            sysf = recs[0].get("system", "")
            route = ROUTES.get(re.split(r"[:/]", sysf)[0])
            if route is None:
                skipped.append((rel, f"unknown route in system field {sysf!r}"))
                continue
            if (kind == "baseline") != (route == "baseline"):
                skipped.append((rel, f"kind/route mismatch (system {sysf!r})"))
                continue
            files += 1
            for r in recs:
                v, raw_v, conf = paper_ctry(r)
                row = {"model": model, "kind": kind, "route": route, "prompt": prompt, "split": split, "run": run,
                       "id": r["id"], "ctry": v, "ctry_raw": raw_v, "ctry_conf": conf}
                if "raw" in r:
                    row["raw"] = r["raw"]
                rows[(model, prompt, split, run, r["id"])] = row  # a later line for an id overrides
    out = [rows[k] for k in sorted(rows)]
    unknown = sorted({r["prompt"].split("+")[0] for r in out if r["kind"] == "llm"} - set(pj))
    assert not unknown, f"prompt keys missing from prompts.json: {unknown}"
    return out, skipped, {"files": files}


def write_answers(rows, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as g:
        for r in rows:
            g.write((json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))
    path.write_bytes(buf.getvalue())


def read_answers(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


CSV_COLS = ["kind", "model", "route", "prompt", "split", "run", "n", "named", "named_pct", "wilson_lo", "wilson_hi",
            "non_iso", "right", "wrong", "blank", "right_pct", "wrong_pct", "blank_pct", "street_language_pct", "source_pct"]


def score_rows(rows):
    """One score dict per (model, route, prompt, split, run), sorted."""
    cases = {s: scorer.load_cases(BENCH / f"data/{s}.jsonl") for s in scorer.SPLITS}
    groups = {}
    for r in rows:
        groups.setdefault((r["model"], r["route"], r["prompt"], r["split"], r["run"], r["kind"]), []).append(r)
    out = []
    for (model, route, prompt, split, run, kind) in sorted(groups):
        ans = {r["id"]: (r["ctry"], bool(r["ctry_raw"].strip()) and not r["ctry"]) for r in groups[(model, route, prompt, split, run, kind)]}
        s = scorer.score_split(cases[split], ans, split)
        s.update(kind=kind, model=model, route=route, prompt=prompt, run=run,
                 wilson_lo=s["wilson95_pct"][0], wilson_hi=s["wilson95_pct"][1])
        out.append(s)
    return out


def write_scores(scores, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(CSV_COLS)
        for s in scores:
            w.writerow([("" if s.get(c) is None else (f"{s[c]:.4f}" if isinstance(s[c], float) else s[c])) for c in CSV_COLS])


def sha256(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def write_manifest(path=BENCH / "MANIFEST.sha256"):
    files = sorted(p for sub in ("data", "answers", "reference") for p in (BENCH / sub).rglob("*") if p.is_file())
    pathlib.Path(path).write_text("".join(f"{sha256(p)}  {p.relative_to(BENCH).as_posix()}\n" for p in files), encoding="utf-8")
    return len(files)


def bundle_files():
    """(archive path, source path) for the Zenodo zip: benchmark/ without runs/ and caches, plus LICENSE files."""
    out = []
    for p in sorted(BENCH.rglob("*")):
        rel = p.relative_to(BENCH)
        if not p.is_file() or rel.parts[0] == "runs" or "__pycache__" in rel.parts or p.suffix == ".pyc" or p.name == ".DS_Store":
            continue
        out.append((f"{VERSION}/benchmark/{rel.as_posix()}", p))
    for p in sorted(ROOT.glob("LICENSE*")) + [ROOT / "CITATION.cff"]:
        if p.is_file():
            out.append((f"{VERSION}/{p.name}", p))
    return out


def write_zip(path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for arc, src in bundle_files():
            zi = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type, zi.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(zi, src.read_bytes())


def write_hf(d):
    d = pathlib.Path(d)
    if d.exists():
        shutil.rmtree(d)
    (d / "data").mkdir(parents=True)
    notes = []
    card = BENCH / "DATASET_CARD.md"
    if card.exists():
        shutil.copy2(card, d / "README.md")
    else:
        notes.append("benchmark/DATASET_CARD.md not found: dist/hf/README.md not written")
    for s in scorer.SPLITS:
        shutil.copy2(BENCH / f"data/{s}.jsonl", d / "data" / f"{s}.jsonl")
    shutil.copy2(BENCH / "data/prompts.json", d / "prompts.json")
    (d / "answers").mkdir()
    shutil.copy2(BENCH / "answers/answers.jsonl.gz", d / "answers/answers.jsonl.gz")
    (d / "reference").mkdir()
    shutil.copy2(BENCH / "reference/scores.csv", d / "reference/scores.csv")
    shutil.copy2(BENCH / "score.py", d / "score.py")
    shutil.copy2(BENCH / "run.py", d / "run.py")
    shutil.copy2(BENCH / "LICENSE-DATA.md", d / "LICENSE-DATA.md")
    shutil.copy2(ROOT / "LICENSE", d / "LICENSE-CODE")
    shutil.copy2(ROOT / "CITATION.cff", d / "CITATION.cff")
    return notes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-dist", action="store_true", help="skip dist/ (zip and Hugging Face folder)")
    a = ap.parse_args(argv)
    rows, skipped, st = collect()
    write_answers(rows, BENCH / "answers/answers.jsonl.gz")
    scores = score_rows(rows)
    write_scores(scores, BENCH / "reference/scores.csv")
    n = write_manifest()
    models = sorted({r["model"] for r in rows})
    print(f"files placed: {st['files']}; answer rows: {len(rows)}; models: {len(models)} "
          f"({sum(1 for m in models if m.startswith('gazetteer-'))} baselines); score rows: {len(scores)}; manifest entries: {n}")
    print(f"skipped: {len(skipped)}")
    for rel, why in skipped:
        print(f"  {rel}: {why}")
    if not a.no_dist:
        notes = write_hf(ROOT / "dist/hf")
        write_manifest()  # unchanged by dist, kept in step
        write_zip(ROOT / f"dist/{VERSION}.zip")
        for note in notes:
            print("note:", note)
        print(f"dist/{VERSION}.zip sha256 {sha256(ROOT / f'dist/{VERSION}.zip')[:16]}...; dist/hf written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
