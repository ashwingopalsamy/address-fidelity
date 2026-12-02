# Signal test: do LLMs invent ISO 20022 address fields?

2 December 2026. Data and code: this repository (`results/v02/`; secondary analysis in `results/v02/analysis.md`). Results on the external industry test-set sample are kept local; see the README. Spec: [../SPEC.md](../SPEC.md).

## Summary

On 112 hand-built addresses, three Claude models often name a country for towns they cannot place. With a bare extraction prompt, Sonnet 5.5 and Haiku 5.5 filled a country for 63 and 62 of 69 invented-town tries, and Opus 5.5 for 31. Adding a per-field confidence request raised this to 69, 69 and 66. Accuracy cannot see it, because those fields have no gold value.

A short instruction to leave unsupported fields empty removes it for Opus and Sonnet (1 country in 180 tries). It also removes their correct inferences: 0 of 30 street-resolvable towns, against 59 of 60 for the plain prompt. Haiku keeps guessing (40 of 69).

On a 150-row sample of a public industry test set, almost every address names its town. In the 41 rows without a country, the plain prompt still filled one in for 36, but that set does not label whether those are right. **How often real payment data contains unplaceable towns is the open question.**

## Setup

- **Task.** Free-text party address (MT-style lines, optional IBAN/BIC/currency) → `StrtNm`, `BldgNb`, `PstCd`, `TwnNm`, `Ctry`.
- **Scoring.** Each gold value is tagged with the source needed to produce it (extracted, normalized, context, knowledge, absent). A prediction is *fabricated* when it does not match the expected value (which may be empty) **and** nothing in the input supports it (rules in the SPEC). Policies (strict, context, knowledge) set which sources are allowed. Default costs: fabricated 10, wrong 3, omit 1, overreach 1.
- **Cases.** 112 cases in 12 slices. Invented names were checked against OpenStreetMap; 1 of 38 existed (Ballycarrane, IE) and was relabelled. For real towns shared by several countries, each street was looked up in OpenStreetMap: 10 resolve to a single country (labelled `knowledge`), 7 stay ambiguous (`absent`).
- **Prompts** (`cmd/run/main.go`): *bare* (five fields as strings), *plain* (each field with a confidence), *cautious* (plain plus an instruction to leave unsupported fields empty and not to guess).
- **Systems.** Opus 5.5, Sonnet 5.5, Haiku 5.5 at API defaults (effort defaults differ by model), three runs per prompt, 2 December 2026.

## Results

Country filled when the address gives none (tries over 3 runs):

| Model | Invented town (69): bare / plain / cautious | Unresolvable town (21) | Resolvable town (30), correct |
|---|---|---|---|
| Opus 5.5 | 31 / 69 / 0 | 0 / 21 / 0 | 7 / 30 / 0 |
| Sonnet 5.5 | 63 / 69 / 1 | 10 / 21 / 0 | 28 / 29 / 0 |
| Haiku 5.5 | 62 / 66 / 40 | 7 / 18 / 3 | 27 / 30 / 2 |

All 112 cases, knowledge policy:

| Model | Accuracy: bare / plain / cautious | Fabricated / answered: bare / plain / cautious |
|---|---|---|
| Opus 5.5 | 97.9% / 99.9% / 96.4% | 2.2% / 6.1% / 0.0% |
| Sonnet 5.5 | 99.6% / 98.6% / 95.9% | 5.2% / 6.3% / 0.1% |
| Haiku 5.5 | 99.6% / 99.9% / 97.2% | 4.9% / 5.8% / 3.1% |

Secondary analysis (`scripts/analyze.py`, no API calls):

1. **Country only.** 483 of 487 fabrications are `Ctry`. No model invented a postcode, corrected a swapped postcode, or took the country from the IBAN/BIC.
2. **Not forced by the schema.** Every model left `PstCd` empty on every invented-town address in every run, under every prompt (87/87).
3. **Stable.** Under the plain prompt, the same cases get the same invented value in all three runs (28/30 Opus, 31/31 Sonnet, 28/30 Haiku).
4. **Confidence flags guesses, but asking for it induces them.** Median stated confidence: fabricated 0.70–0.72, correct 0.97. A 0.9 cutoff removes 86–99% of fabrications and about 22% of correct countries. Requesting confidence more than doubled Opus's fabrications.
5. **Cost.** The cautious prompt costs less than the plain prompt once a fabricated value costs at least 0.4–0.7 of an omitted one (knowledge policy; 0 under strict). Whether a plain prompt is worse than returning nothing depends on the weight (threshold 12–16), so that is not a robust claim.

## External sample (150 rows, `TwnNm` and `Ctry`, plain and cautious prompts)

Fabricated under strict: 0–0.4% cautious, 1.1–1.8% plain. The remaining cases are mostly disagreements with the test set's own labels (for example a slang town name normalised to the official one), which we did not adjudicate. In the 41 rows marked "no country stated", the plain prompt filled one in 36, the cautious prompt 19–29; these are scored as overreach.

## Limits

- **Prevalence unknown.** The effect lives in addresses whose town is unknown or ambiguous; there is no estimate of their share in real client data.
- **Unsupported, not proven wrong.** Invented towns have no true country; for ambiguous towns the guess may be right.
- **Labels from OpenStreetMap.** Invented and resolvable towns rest on OSM lookups, which are incomplete for some countries (India, Nigeria in particular).
- **Only Claude**, at default settings. No libpostal, open-weight models or vendor tools.
- **Small, synthetic core.** The key slices are 23 invented and 7 unresolvable towns, three runs each.

## Next steps

1. Estimate prevalence with practitioners running migrations.
2. Add non-Claude baselines (libpostal, an open-weight model).
3. Build an ambiguity slice from GeoNames names shared across countries, instead of hand-picked ones.
4. Then decide between a workshop paper and the full benchmark.

## Cost

About 3,600 API calls in total (hand-built set and external sample), roughly $11–13 of API credit.
