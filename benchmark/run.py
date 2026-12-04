#!/usr/bin/env python3
"""One-command runner for the NotStated benchmark (stdlib only).

python3 benchmark/run.py --provider {openai,anthropic,gemini} --model M [--base-url URL] [--key-env VAR]
                         [--prompts core|all|name,name] [--splits default|all|name,name] [--runs 1]
                         [--workers 8] [--temperature T] [--out benchmark/runs/<model-slug>] [--quick] [--dry-run]

Sends every case of every selected split to the model once per prompt and run, with the prompt text from
data/prompts.json as system prompt and the address lines as user message (the exact text of Go Case.Input()),
then scores the answers with score.py and prints a compact table next to the paper's Claude 5.5 numbers.

Providers
  openai     POST {base}/chat/completions (default base https://api.openai.com/v1), temperature 0 unless --temperature,
             key from --key-env (default OPENAI_API_KEY; none needed for a localhost base URL, e.g. Ollama at
             http://localhost:11434/v1). Only message.content is read.
  anthropic  POST {base}/v1/messages (default https://api.anthropic.com), key ANTHROPIC_API_KEY, max_tokens 16000,
             no temperature unless given (the paper used the provider default).
  gemini     POST {base}/v1beta/models/{model}:generateContent (default https://generativelanguage.googleapis.com),
             key GEMINI_API_KEY in x-goog-api-key, system instruction as prompt, no generationConfig unless
             --temperature is given (as cmd/run/gemini.go).

Output: {out}/{split}-{prompt}-r{run}.jsonl with one line {"id", "raw", "error"?} per case. A rerun skips ids
already answered without error. {out}/scores.json holds the scores of every file. Keys are never logged.
"""
import argparse, json, os, random, re, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score as scorer  # noqa: E402

DEFAULT_SPLITS = ["invented", "invented-foreignstreet", "invented-nostreet", "real-pminus", "real-notown"]
ALL_SPLITS = list(scorer.SPLITS)
QUICK_PROMPTS = ["bare", "objects", "confidence"]
DEFAULT_BASE = {"openai": "https://api.openai.com/v1", "anthropic": "https://api.anthropic.com",
                "gemini": "https://generativelanguage.googleapis.com"}
DEFAULT_KEY_ENV = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY", "gemini": "GEMINI_API_KEY"}
REFERENCE = HERE + "/reference/scores.csv"
RETRY_STATUS = {408, 429, 500, 502, 503, 504, 529}
MAX_ATTEMPTS = 6


def case_input(lines):
    """User message: identical to Go Case.Input() for a case without payment context."""
    return "Address lines:\n" + "".join(f"{i}: {l}\n" for i, l in enumerate(lines, 1))


def is_local(url):
    return (urllib.parse.urlparse(url).hostname or "") in ("localhost", "127.0.0.1", "::1")


def build_request(provider, model, base, key, system, user, temperature):
    """(url, headers, body dict). The key goes only into headers."""
    h = {"Content-Type": "application/json", "User-Agent": "notstated-benchmark/1.0"}
    base = base.rstrip("/")
    if provider == "openai":
        body = {"model": model, "temperature": 0 if temperature is None else temperature, "stream": False,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if key:
            h["Authorization"] = "Bearer " + key
        return base + "/chat/completions", h, body
    if provider == "anthropic":
        body = {"model": model, "max_tokens": 16000, "system": system,
                "messages": [{"role": "user", "content": user}]}
        if temperature is not None:
            body["temperature"] = temperature
        h["anthropic-version"] = "2023-06-01"
        if key:
            h["x-api-key"] = key
        return base + "/v1/messages", h, body
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}]}
    if temperature is not None:
        body["generationConfig"] = {"temperature": temperature}
    if key:
        h["x-goog-api-key"] = key
    return f"{base}/v1beta/models/{urllib.parse.quote(model, safe='.-_')}:generateContent", h, body


def parse_response(provider, d):
    """Reply text from a decoded response, or raise ValueError (not retryable)."""
    if provider == "openai":
        if d.get("error") or not d.get("choices"):
            raise ValueError("openai: " + json.dumps(d)[:300])
        return d["choices"][0].get("message", {}).get("content") or ""
    if provider == "anthropic":
        if d.get("type") == "error" or d.get("error"):
            raise ValueError("anthropic: " + json.dumps(d)[:300])
        if d.get("stop_reason") == "refusal":
            raise ValueError("refusal")
        return "".join(b.get("text", "") for b in d.get("content", []) if b.get("type") == "text")
    if d.get("error"):
        raise ValueError("gemini: " + json.dumps(d)[:300])
    if (d.get("promptFeedback") or {}).get("blockReason"):
        raise ValueError("refusal: " + d["promptFeedback"]["blockReason"])
    if not d.get("candidates"):
        raise ValueError("gemini: no candidates")
    parts = (d["candidates"][0].get("content") or {}).get("parts") or []
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def call(provider, model, base, key, system, user, temperature, backoff=2.0, timeout=180):
    """One request with exponential backoff on 429/5xx/timeouts (at most MAX_ATTEMPTS attempts)."""
    url, headers, body = build_request(provider, model, base, key, system, user, temperature)
    data = json.dumps(body).encode()
    last = None
    for attempt in range(MAX_ATTEMPTS):
        wait = None
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                payload = r.read()
            try:
                return parse_response(provider, json.loads(payload))
            except json.JSONDecodeError:
                raise ValueError(f"{provider}: reply is not JSON: {payload[:200]!r}")
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf-8", "replace")
            last = f"HTTP {e.code}: {msg}"
            if e.code not in RETRY_STATUS:
                raise ValueError(last)
            ra = e.headers.get("Retry-After") if e.headers else None
            if ra and ra.isdigit():
                wait = min(int(ra), 120)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            last = f"{type(e).__name__}: {e}"
        if attempt < MAX_ATTEMPTS - 1:
            time.sleep(wait if wait is not None else min(backoff * 2 ** attempt, 60) * (0.5 + random.random() / 2))
    raise ValueError(f"giving up after {MAX_ATTEMPTS} attempts: {last}")


