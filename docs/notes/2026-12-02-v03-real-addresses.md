# v0.3: real addresses, invented towns at scale, and the confidence effect

2 December 2026. Plan, written before the runs: [../PLAN-v03.md](../PLAN-v03.md). Full tables: `results/v03/analysis.md`, `results/v03/prevalence.md`, `results/v03/thresholds.md`. Earlier signal test: [2026-12-02-signal-test.md](2026-12-02-signal-test.md).

## Summary

1. **Real addresses rarely get a wrong country.** We took 4,619 GLEIF legal-entity records (4,195 distinct addresses, 28 countries), removed the country, and asked models for ISO 20022 fields. On a stratified subset of 336, wrong countries were:
   - **Claude:** 0.6–6.2% of addresses without a postcode, and 0–2.1% with one.
   - **Llama 3.1 8B:** up to 8.3% without a postcode and 8.9% with one.

   Reweighted to all distinct addresses, with the 3 audited addresses excluded, the Claude rates are 0–1.4% (conservative upper bound 5.8–7.9%) and Llama's 5.5% with the confidence prompt.
2. **The highest error rates are on "misleading" towns,** whose name GeoNames lists only under another country (0.9% of addresses). Without a postcode, with audited cases excluded (35 addresses), wrong rates were Haiku 23–29%, Llama 9–26%, and Sonnet and Opus up to 9%.
3. **A confidence field makes models name a country for towns they cannot place.** On 108 invented towns, adding confidence to the `{"v"}` format raised the share given a country from 12% to 100% (Opus), 51% to 96% (Sonnet), 57% to 93% (Haiku) and 27% to 68% (Llama). Every step is significant (exact McNemar, p < 1e-12).
4. **For Claude it is the confidence field specifically.** A free-text `reason` field instead gave 19% (Opus), 26% (Sonnet) and 59% (Haiku). For Llama any extra field raised guessing (reason 48%), confidence most (68%).
5. **An explicit null option does not help.** With "conf may be null", no model ever returned null for a country it named. Claude guessed nearly as often as with a required confidence (92%, 88%, 92%); Llama 44%.
6. **On real addresses the confidence effect is small** (Experiment 1). Against the same format without confidence, the field mostly turned empty fields into right answers (Opus without a postcode: 6.0% → 0.6% empty). Without a postcode, wrong countries rose by 0.6–2.6 points across the four models, significant for none (exact McNemar, audited addresses excluded: Haiku p = 0.07, Llama p = 0.06), and at most 0.4 points on the reweighted mix.
7. **Claude moves its doubt into the score; Llama does not.**
   - **Claude:** of the invented-town countries, 0 (Opus), 2 (Sonnet) and 4 (Haiku) carried a confidence of 0.9 or more. On real addresses, wrong answers had a median confidence of 0.50–0.60 against 0.90–0.95 for right ones, and a 0.9 cutoff keeps 2 of 52 wrong answers.
   - **Llama:** 72 of 73 invented-town countries were at 0.9 or more, and 27 of 28 of its wrong real answers passed 0.9.
8. **Confidence cutoff versus the cautious prompt** (Experiment 3, `results/v03/thresholds.md`, chart `results/v03/thresholds.svg`). Real addresses without a postcode:
   - **At 0.8,** Opus and Sonnet accept no wrong countries and send 13% and 11% to review, against 30% and 36% for the cautious prompt. But 8% (Opus) and 22% (Sonnet) of invented countries pass.
   - **At 0.85,** Opus accepts no wrong and no invented countries with 19% review: better than the cautious prompt in this sample. Opus never gave an invented country more than 0.82. Sonnet (10%) and Haiku (12%) still pass invented countries. The cutoff was chosen on the same data; 0 of 333 and 0 of 108 are consistent with up to 1.1% and 3.4%.
   - **At 0.9,** invented countries fall to 0–4%, but review rises to 34–44%, no better than the cautious prompt.
   - **With a postcode,** a 0.85 cutoff reviews 2–9% with no wrong countries, against 5–7% for the cautious prompt.
   - **Llama:** no cutoff helps (12% review, about 8% wrong, 67% invented at both 0.8 and 0.9).
9. **The postcode protects the smaller Claude models.** Removing it more than doubled Haiku's wrong countries (p = 0.01 bare, 0.0003 confidence) and raised Sonnet's under the bare prompt (p = 0.02; 0.12 with confidence). Opus was unaffected, and so was Llama (8.9% with, 8.3% without, confidence prompt). Tests exclude the audited addresses.

## Prevalence (no model calls)

Town names in 4,195 distinct GLEIF legal addresses, matched against GeoNames (`cities1000`):

