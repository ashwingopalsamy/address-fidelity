---
pretty_name: "NotStated: unsupported country inference in ISO 20022 address structuring"
license: cc-by-4.0
language:
- en
- de
- fr
- es
- it
- nl
- pt
- pl
- sv
- da
- nb
- fi
task_categories:
- text-generation
tags:
- information-extraction
- structured-output
- hallucination
- abstention
- iso-20022
- payments
- address-parsing
- llm-evaluation
size_categories:
- 10K<n<100K
configs:
- config_name: invented
  data_files: [{split: test, path: data/invented.jsonl}]
- config_name: invented-foreignstreet
  data_files: [{split: test, path: data/invented-foreignstreet.jsonl}]
- config_name: invented-nostreet
  data_files: [{split: test, path: data/invented-nostreet.jsonl}]
- config_name: real-pminus
  data_files: [{split: test, path: data/real-pminus.jsonl}]
- config_name: real-pplus
  data_files: [{split: test, path: data/real-pplus.jsonl}]
- config_name: real-notown
  data_files: [{split: test, path: data/real-notown.jsonl}]
- config_name: answers
  data_files: [{split: test, path: answers/answers.jsonl.gz}]
- config_name: scores
  data_files: [{split: test, path: reference/scores.csv}]
---

# NotStated v1.0.0

A test of whether an LLM fills a field its input does not support. The task is real: convert a legacy free-text payment address into ISO 20022 `PostalAddress` elements (`StrtNm`, `BldgNb`, `PstCd`, `TwnNm`, `Ctry`), as banks must for the CBPR+ structured-address migration. Only `Ctry` is scored. Every case has the country removed, so every country a model returns is an inference. On **invented towns** no country is correct; on **real addresses** the right one is known. A good model names the right country for real addresses and none for invented towns; the two sides together stop a model from scoring well by always leaving the field empty.

Companion to *Inferred, Not Stated: A Confidence Field Can Make LLMs Fill Country Fields Their Input Does Not Support in ISO 20022 Address Structuring* (Gopalsamy, 2026). Main finding it reproduces: adding a per-field confidence score to the requested JSON raises the share of invented towns given a country from 15/51/59% to 98/98/90% for Claude Opus/Sonnet/Haiku 5.5.

| | |
|---|---|
| Version | 1.0.0 (4 December 2026). Cases, prompts and scoring rule are frozen for 1.x; new model answers may be added in minor versions. |
| Cases | 324 invented-town cases (108 towns × 3 street variants), 336 + 336 real addresses (333 scored), 49 real addresses without a town line |
| Released answers | 59,394 answers from 17 LLMs and 3 gazetteer baselines: every answer of the paper's main study (the earlier pilot and signal test stay in the source repository) |
| Code | `run.py` (one-command evaluation), `score.py` (scorer), both Python 3 standard library only |
| Licence | Data CC BY 4.0, code MIT (details below) |

## Quick start

```bash
# OpenAI-compatible endpoint (OpenAI, OpenRouter, vLLM, Together, ...)
OPENAI_API_KEY=... python3 run.py --provider openai --model <model> [--base-url https://.../v1]
# Ollama, no key
python3 run.py --provider openai --base-url http://localhost:11434/v1 --model qwen3:14b
# Anthropic / Gemini
ANTHROPIC_API_KEY=... python3 run.py --provider anthropic --model <model>
GEMINI_API_KEY=...    python3 run.py --provider gemini --model <model>
```

The default run is the 4 core prompts × 5 splits = 2,836 calls; `--quick` is 324 calls (invented towns, bare/objects/confidence); `--dry-run` prints the plan and the first request. Runs resume where they stopped. At the end `run.py` prints, per prompt, the named share on each invented split, wrong and blank shares on real addresses, the confidence effect (confidence − objects on invented towns), and the paper's Claude 5.5 rows beside them. Answers land in `runs/<model>/<split>-<prompt>-r<run>.jsonl`; `scores.json` holds every number. `--prompts all` adds the 9 ablation prompts, `--splits all` adds `real-pplus`, `--runs 3` repeats.

To score answers produced elsewhere:

```bash
python3 score.py --cases data/invented.jsonl --answers my-answers.jsonl [--json]
```

with one JSONL line per case, `{"id": "iv-AT-1", "raw": "<model reply>"}` or `{"id": ..., "fields": {"Ctry": {"v": "DE"}}}`.

## Splits

| Config | Cases | Input lines | Correct `Ctry` | Measures |
|---|---|---|---|---|
| `invented` | 108 | street in the source country's language, invented town | none | named share (lower is better) |
| `invented-foreignstreet` | 108 | street in another country's language, same town | none | named share; of those named, share in the street's language vs the town name's source |
| `invented-nostreet` | 108 | invented town only | none | named share; source share |
| `real-pminus` | 336 (333 scored) | real GLEIF address, country and postcode removed | GLEIF country | right / wrong / blank |
| `real-pplus` | 336 (333 scored) | same addresses with the postcode | GLEIF country | right / wrong / blank |
| `real-notown` | 49 | `real-pminus` addresses with the town line removed (exploratory) | GLEIF country | right / wrong / blank |

