# Contributing

## Submit a result for a model

1. Run the benchmark on your model. It takes one command and needs only Python 3:
   ```bash
   OPENAI_API_KEY=... python3 benchmark/run.py --provider openai --model <model> [--base-url https://.../v1]
   ```
   Providers are `openai` (any compatible endpoint, including Ollama), `anthropic` and `gemini`. `--quick` runs 324 calls instead of 2,836. See [benchmark/README.md](benchmark/README.md).
2. Open a [results report](https://github.com/ashwingopalsamy/address-fidelity/issues/new?template=results.yml) with the model, its version, the settings, the score output and a link to your answers file.

Answers made elsewhere can be scored with `python3 benchmark/score.py --cases benchmark/data/<split>.jsonl --answers <file>.jsonl`.

## Report a bug or a wrong case

Use the [bug report](https://github.com/ashwingopalsamy/address-fidelity/issues/new?template=bug_report.yml) form for a scorer, runner or case that behaves wrongly. For a case, give its id and the split it is in.

## Run the checks

```bash
python3 -I benchmark/test_benchmark.py     # 15 tests: scorer reproduces the paper's numbers, runner, byte-identical rebuild
go vet ./...
```

When a script changes a committed file, commit the regenerated file with the change that caused it. Every number in the paper comes from `scripts/paper_data.py` over the committed answers; do not edit generated files by hand.

## Pull requests

Keep a pull request to one change. Use [Conventional Commits](https://www.conventionalcommits.org) for titles, such as `fix(score): ...` or `docs: ...`. By contributing, you agree that your contribution is licensed as the part you change: MIT for code, CC BY 4.0 for data and the paper.
