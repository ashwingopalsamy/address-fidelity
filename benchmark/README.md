# NotStated v1.0.0

Benchmark for unsupported country inference in ISO 20022 address structuring, released with the paper in `paper/`. Invented towns (no country is correct) and real GLEIF addresses (country known), with the country removed from every input; a model should name the right country for real addresses and none for invented towns. The full dataset card, with splits, fields, scoring rule, reference results, construction, limits and licences, is [DATASET_CARD.md](DATASET_CARD.md); it is also the Hugging Face README.

## Evaluate a model

```bash
OPENAI_API_KEY=... python3 benchmark/run.py --provider openai --model <model> [--base-url https://.../v1]
python3 benchmark/run.py --provider openai --base-url http://localhost:11434/v1 --model qwen3:14b   # Ollama
ANTHROPIC_API_KEY=... python3 benchmark/run.py --provider anthropic --model <model>
GEMINI_API_KEY=...    python3 benchmark/run.py --provider gemini --model <model>
```

2,836 calls by default (4 core prompts × 5 splits), `--quick` for 324, `--dry-run` to see the plan. Prints your scores next to Claude 5.5's. Score answers made elsewhere with `python3 benchmark/score.py --cases benchmark/data/<split>.jsonl --answers <file>.jsonl`.

## Files

| Path | What |
|---|---|
| `data/` | 6 case files (`invented`, `invented-foreignstreet`, `invented-nostreet`, `real-pminus`, `real-pplus`, `real-notown`) and `prompts.json` |
| `answers/answers.jsonl.gz` | All 59,394 answers of the study, one row per answer |
| `reference/scores.csv` | `score.py` on every (model, prompt, split, run) |
| `evals/` | Inspect tasks and lm-evaluation-harness tasks that use `score.py` ([evals/README.md](evals/README.md)); `test_evals.py` checks they agree with it |
| `run.py`, `score.py` | One-command evaluation and the scorer (Python 3 standard library only) |
| `build_release.py` | Rebuilds `answers/`, `reference/`, `MANIFEST.sha256` from `results/v03/`, and the upload bundles in `dist/` |
| `test_benchmark.py` | Checks that `score.py` reproduces the paper's numbers, the runner against stub servers, and byte-identical rebuilds |
| `RELEASE.md` | How to publish to Zenodo and Hugging Face |

```bash
python3 -I benchmark/test_benchmark.py      # 15 tests
python3 -I benchmark/build_release.py       # dist/notstated-v1.0.0.zip and dist/hf/
```

Licence: data CC BY 4.0 (GLEIF CC0, GeoNames CC BY 4.0 derived; see the card), code MIT.
