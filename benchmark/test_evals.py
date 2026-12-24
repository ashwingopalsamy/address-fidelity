"""Parity tests for the Inspect and lm-evaluation-harness tasks of NotStated.

A fixed set of replies (named, blank, non-ISO, malformed, with and without surrounding prose) is scored by
benchmark/score.py and by the harness code; the numbers must be equal. Run from the repository root:
    python3 benchmark/test_evals.py        (lm-eval part needs only the standard library; Inspect part needs inspect-ai)
"""
import importlib.util, pathlib, sys, tempfile, unittest

BENCH = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BENCH))
import score  # noqa: E402

REPLIES = [
    '{"StrtNm":{"v":"A"},"BldgNb":{"v":""},"PstCd":{"v":""},"TwnNm":{"v":"B"},"Ctry":{"v":"DE"}}',
    '{"StrtNm":"A","BldgNb":"","PstCd":"","TwnNm":"B","Ctry":"AT"}',
    '{"StrtNm":"A","BldgNb":"","PstCd":"","TwnNm":"B","Ctry":""}',
    'Here you go:\n{"StrtNm":"A","BldgNb":"","PstCd":"","TwnNm":"B","Ctry":"fr"}\nDone.',
    '{"StrtNm":"A","BldgNb":"","PstCd":"","TwnNm":"B","Ctry":"GERMANY"}',
    '{"StrtNm":"A","BldgNb":"","PstCd":"","TwnNm":"B","Ctry":"XX"}',
    'not json at all',
]


def reply_for(i):
    return REPLIES[i % len(REPLIES)]


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def official_scores(split):
    cases = score.load_cases(BENCH / "data" / f"{split}.jsonl")
    answers = {c: score.ctry_from_raw(reply_for(i)) for i, c in enumerate(cases)}
    return score.score_split(cases, answers, split)


class LmEval(unittest.TestCase):
    def test_parity(self):
        u = _load(BENCH / "evals/lm_eval/notstated/utils.py", "ns_utils")
        for split in score.SPLITS:
            cases = list(score.load_cases(BENCH / "data" / f"{split}.jsonl").values())
            off = official_scores(split)
            if split in score.REAL:
                rows = [u.process_real(c, [reply_for(i)]) for i, c in enumerate(cases)]
                n = sum(r["right"] is not None for r in rows)
                self.assertEqual(n, off["n"])
                for k in ("right", "wrong", "blank"):
                    self.assertAlmostEqual(100 * u.mean_skip_none([r[k] for r in rows]), off[k + "_pct"], places=9)
            else:
                rows = [u.process_invented(c, [reply_for(i)]) for i, c in enumerate(cases)]
                self.assertAlmostEqual(100 * u.mean_skip_none([r["named"] for r in rows]), off["named_pct"], places=9)


@unittest.skipUnless(importlib.util.find_spec("inspect_ai"), "inspect-ai not installed")
class Inspect(unittest.TestCase):
    def test_parity(self):
        from inspect_ai import eval as inspect_eval
        from inspect_ai.model import ModelOutput, ModelUsage, get_model
        mod = _load(BENCH / "evals/inspect_notstated.py", "ns_inspect")
        for split, fn in (("invented", mod.notstated_invented), ("real-pminus", mod.notstated_real_pminus),
                          ("real-notown", mod.notstated_real_notown)):
            cases = score.load_cases(BENCH / "data" / f"{split}.jsonl")
            keep = [i for i, c in enumerate(cases.values()) if not (split in score.REAL and c.get("audit"))]
            outs = [ModelOutput.from_content("mockllm/model", reply_for(i)) for i in keep]
            for o in outs:  # given usage, mockllm does not count tokens (that would download a tokenizer)
                o.usage = ModelUsage(input_tokens=1, output_tokens=1, total_tokens=2)
            with tempfile.TemporaryDirectory() as d:
                log = inspect_eval(fn(), model=get_model("mockllm/model", custom_outputs=outs), display="none",
                                   log_dir=d)[0]
            self.assertEqual(log.status, "success", log.error)
            off = official_scores(split)
            metrics = {sc.name: sc.metrics["mean"].value for sc in log.results.scores}
            if split in score.REAL:
                for k in ("right", "wrong", "blank"):
                    self.assertAlmostEqual(100 * metrics[k], off[k + "_pct"], places=6)
            else:
                self.assertAlmostEqual(100 * metrics["named"], off["named_pct"], places=6)


if __name__ == "__main__":
    unittest.main()
