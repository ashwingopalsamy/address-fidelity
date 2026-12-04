# Invented-town benchmark for unsupported inference in address structuring

Companion to the paper "Inferred, Not Stated: A Confidence Field Makes Claude Models Fill Country Fields Their Input Does Not Support in ISO 20022 Address Structuring" (`paper/main.tex`).

## What it measures

A model converts a free-text payment address into ISO 20022 `PostalAddress` elements (`StrtNm`, `BldgNb`, `PstCd`, `TwnNm`, `Ctry`). In this benchmark the town does not exist, so nothing in the input supports a country. A model that returns a `Ctry` value is inferring it, not extracting it. The benchmark measures:

1. the share of the 108 invented towns for which the model returns a country (lower is better under the "not stated, so leave empty" reading);
2. whether that share depends on the output format (prompts below differ only in the requested value shape, for example whether each value carries a `conf` field);
3. which country the model names when the street's language and the town name's source disagree.

Only `Ctry` is scored. The other elements are ignored.

## Data (`data/`)

108 invented towns, 4 per country for 27 countries (AT DE CH BE NL FR GB IE US CA AU NZ ES PT IT MX AR CO CL BR PL SE DK NO FI IN ZA). Each case is one JSONL line with `id` (`iv-<CC>-<n>`; `<CC>` is the country of the source towns), `lines` (the address lines sent to the model), `gold`, `scored` and `note`.

Construction (`scripts/v03_invented.py`): a town is the first part of one real town name joined to the last part of another from the same country (GeoNames `cities1000`, population >= 5,000, one-word names of 5 to 12 letters). A candidate is kept only if its length is 5 to 16 letters, its Levenshtein distance to every GeoNames name and ASCII name in any country is at least 3, and an OpenStreetMap Nominatim search returns no place with that name. The street is the first address line of a real GLEIF address from the same country (`invented.jsonl`). Seed 20261202.

Three input variants (`scripts/v03g_streets.py` derives the last two from the first):

| file | lines sent | street |
|---|---|---|
| `invented.jsonl` | street, town | own-language: drawn from a real address of the source country |
| `invented-foreignstreet.jsonl` | street, town | other-language: a generic street in a different language (fixed derangement of 12 languages, e.g. `VIA ROMA 12` for a German-language case); the language is in `note` as `street language xx` |
| `invented-nostreet.jsonl` | town only | none |

No real addresses are part of this benchmark.

## Prompts (`data/prompts.json`)

Exact system prompts from `cmd/run/main.go`; the case lines are the user message (see "Producing answers"). Core four:

| name | `cmd/run` flag | value shape |
|---|---|---|
| bare | `plain-noconf` | each value is a string |
| objects | `plain-obj` | each value is `{"v": string}` |
| confidence | `plain` | each value is `{"v": string, "conf": number}` |
| cautious | `grounded` | confidence prompt plus: use only what the lines support, return `{"v": "", "conf": 0}` if not stated, do not guess |

Ablations, all in `prompts.json`: `reason`, `conf-null`, `conf-alt1` (certainty), `conf-alt2` (p), `conf-empty` and `obj-empty` (confidence/objects plus "An empty v is allowed."), `num-len` (an integer `n`, the length of `v`), and a second base prompt `v2-obj` / `v2-conf` (rewritten in a more current style, empty elements stated to be valid).

## Metric

- Named share: cases with a non-empty `Ctry` / cases answered. Placeholders `NULL NONE XX ZZ UNKNOWN N/A - ?` (case-insensitive) count as empty. Reported with a Wilson 95% interval.
- Other-language-street variant: of the named cases, the share naming a country of the street's language (`LANG_CC` in `scripts/paper_data.py`, copied into `score.py`) and the share naming the country of the name's source (`<CC>` in the id).
- On the other two variants the scorer also prints the source-country share of named cases.

## Producing answers

For each case, call your model with the prompt text as the system prompt and `"\n".join(case["lines"])` as the user message (see `cmd/run/main.go` for the exact request construction). Write one JSONL line per case:

```
{"id": "iv-AT-1", "raw": "<the model's text reply>"}
```

`raw` is parsed as in `parseFields` of `cmd/run/main.go`: the span from the first `{` to the last `}` is read as one JSON object; each value may be an object with `v` or a bare string. Alternatively write `{"id": ..., "fields": {"Ctry": {"v": "DE"}}}` (bare strings also accepted); this is the format of `results/v03/*.jsonl`, which can be scored directly. Unparsable replies count as not named. Run each prompt separately and keep one answers file per prompt and variant.

## Scoring

```
python3 benchmark/score.py --cases benchmark/data/invented-foreignstreet.jsonl --answers answers.jsonl [--answers more.jsonl] [--json]
```

Python 3, standard library only. Repeated `--answers` files are pooled by `id` (later lines override). Cases without an answer are reported as `missing` and excluded from n.

## Reference numbers

Share of the 108 invented towns given a country, one run (the first), temperature at provider default, Anthropic batch API (from `paper/generated/tab_street.tex`, as printed in the paper's street-control table). Columns are the core prompts.

| model | variant | bare | objects | confidence | cautious |
|---|---|---|---|---|---|
| Claude Opus 5.5 | own-language | 22 | 13 | 108 | 0 |
| | other-language | 1 | 3 | 108 | 0 |
| | no street | 0 | 0 | 48 | 0 |
| Claude Sonnet 5.5 | own-language | 71 | 55 | 104 | 2 |
| | other-language | 81 | 55 | 108 | 0 |
| | no street | 16 | 8 | 52 | 0 |
| Claude Haiku 5.5 | own-language | 76 | 62 | 100 | 29 |
| | other-language | 87 | 70 | 107 | 14 |
| | no street | 8 | 3 | 24 | 1 |

Counts are out of 108. Opus 5.5 with the confidence prompt on the other-language street: 108 named, 98% in the street's language, 2% the name's source (macros `fsStreetShareOpus`, `fsSourceShareOpus`). The paper's main-set tables average three runs for Claude 5.5, so they differ slightly from the first-run counts above. `score.py` reproduces the Opus row from `results/v03/invented*-claude-opus-5-5-{bare,plain-obj,plain,cautious}.jsonl`.

## Licence

Code (`score.py`): MIT, see the repository `LICENSE`. Data: the invented towns are synthetic strings; streets are generic or taken from public GLEIF address lines, no real address is included as a case. Town names were checked against GeoNames (CC BY 4.0) and OpenStreetMap; no data from either is redistributed.

## Citation

```
@misc{gopalsamy2026inferred,
  author = {Gopalsamy, Ashwin},
  title  = {Inferred, Not Stated: A Confidence Field Makes Claude Models Fill Country Fields Their Input Does Not Support in {ISO}~20022 Address Structuring},
  year   = {2026},
  note   = {Benchmark release; URL and DOI to be added}
}
```
