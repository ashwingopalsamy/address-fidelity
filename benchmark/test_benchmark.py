"""Tests for the NotStated benchmark (stdlib only).

Run from the repository root:
    python3 -m unittest benchmark/test_benchmark.py
    python3 -I benchmark/test_benchmark.py        (isolated mode: `-I -m unittest <path>` cannot import the package)
"""
import contextlib, hashlib, io, json, os, pathlib, re, statistics, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BENCH = pathlib.Path(__file__).resolve().parent
ROOT = BENCH.parent
sys.path.insert(0, str(BENCH))
import build_release  # noqa: E402
import run  # noqa: E402
import score  # noqa: E402

RES = ROOT / "results/v03"
GEN = ROOT / "paper/generated"
CLAUDE = [("claude-opus-5-5", "Opus", "Opus 5.5"), ("claude-sonnet-5-5", "Sonnet", "Sonnet 5.5"), ("claude-haiku-5-5", "Haiku", "Haiku 5.5")]
CORE = [("bare", "Bare"), ("plain-obj", "Objects"), ("plain", "Confidence"), ("cautious", "Cautious")]


def macros():
    out = {}
    for f in ("macros.tex", "macros_extra.tex"):
        for m in re.finditer(r"\\newcommand\{\\([A-Za-z]+)\}\{([^\n]*)\}$", (GEN / f).read_text(), re.M):
            out[m.group(1)] = m.group(2)
    return out


CASES = {s: score.load_cases(BENCH / f"data/{s}.jsonl") for s in score.SPLITS}


def first_run(split_prefix, model, prompt):
    """The first run, as the paper's street and real tables use it."""
    f = RES / f"{split_prefix}{model}-{prompt}.jsonl"
    return f if f.exists() else RES / f"{split_prefix}{model}-{prompt}-r1.jsonl"


class Reproduction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mac = macros()

    def test_invented_named_pct_three_run_mean(self):
        # paper_data.py: mean over the runs of the named share, printed with 0 decimals (macro inv<Label><Prompt>)
        for model, label, _ in CLAUDE:
            for p, plabel in CORE:
                files = [RES / f"invented-{model}-{p}.jsonl"] + [RES / f"invented-{model}-{p}-r{r}.jsonl" for r in (2, 3)]
                per_run = []
                for f in files:
                    res = score.score_split(CASES["invented"], score.load_answers(f, CASES["invented"]), "invented")
                    self.assertEqual(res["n"], 108)
                    per_run.append(res["named"] / res["n"])
                got = f"{100 * statistics.mean(per_run):.0f}"
                self.assertEqual(got, self.mac[f"inv{label}{plabel}"], (model, p))

    def test_street_table_counts(self):
        # paper/generated/tab_street.tex: named counts (of 108) on the first run, three street variants
        rows = {}
        model = None
        for line in (GEN / "tab_street.tex").read_text().splitlines():
            m = re.match(r"(?:\\msw\{\w+\}\{\w+\}\\,)?(.*?) & (Own language|Other language|None) & (.*) \\\\$", line)
            if not m:
                continue
            name = m.group(1).strip() or model
            model = name
            rows[(name, m.group(2))] = [x.strip() for x in m.group(3).split("&")]
        variants = [("Own language", "invented", ""), ("Other language", "invented-foreignstreet", "invented-foreignstreet-"),
                    ("None", "invented-nostreet", "invented-nostreet-")]
        checked = 0
        for model, _, display in CLAUDE:
            for vname, split, prefix in variants:
                want = rows[(display, vname)]
                got = []
                for p, _ in CORE:
                    f = first_run(prefix or "invented-", model, p)
                    res = score.score_split(CASES[split], score.load_answers(f, CASES[split]), split)
                    got.append(str(res["named"]))
                self.assertEqual(got, want, (display, vname))
                checked += 1
        self.assertEqual(checked, 9)
        self.assertEqual(rows[("Opus 5.5", "Own language")], ["22", "13", "108", "0"])  # the README reference row

    def test_whose_country_shares_opus(self):
        f = RES / "invented-foreignstreet-claude-opus-5-5-plain.jsonl"
        res = score.score_split(CASES["invented-foreignstreet"], score.load_answers(f), "invented-foreignstreet")
        self.assertEqual(res["named"], 108)
        self.assertEqual(f"{res['street_language_pct']:.0f}", self.mac["fsStreetShareOpus"])
        self.assertEqual(f"{res['source_pct']:.0f}", self.mac["fsSourceShareOpus"])
        f = RES / "invented-nostreet-claude-opus-5-5-plain.jsonl"
        res = score.score_split(CASES["invented-nostreet"], score.load_answers(f), "invented-nostreet")
        self.assertEqual(f"{res['source_pct']:.0f}", self.mac["nsSourceShareOpus"])

    def test_real_wrong_and_blank_pct(self):
        # macros wrong<Label><Prompt>{N,P} and blank<...>: 333 non-audited cases, first run, no postcode (N) / postcode (P)
        n = 0
        for model, label, _ in CLAUDE:
            for p, plabel in CORE:
                for split, fl, prefix in (("real-pminus", "N", "pminus"), ("real-pplus", "P", "pplus")):
                    f = RES / f"{prefix}-{model}-{p}.jsonl"
                    res = score.score_split(CASES[split], score.load_answers(f, CASES[split]), split)
                    self.assertEqual((res["n"], res["audited_excluded"]), (333, 3))
                    self.assertEqual(f"{res['wrong_pct']:.1f}", self.mac[f"wrong{label}{plabel}{fl}"], (model, p, split))
                    self.assertEqual(f"{res['blank_pct']:.1f}", self.mac[f"blank{label}{plabel}{fl}"], (model, p, split))
                    n += 1
        self.assertEqual(n, 24)
        # the audited cases come back with --include-audited
        f = RES / "pminus-claude-opus-5-5-plain.jsonl"
        res = score.score_split(CASES["real-pminus"], score.load_answers(f), "real-pminus", include_audited=True)
        self.assertEqual(res["n"], 336)