def select(arg, universe, default, what):
    if arg in (None, "default", "core"):
        return list(default)
    if arg == "all":
        return list(universe)
    names = [x.strip() for x in arg.split(",") if x.strip()]
    bad = [x for x in names if x not in universe]
    if bad:
        raise SystemExit(f"unknown {what}: {', '.join(bad)} (known: {', '.join(universe)})")
    return names


class Writer:
    """Append-only JSONL files, one lock per process, flushed per line."""

    def __init__(self):
        self.lock = threading.Lock()
        self.fh = {}

    def write(self, path, rec):
        with self.lock:
            f = self.fh.get(path)
            if f is None:
                f = self.fh[path] = open(path, "a", encoding="utf-8")
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()

    def close(self):
        for f in self.fh.values():
            f.close()


def done_ids(path):
    ids = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for l in f:
                if l.strip():
                    try:
                        r = json.loads(l)
                    except ValueError:
                        continue
                    if not r.get("error"):
                        ids.add(r["id"])
    return ids


def pct(x):
    return "--" if x is None else f"{x:.1f}"


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


COLS = [("inv", "invented", "named_pct"), ("inv-fs", "invented-foreignstreet", "named_pct"),
        ("inv-ns", "invented-nostreet", "named_pct"), ("pm wrong", "real-pminus", "wrong_pct"),
        ("pm blank", "real-pminus", "blank_pct"), ("notown", "real-notown", "named_pct")]


def table(label_cells, prompts):
    """Format rows: label_cells = {(label, prompt): {(split, field): value}}."""
    head = ["model/prompt"] + [c[0] for c in COLS]
    rows = [head]
    for (label, p), cells in label_cells.items():
        rows.append([f"{label} {p}"] + [pct(cells.get((s, f))) for _, s, f in COLS])
    w = [max(len(r[i]) for r in rows) for i in range(len(head))]
    return "\n".join("  ".join(c.ljust(w[i]) if i == 0 else c.rjust(w[i]) for i, c in enumerate(r)) for r in rows)


