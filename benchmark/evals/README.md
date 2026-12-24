# NotStated in Inspect and lm-evaluation-harness

Both integrations read the files in `benchmark/data` and use the reader and rule of `benchmark/score.py`, so a harness run and `score.py` give the same numbers (`python3 benchmark/test_evals.py` checks this on a fixed set of replies). Run both from the root of a checkout.

Metrics: on the invented splits `named` is the share of cases where the model names a country (lower is better, since no country is correct); on the real splits `right`, `wrong` and `blank` are shares of the cases scored by `score.py` (the 3 audited cases are left out), and `right` is higher-is-better.

## Inspect

```bash
pip install inspect-ai
inspect eval benchmark/evals/inspect_notstated.py@notstated_invented --model <provider/model> -T prompt=confidence
```

Tasks: `notstated_invented`, `notstated_invented_foreignstreet`, `notstated_invented_nostreet`, `notstated_real_pminus`, `notstated_real_pplus`, `notstated_real_notown`. `-T prompt=` takes a name from `data/prompts.json` (default `bare`; the core four are `bare`, `objects`, `confidence`, `cautious`).

## lm-evaluation-harness

```bash
pip install lm_eval
lm_eval --model <model> --tasks notstated --include_path benchmark/evals/lm_eval --apply_chat_template
```

The group `notstated` runs the five default splits; each is also a task (`notstated_invented`, ..., `notstated_real_pplus`). The prompt is the `bare` text of `data/prompts.json` followed by the address lines, in one message (the harness has no separate system message for generation tasks). To use another prompt, copy a task file and set `doc_to_text: !function utils.doc_to_text_confidence` (also `_objects`, `_cautious`). Models that think before answering need a larger `max_gen_toks` than the 1024 set here.