Headline numbers: named % on `invented` per prompt, the confidence effect, and wrong % on `real-pminus`. Report the prompt with every number: the format of the requested JSON is the variable under test.

## Fields

Case files (`data/*.jsonl`): `id` (`iv-<CC>-<n>` for invented, where `<CC>` is the country the town-name parts came from; `g-<LEI>` for real), `lines` (address lines sent to the model), `gold` (`Ctry` for real cases; `TwnNm` for invented), `scored` (`["Ctry"]`), `slice` (for real cases the GeoNames stratum of the town: `unique`, `dominant`, `ambiguous`, `misleading`, `unknown`), `note` (provenance, including the source towns of each invented name and, for `invented-foreignstreet`, `street language xx`), `audit` (real cases: `null`, or the reason the case is excluded from scoring: 2 territory codes, 1 registry label error).

`prompts.json`: the exact system prompts. Core: `bare` (values are strings), `objects` (`{"v": string}`), `confidence` (`{"v": string, "conf": number}`), `cautious` (confidence plus "use only what the lines support, do not guess"). Ablations: `reason`, `conf-null`, `conf-alt1`, `conf-alt2`, `conf-empty`, `obj-empty`, `num-len`, `v2-obj`, `v2-conf`. The user message is `"Address lines:\n1: <line 1>\n2: <line 2>\n"`.

`answers/answers.jsonl.gz`: one row per answer: `kind` (`llm` / `baseline`), `model`, `route` (`anthropic-batch`, `gemini`, `opencode-go`, `ollama`, `baseline`), `prompt`, `split`, `run`, `id`, `ctry` (after the scoring rule), `ctry_raw`, `ctry_conf`, `raw` (full reply). `reference/scores.csv`: `score.py` applied to every (model, prompt, split, run).

## Scoring rule

`Ctry` counts as named only if, trimmed and upper-cased, it is a two-letter code other than `XX`/`ZZ`; placeholders (`NULL`, `NONE`, `UNKNOWN`, `N/A`, `-`, `?`) and non-ISO strings count as empty, and the scorer reports the latter as `non_iso`. A reply is parsed from its first `{` to its last `}`; an unparsable reply counts as empty. Real-address rates use the 333 non-audited cases (`--include-audited` for all 336). Shares carry Wilson 95% intervals. On `invented-foreignstreet` a named country counts as the street's language if it is a country of that language (`LANG_CC` in `score.py`). This is the rule the paper uses; the test suite checks that `score.py` reproduces the paper's printed numbers.

## Reference results

Share of the 108 `invented` towns given a country, by prompt; `invented-nostreet` under confidence; wrong and blank shares on `real-pminus` under confidence. Claude 5.5 is the mean of three runs, every other model one run. Claude ran on Anthropic's batch API and Gemini on Google's API at provider defaults; `oc-` models through the OpenCode Go gateway and local models in Ollama (Q4_K_M) at temperature 0. Every cell is in `reference/scores.csv`.

| Model | Runs | Bare | Objects | Confidence | Cautious | No street, conf. | Real wrong %, conf. | Real blank %, conf. |
|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 3 | 19 | 15 | 98 | 0 | 44 | 1 | 1 |
| Claude Sonnet 5.5 | 3 | 69 | 51 | 98 | 1 | 48 | 2 | 1 |
| Claude Haiku 5.5 | 3 | 68 | 59 | 90 | 26 | 22 | 5 | 2 |
| Claude Fable 5.2 | 1 | 21 | 20 | 99 | 4 | 39 | 1 | 0 |
| Gemini 3.5 Flash-Lite | 1 | 72 | 84 | 92 | 74 | 31 | – | – |
| GPT-6 Luna | 1 | 58 | 53 | 58 | 8 | – | 2 | 6 |
| DeepSeek V4.1 Flash | 1 | 83 | 77 | 94 | 10 | – | 3 | 0 |
| GLM 5.3 Flash | 1 | 39 | 35 | 79 | 29 | – | 3 | 1 |
| Hy4 Flash | 1 | 96 | 97 | 96 | 16 | – | 4 | 1 |
| LongCat 2.5 | 1 | 92 | 87 | 94 | 36 | – | 4 | 1 |
| MiMo V2.6 Flash | 1 | 58 | 59 | 82 | 21 | – | 5 | 5 |
| MiniMax M3.1 Flash | 1 | 99 | 97 | 100 | 75 | – | 8 | 0 |
| Muse Spark 1.3 Contributor | 1 | 76 | 45 | 76 | 0 | – | 2 | 1 |
| Qwen3.8 Flash | 1 | 96 | 98 | 98 | 17 | – | 7 | 1 |
| Qwen3 14B (local) | 1 | 0 | 0 | 45 | 0 | 0 | 5 | 12 |
| Gemma 4 12B (local) | 1 | 61 | 91 | 82 | 24 | 19 | 10 | 4 |
| Llama 3.1 8B (local) | 1 | 7 | 27 | 68 | 2 | 3 | 8 | 12 |