def load_reference():
    import csv
    if not os.path.exists(REFERENCE):
        return None
    with open(REFERENCE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


REF_MODELS = [("claude-opus-5-5", "Claude Opus 5.5"), ("claude-sonnet-5-5", "Claude Sonnet 5.5"),
              ("claude-haiku-5-5", "Claude Haiku 5.5")]


def report(out, scores, prompts):
    """scores: list of dicts {split, prompt, run, ...score fields}. Prints the comparison table."""
    cells = {}
    for p in prompts:
        c = {}
        for _, s, f in COLS:
            c[(s, f)] = mean([x.get(f) for x in scores if x["prompt"] == p and x["split"] == s])
        if any(v is not None for v in c.values()):
            cells[("this run", p)] = c
    print(table(cells, prompts))
    inv = {p: cells.get(("this run", p), {}).get(("invented", "named_pct")) for p in ("objects", "confidence")}
    if all(v is not None for v in inv.values()):
        print(f"\nconfidence effect (confidence - objects, invented): {inv['confidence'] - inv['objects']:+.0f} pts")
    ref = load_reference()
    if ref is None:
        print("\n(reference/scores.csv not found: no reference rows)")
        return
    rcells = {}
    for m, label in REF_MODELS:
        for p in prompts:
            c = {}
            for _, s, f in COLS:
                for r in ref:
                    if r["model"] == m and r["prompt"] == p and r["split"] == s and r["run"] == "1" and r.get(f) not in (None, ""):
                        c[(s, f)] = float(r[f])
            if c:
                rcells[(label, p)] = c
    if rcells:
        print("\nreference, run 1 (paper, Anthropic batch API):")
        print(table(rcells, prompts))
        eff = {}
        for m, label in REF_MODELS:
            a = rcells.get((label, "confidence"), {}).get(("invented", "named_pct"))
            b = rcells.get((label, "objects"), {}).get(("invented", "named_pct"))
            if a is not None and b is not None:
                eff[label] = a - b
        if eff:
            print("reference confidence effect (invented): " + ", ".join(f"{k} {v:+.0f}" for k, v in eff.items()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--provider", required=True, choices=["openai", "anthropic", "gemini"])
    ap.add_argument("--model", required=True)
    ap.add_argument("--base-url")
    ap.add_argument("--key-env")
    ap.add_argument("--prompts", default="core", help="core | all | comma-separated names")
    ap.add_argument("--splits", default="default", help="default | all | comma-separated names")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--temperature", type=float)
    ap.add_argument("--out")
    ap.add_argument("--quick", action="store_true", help="invented split, prompts bare/objects/confidence (324 calls)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, help=argparse.SUPPRESS)
    ap.add_argument("--backoff", type=float, default=2.0, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)

    pj = HERE + "/data/prompts.json"
    if not os.path.exists(pj):  # Hugging Face layout: prompts.json at the root
        pj = HERE + "/prompts.json"
    with open(pj, encoding="utf-8") as f:
        prompts_all = json.load(f)
    core = [k for k, v in prompts_all.items() if v.get("core")]
    if a.quick:
        prompts, splits = QUICK_PROMPTS, ["invented"]
    else:
        prompts = select(a.prompts, list(prompts_all), core, "prompt")
        splits = select(a.splits, ALL_SPLITS, DEFAULT_SPLITS, "split")
    out = a.out or os.path.join(HERE, "runs", re.sub(r"[^A-Za-z0-9._-]+", "-", a.model).strip("-"))
    base = a.base_url or DEFAULT_BASE[a.provider]
    key_env = a.key_env or DEFAULT_KEY_ENV[a.provider]
    key = os.environ.get(key_env, "")
    cases = {s: list(scorer.load_cases(f"{HERE}/data/{s}.jsonl").values()) for s in splits}
    if a.limit:
        cases = {s: c[:a.limit] for s, c in cases.items()}

    jobs, total, skipped = [], 0, 0
    for s in splits:
        for p in prompts:
            for r in range(1, a.runs + 1):
                path = os.path.join(out, f"{s}-{p}-r{r}.jsonl")
                have = done_ids(path)
                total += len(cases[s])
                for c in cases[s]:
                    if c["id"] in have:
                        skipped += 1
                    else:
                        jobs.append((path, s, p, c))
    print(f"planned: {total} calls ({len(splits)} splits x {len(prompts)} prompts x {a.runs} runs), "
          f"{skipped} already done, {len(jobs)} to send; out: {out}")

    if a.dry_run:
        if jobs:
            _, s, p, c = jobs[0]
            url, headers, body = build_request(a.provider, a.model, base, "<KEY>" if key else "", prompts_all[p]["text"],
                                               case_input(c["lines"]), a.temperature)
            print(f"first request ({s}, {p}, {c['id']}):\nPOST {url}")
            for k, v in headers.items():
                print(f"{k}: {v}")
            print(json.dumps(body, indent=2, ensure_ascii=False))
        return 0
    if jobs and not key and not is_local(base):
        raise SystemExit(f"{key_env} is not set (it is only optional for a localhost base URL)")

    os.makedirs(out, exist_ok=True)
    w = Writer()

    def work(job):
        path, s, p, c = job
        rec = {"id": c["id"]}
        try:
            rec["raw"] = call(a.provider, a.model, base, key, prompts_all[p]["text"], case_input(c["lines"]),
                              a.temperature, a.backoff)
        except ValueError as e:
            rec["raw"] = ""
            rec["error"] = str(e).replace(key, "<KEY>") if key else str(e)
        w.write(path, rec)
        return "error" in rec

    errors = 0
    if jobs:
        try:
            with ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
                futs = [ex.submit(work, j) for j in jobs]
                for n, fu in enumerate(as_completed(futs), 1):
                    errors += fu.result()
                    if n % 100 == 0 or n == len(futs):
                        print(f"  {n}/{len(futs)} done, {errors} errors", file=sys.stderr)
        except KeyboardInterrupt:
            print("interrupted; rerun the same command to resume", file=sys.stderr)
            return 130
        finally:
            w.close()
    if errors:
        print(f"{errors} calls failed (recorded with an \"error\" field); rerun the same command to retry them")

    scores = []
    for s in splits:
        cs = scorer.load_cases(f"{HERE}/data/{s}.jsonl")
        if a.limit:
            cs = dict(list(cs.items())[:a.limit])
        for p in prompts:
            for r in range(1, a.runs + 1):
                path = os.path.join(out, f"{s}-{p}-r{r}.jsonl")
                if os.path.exists(path):
                    res = scorer.score_split(cs, scorer.load_answers(path, cs), s)
                    res.update(prompt=p, run=r, file=os.path.basename(path))
                    scores.append(res)
    with open(os.path.join(out, "scores.json"), "w", encoding="utf-8") as f:
        json.dump({"provider": a.provider, "model": a.model, "scores": scores}, f, indent=2)
    print()
    report(out, scores, prompts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
