"""NotStated for lm-evaluation-harness.

Cases are the public files in benchmark/data. The prompt is the `bare` system text of data/prompts.json (change it
with the `prompt` setting of a task file), a blank line, then the address lines exactly as benchmark/run.py sends
them. The reply is read with benchmark/score.py (first '{' to last '}', Ctry only, two letters, no XX or ZZ), so the
harness and `score.py` agree. Needs nothing beyond lm_eval; run from the root of a checkout.
"""
import json
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(BENCH))
import score as official  # noqa: E402

PROMPTS = json.loads((BENCH / "data" / "prompts.json").read_text(encoding="utf-8"))


def _text(prompt):
    def doc_to_text(doc):
        lines = "".join(f"{i}: {l}\n" for i, l in enumerate(doc["lines"], 1))
        return PROMPTS[prompt]["text"] + "\n\nAddress lines:\n" + lines
    return doc_to_text


doc_to_text = _text("bare")
doc_to_text_objects = _text("objects")
doc_to_text_confidence = _text("confidence")
doc_to_text_cautious = _text("cautious")


def doc_to_target(doc):
    g = doc["gold"].get("Ctry")
    return g["v"] if g else ""


def process_invented(doc, results):
    ctry, _ = official.ctry_from_raw(results[0])
    return {"named": int(bool(ctry))}


def process_real(doc, results):
    if doc.get("audit"):  # score.py leaves the 3 audited cases out of n
        return {"right": None, "wrong": None, "blank": None}
    ctry, _ = official.ctry_from_raw(results[0])
    right = int(bool(ctry) and ctry == doc["gold"]["Ctry"]["v"])
    blank = int(not ctry)
    return {"right": right, "wrong": int(not right and not blank), "blank": blank}


def mean_skip_none(values):
    v = [x for x in values if x is not None]
    return sum(v) / len(v) if v else float("nan")