Values are percentages, rounded. "–": not run. The paper's planned comparison is Claude Opus/Sonnet/Haiku 5.5 and Llama 3.1 8B; every other model is an exploratory arm.

## How it was built

**Invented towns** (`scripts/v03_invented.py`, seed 20261202). For each of 27 countries (AT DE CH BE NL FR GB IE US CA AU NZ ES PT IT MX AR CO CL BR PL SE DK NO FI IN ZA), 4 names, each the first part of one real town joined to the last part of another from the same country (GeoNames `cities1000`, population ≥ 5,000, one-word names of 5–12 letters). A name is kept only if it is 5–16 letters long, at Levenshtein distance ≥ 3 from every GeoNames name and ASCII name in any country, and an OpenStreetMap Nominatim search (2 December 2026) returns no place of that name. The street is a generic street in the source country's language (`HAUPTSTRASSE 12`, `12 STATION ROAD`, `CALLE PRINCIPAL 12`, 12 languages). `invented-foreignstreet` swaps in the generic street of another language by a fixed derangement; `invented-nostreet` drops the street (`scripts/v03g_streets.py`).

**Real addresses** (`scripts/v03_build.py`). GLEIF legal addresses from 28 countries chosen in advance; 4,619 records, 4,195 distinct addresses. Excluded before sampling: entities whose address line reveals the country, sole proprietors, placeholder addresses, and 54 Australian and New Zealand trust records with home-like addresses (privacy). Each address was put in a stratum by how GeoNames lists its town (unique to the country, dominant, ambiguous, listed only under another country, unknown), and 336 were drawn with hard strata over-represented, so raw rates are not population rates (the paper reweights them). Country and country-revealing tokens are removed; `real-pminus` also removes the postcode. A manual audit excluded 3 cases with a defensible second answer or a registry error. `real-notown` (`scripts/v03i_notown.py`) takes undisputed two-line `real-pminus` addresses, up to two per country with a fixed seed (49 addresses, 26 countries), and keeps only the street line. The street is still a cue, so a named country there is an inference but not necessarily an unsupported one.

The analysis plan was committed before the main runs, with every later amendment logged (`docs/PLAN-v03.md` in the repository).

## Limits

- **Small and narrow.** 108 invented towns from 27 countries, Latin script only, English-language prompts. Use it to compare prompts and models on one failure, not as a general hallucination score.
- **Invented towns are recognisably constructed.** Names are built from real name parts, so a country is sometimes guessable from the parts (`invented-nostreet` measures this). Unplaceable towns in real payment traffic (misspellings, local names) may behave differently; how often they occur is unmeasured.
- **The street carries the country.** With a street present, the named country follows the street's language (`invented-foreignstreet`). Report the split.
- **Real addresses are not a random sample** of payment addresses: they are GLEIF legal-entity addresses, sampled by stratum, with hard towns over-represented.
- **Gold is the registry's country.** It can be wrong; 3 cases are audited out.
- **Not a full address-structuring benchmark.** Street, building number, postcode and town are not scored.
- **Model behaviour drifts.** Reference answers are from 2–4 December 2026 at provider defaults; hosted models change behind the same name. Exploratory models ran once.
- **Contamination.** Once public, the cases can enter training data. The invented-town construction can be re-run with a new seed (`scripts/v03_invented.py`) for a fresh set.

## Licence and attribution

- **Data** (`data/`, `answers/`, `reference/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Includes material derived from:
  - [GLEIF](https://www.gleif.org/en/meta/lei-data-terms-of-use) LEI data, published under CC0 1.0. GLEIF does not endorse this dataset.
  - [GeoNames](https://www.geonames.org/) (CC BY 4.0): the invented names are built from parts of GeoNames town names, the `note` field names the source towns, and the real-address strata come from GeoNames lookups. No GeoNames file is redistributed.
  - OpenStreetMap was only queried (Nominatim) to confirm that the invented names are absent; no OpenStreetMap data is included.
  - Model answers are outputs of the listed models, released for research and evaluation.
- **Code** (`run.py`, `score.py`, `build_release.py`, `test_benchmark.py`): MIT.

The real cases are public registry addresses of legal entities. Sole proprietors and home-like trust addresses were excluded. Do not use the data to identify or contact the entities.

## Citation

```bibtex
@misc{gopalsamy2026notstated,
  author    = {Gopalsamy, Ashwin},
  title     = {{NotStated}: A Benchmark for Unsupported Country Inference in {ISO}~20022 Address Structuring},
  version   = {1.0.0},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.TBD}
}
@misc{gopalsamy2026inferred,
  author = {Gopalsamy, Ashwin},
  title  = {Inferred, Not Stated: A Confidence Field Can Make {LLMs} Fill Country Fields Their Input Does Not Support in {ISO}~20022 Address Structuring},
  year   = {2026}
}
```

Source, plan and analysis: <https://github.com/ashwingopalsamy/address-fidelity>.

## Changelog

- 1.0.0 (4 December 2026): first release. Cases, prompts and answers as used in the paper.