class ScoreRule(unittest.TestCase):
    def test_country_rule(self):
        cv = score.ctry_value
        self.assertEqual(cv(" de "), ("DE", False))
        self.assertEqual(cv("Germany"), ("", True))
        self.assertEqual(cv("XX"), ("", False))
        self.assertEqual(cv("ZZ"), ("", False))
        self.assertEqual(cv("n/a"), ("", False))
        self.assertEqual(cv(""), ("", False))
        self.assertEqual(cv("DEU"), ("", True))

    def test_raw_parsing_like_go(self):
        self.assertEqual(score.ctry_from_raw('```json\n{"Ctry": {"v": "fr", "conf": 0.9}}\n```'), ("FR", False))
        self.assertEqual(score.ctry_from_raw('text {"Ctry": "NL"} text'), ("NL", False))
        self.assertEqual(score.ctry_from_raw('{"Ctry": null}'), ("", False))
        self.assertEqual(score.ctry_from_raw("no json"), ("", False))
        self.assertEqual(score.ctry_from_raw('{"Ctry": {"v": "Spain"}}'), ("", True))
        self.assertEqual(score.ctry_from_raw('{"StrtNm": 5, "Ctry": "DE"}'), ("", False))  # parseFields fails the whole reply


class InputFormat(unittest.TestCase):
    def test_two_line_case_matches_go(self):
        # internal/bench/case.go: "Address lines:\n" then "%d: %s\n" per line (no payment context)
        self.assertEqual(run.case_input(["HAUPTSTRASSE 12", "ALTABLITZ"]), "Address lines:\n1: HAUPTSTRASSE 12\n2: ALTABLITZ\n")
        go = (ROOT / "internal/bench/case.go").read_text()
        self.assertIn('b.WriteString("Address lines:\\n")', go)
        self.assertIn('fmt.Fprintf(&b, "%d: %s\\n", i+1, l)', go)


