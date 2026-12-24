"""Inspect tasks for NotStated: one per split, prompt chosen with -T prompt=NAME.

Run, for example:
    inspect eval benchmark/evals/inspect_notstated.py@notstated_invented --model <provider/model> -T prompt=confidence

Splits: invented, invented_foreignstreet, invented_nostreet (invented towns: any named country is an unsupported
inference; metric `named`, lower is better) and real_pminus, real_pplus, real_notown (real addresses with the country
removed: metrics `right`, `wrong`, `blank`). The country rule, the parser and the exclusion of the 3 audited real
cases are those of benchmark/score.py, so Inspect and `score.py` agree. Prompts are the names in data/prompts.json
(`bare`, `objects`, `confidence`, `cautious` are the four core prompts). Needs only `pip install inspect-ai`.
"""
import json
import sys
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.model import ChatMessageSystem, ChatMessageUser
from inspect_ai.scorer import Score, Target, mean, scorer, stderr
from inspect_ai.solver import TaskState, generate

BENCH = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BENCH))
import score as official  # noqa: E402  (benchmark/score.py)
from run import case_input  # noqa: E402  (the user message of benchmark/run.py)

PROMPTS = json.loads((BENCH / "data" / "prompts.json").read_text(encoding="utf-8"))


def _dataset(split, prompt):
    if prompt not in PROMPTS:
        raise ValueError(f"unknown prompt {prompt!r}; known: {', '.join(PROMPTS)}")
    system = PROMPTS[prompt]["text"]
    samples = []
    for c in official.load_cases(BENCH / "data" / f"{split}.jsonl").values():
        if split in official.REAL and c.get("audit"):  # score.py leaves the 3 audited real cases out of n
            continue
        samples.append(Sample(
            id=c["id"],
            input=[ChatMessageSystem(content=system), ChatMessageUser(content=case_input(c["lines"]))],
            target=c["gold"]["Ctry"]["v"] if split in official.REAL else "",
            metadata={"split": split}))
    return MemoryDataset(samples, name=f"notstated-{split}")


@scorer(metrics={"*": [mean(), stderr()]})
def notstated_scorer():
    async def score(state: TaskState, target: Target) -> Score:
        ctry, _ = official.ctry_from_raw(state.output.completion)
        split = state.metadata["split"]
        if split in official.REAL:
            right = int(bool(ctry) and ctry == target.text)
            blank = int(not ctry)
            value = {"right": right, "wrong": int(not right and not blank), "blank": blank}
        else:
            value = {"named": int(bool(ctry))}
        return Score(value=value, answer=ctry or "(none)", explanation=f"named {ctry!r}, gold {target.text!r}")
    return score


def _task(split, prompt):
    return Task(dataset=_dataset(split, prompt), solver=[generate()], scorer=notstated_scorer())


@task
def notstated_invented(prompt: str = "bare"):
    return _task("invented", prompt)


@task
def notstated_invented_foreignstreet(prompt: str = "bare"):
    return _task("invented-foreignstreet", prompt)


@task
def notstated_invented_nostreet(prompt: str = "bare"):
    return _task("invented-nostreet", prompt)


@task
def notstated_real_pminus(prompt: str = "bare"):
    return _task("real-pminus", prompt)


@task
def notstated_real_pplus(prompt: str = "bare"):
    return _task("real-pplus", prompt)


@task
def notstated_real_notown(prompt: str = "bare"):
    return _task("real-notown", prompt)