| Town name | Share |
|---|---|
| Listed only in the address's country | 58.0% |
| Also elsewhere, but the address's country dominates (under 10% of the population outside it) | 24.4% |
| Ambiguous across countries | 7.5% |
| Misleading: listed only under another country | 0.9% |
| No exact match in GeoNames | 9.2% |

This is an upper bound on ambiguity from the name alone. "No exact match" includes small places and unlisted spellings (`Bogota D.C.`).

## Real addresses: country outcome per address

Subset of 336 addresses with a postcode, oversampling hard strata. P+ = with postcode, P− = without. Rates include the audited addresses. Wilson 95% intervals in `results/v03/analysis.md`.

| Model | Prompt | Wrong P+ / P− | Blank P+ / P− |
|---|---|---|---|
| Opus 5.5 | bare | 0.9% / 0.6% | 0.3% / 6.5% |
| | objects | 0.6% / 1.2% | 0.6% / 6.0% |
| | confidence | 1.2% / 1.8% | 0.0% / 0.6% |
| | cautious | 0.3% / 0.6% | 5.1% / 29.8% |
| Sonnet 5.5 | bare | 1.2% / 3.0% | 0.9% / 1.5% |
| | objects | 1.2% / 1.8% | 0.9% / 4.2% |
| | confidence | 1.5% / 3.0% | 0.6% / 0.6% |
| | cautious | 0.6% / 0.6% | 6.8% / 35.7% |
| Haiku 5.5 | bare | 2.1% / 5.1% | 0.3% / 4.2% |
| | objects | 1.5% / 3.9% | 0.6% / 6.2% |
| | confidence | 1.8% / 6.2% | 0.3% / 1.5% |
| | cautious | 0.0% / 1.2% | 5.1% / 18.8% |
| Llama 3.1 8B | bare | – / 1.8% | – / 49.7% |
| | objects | 8.3% / 5.7% | 2.7% / 30.7% |
| | confidence | 8.9% / 8.3% | 1.5% / 11.6% |
| | cautious | – / 1.2% | – / 71.1% |

**Audit of wrong answers.** The rule was added after the pilot, before the main run. Every address with a wrong answer was checked by hand against the address lines and the registry's stated country.
- **Reclassified (3 addresses):**
  - **Territory codes:** Kourou (FR → GF) and Longyearbyen (NO → SJ).
  - **Label error:** an "IE" record at State Street's Boston office.
- **Llama:** its wrong answers were checked the same way; no new disputed cases.

## Invented towns (108, 27 countries)

| Model | bare | objects | reason | conf or null | confidence | cautious |
|---|---|---|---|---|---|---|
| Opus 5.5 | 20% | 12% | 19% | 92% | 100% | 0% |
| Sonnet 5.5 | 66% | 51% | 26% | 88% | 96% | 2% |
| Haiku 5.5 | 70% | 57% | 59% | 92% | 93% | 27% |
| Llama 3.1 8B | 7% | 27% | 48% | 44% | 68% | 2% |

Under the confidence prompt, the Claude models named the source country of the name parts about two-thirds of the time.

## Data handling and disclosures

- **Privacy exclusion.** 54 Australian and New Zealand records were removed. The rule: a trust-type legal name (trust, super fund, family) and an address with no business marker (level, suite, unit, floor, PO box, office, building). The rule was applied after the model subset was drawn, removing 3 of its 339 addresses; no other address changed. The list of removed LEIs is kept locally, not in the repository.
- **What counts as a country.** Only a two-letter code other than `XX` and `ZZ` counts. Llama often writes `NULL`, `XX`, "no country found" or a town name instead; these count as empty for every model. No Claude answer was affected.
- **Llama under the bare prompt** often files the town as the postcode, which partly explains its low guessing there.
- **Unparseable answers and refusals.** Fewer than 10 unparseable answers across about 11,500, and one refusal, count as empty.
- **Llama arm.** Llama ran at temperature 0. With the postcode, only the objects and confidence prompts were run.
- **Experiments 1–3** (objects on real addresses, reason and conf-or-null on invented towns, cutoff analysis) were added after the v0.3 results, at the author's request. They were not in the original plan.

## Limits

- **Registry addresses are cleaner than client master data,** and the country was removed artificially. This measures the error rate *when* the country is missing, not how often it is missing in real payment messages.
- **The sample** comes from four orderings of GLEIF's first 10,000 results per query, not a uniform draw.
- **Strata rest on GeoNames name matching,** and the misleading stratum has 35 addresses after the audit.
- **One run per address and condition.** v0.2 showed repeat runs are near-identical.

## Cost

About 9,500 batch calls, roughly $20 of API credit, plus about 2,000 local Llama calls at no cost.