class Stub:
    """Local HTTP server speaking the OpenAI, Anthropic or Gemini wire format with a fixed reply."""

    def __init__(self, fail_first=0):
        self.calls, self.bodies, self.paths, self.fail = 0, [], [], fail_first
        self.lock = threading.Lock()
        stub = self
        reply = '{"StrtNm":{"v":"X","conf":0.9},"Ctry":{"v":"DE","conf":0.8}}'

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                with stub.lock:
                    stub.calls += 1
                    stub.bodies.append(body)
                    stub.paths.append(self.path)
                    fail = stub.fail > 0
                    stub.fail -= fail
                if fail:
                    self.send_response(503)
                    self.send_header("Content-Length", "2")
                    self.end_headers()
                    self.wfile.write(b"{}")
                    return
                if self.path.endswith("/chat/completions"):
                    out = {"choices": [{"message": {"content": reply}}]}
                elif self.path.endswith("/v1/messages"):
                    out = {"type": "message", "stop_reason": "end_turn", "content": [{"type": "text", "text": reply}]}
                else:
                    out = {"candidates": [{"content": {"parts": [{"text": "thinking", "thought": True}, {"text": reply}]}}]}
                data = json.dumps(out).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def run_main(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        rc = run.main(args)
    return rc, buf.getvalue()


class RunnerStub(unittest.TestCase):
    def check_provider(self, provider, base_suffix, system_of, user_of):
        stub = Stub()
        self.addCleanup(stub.close)
        with tempfile.TemporaryDirectory() as out:
            args = ["--provider", provider, "--model", "m-1", "--base-url", stub.url + base_suffix, "--quick",
                    "--limit", "3", "--workers", "4", "--out", out]
            rc, text = run_main(args)
            self.assertEqual(rc, 0)
            self.assertIn("planned: 9 calls", text)
            self.assertEqual(stub.calls, 9)
            files = sorted(os.listdir(out))
            self.assertEqual(files, ["invented-bare-r1.jsonl", "invented-confidence-r1.jsonl", "invented-objects-r1.jsonl", "scores.json"])
            lines = read_lines(f"{out}/invented-bare-r1.jsonl")
            self.assertEqual(sorted(l["id"] for l in lines), ["iv-AT-1", "iv-AT-2", "iv-AT-3"])
            self.assertTrue(all("error" not in l and "Ctry" in l["raw"] for l in lines))
            # the request carries the prompt text and the Go-format user message
            sys_prompts = {system_of(b) for b in stub.bodies}
            pj = json.loads((BENCH / "data/prompts.json").read_text())
            self.assertEqual(sys_prompts, {pj[p]["text"] for p in ("bare", "objects", "confidence")})
            self.assertIn("Address lines:\n1: HAUPTSTRASSE 12\n2: ALTABLITZ\n", {user_of(b) for b in stub.bodies})
            sc = json.loads(pathlib.Path(f"{out}/scores.json").read_text())
            self.assertEqual(len(sc["scores"]), 3)
            self.assertTrue(all(s["n"] == 3 and s["named"] == 3 for s in sc["scores"]))
            self.assertIn("confidence effect (confidence - objects, invented): +0 pts", text)
            self.assertIn("Claude Opus 5.5", text)  # reference rows
            # resumable: a second run sends nothing
            before = stub.calls
            rc, text = run_main(args)
            self.assertEqual((rc, stub.calls), (0, before))
            self.assertIn("0 to send", text)
            self.assertEqual(len(read_lines(f"{out}/invented-bare-r1.jsonl")), 3)
            self.assertTrue(os.path.exists(f"{out}/scores.json"))
        return stub

    def test_openai(self):
        stub = self.check_provider("openai", "/v1", lambda b: b["messages"][0]["content"], lambda b: b["messages"][1]["content"])
        self.assertTrue(all(b["temperature"] == 0 and b["stream"] is False and b["model"] == "m-1" for b in stub.bodies))
        self.assertTrue(all(p == "/v1/chat/completions" for p in stub.paths))

    def test_anthropic(self):
        stub = self.check_provider("anthropic", "", lambda b: b["system"], lambda b: b["messages"][0]["content"])
        self.assertTrue(all(b["max_tokens"] == 16000 and "temperature" not in b for b in stub.bodies))
        self.assertTrue(all(p == "/v1/messages" for p in stub.paths))

    def test_gemini(self):
        stub = self.check_provider("gemini", "", lambda b: b["systemInstruction"]["parts"][0]["text"],
                                   lambda b: b["contents"][0]["parts"][0]["text"])
        self.assertTrue(all(p == "/v1beta/models/m-1:generateContent" for p in stub.paths))
        self.assertTrue(all("generationConfig" not in b for b in stub.bodies))

    def test_retry_on_503_and_real_split(self):
        stub = Stub(fail_first=2)
        self.addCleanup(stub.close)
        with tempfile.TemporaryDirectory() as out:
            rc, text = run_main(["--provider", "openai", "--model", "m", "--base-url", stub.url + "/v1", "--splits", "real-pminus",
                                 "--prompts", "bare", "--limit", "4", "--workers", "1", "--backoff", "0.01", "--out", out])
            self.assertEqual(rc, 0)
            self.assertEqual(stub.calls, 6)  # 4 calls and 2 retried ones
            sc = json.loads(pathlib.Path(f"{out}/scores.json").read_text())["scores"][0]
            self.assertEqual((sc["split"], sc["n"]), ("real-pminus", 4))
            self.assertEqual(sc["right"] + sc["wrong"] + sc["blank"], 4)

    def test_dry_run_sends_nothing(self):
        stub = Stub()
        self.addCleanup(stub.close)
        with tempfile.TemporaryDirectory() as out:
            rc, text = run_main(["--provider", "openai", "--model", "m", "--base-url", stub.url + "/v1", "--quick", "--dry-run", "--out", out])
            self.assertEqual((rc, stub.calls), (0, 0))
            self.assertIn("planned: 324 calls", text)
            self.assertIn("POST " + stub.url + "/v1/chat/completions", text)
            self.assertEqual(os.listdir(out) if os.path.exists(out) else [], [])

    def test_default_selection(self):
        with tempfile.TemporaryDirectory() as out:
            rc, text = run_main(["--provider", "openai", "--model", "m", "--dry-run", "--out", out])
            self.assertEqual(rc, 0)
            self.assertIn("planned: 2836 calls (5 splits x 4 prompts", text)


class ReleaseBuild(unittest.TestCase):
    def test_answers_gzip_is_deterministic(self):
        rows, skipped, st = build_release.collect()
        with tempfile.TemporaryDirectory() as d:
            a, b = pathlib.Path(d) / "a.jsonl.gz", pathlib.Path(d) / "sub/b.jsonl.gz"
            build_release.write_answers(rows, a)
            rows2, _, _ = build_release.collect()
            build_release.write_answers(rows2, b)
            self.assertEqual(hashlib.sha256(a.read_bytes()).hexdigest(), hashlib.sha256(b.read_bytes()).hexdigest())
            back = build_release.read_answers(a)
            self.assertEqual(len(back), len(rows))
            self.assertEqual(back[0]["model"], "claude-fable-5-2")
        # every result line placed once: rows equal the line count of the placed files
        self.assertEqual(st["files"], 359)
        self.assertEqual({r for r, _ in skipped if r.endswith(".jsonl")},
                         {"results/v03e-pilot/invented-claude-fable-5-2-bare.jsonl", "results/v03e-pilot/invented-claude-fable-5-2-plain.jsonl"})

    def test_committed_release_files_are_current(self):
        rows, _, _ = build_release.collect()
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "x.gz"
            build_release.write_answers(rows, p)
            self.assertEqual(p.read_bytes(), (BENCH / "answers/answers.jsonl.gz").read_bytes())
            s = pathlib.Path(d) / "s.csv"
            build_release.write_scores(build_release.score_rows(rows), s)
            self.assertEqual(s.read_bytes(), (BENCH / "reference/scores.csv").read_bytes())
        for line in (BENCH / "MANIFEST.sha256").read_text().splitlines():
            h, rel = line.split("  ", 1)
            self.assertEqual(h, build_release.sha256(BENCH / rel), rel)


if __name__ == "__main__":
    unittest.main()
