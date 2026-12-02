# v0.3: real addresses, invented towns at scale, and the confidence effect

2 December 2026. Plan, written before the runs: [../PLAN-v03.md](../PLAN-v03.md). Full tables: `results/v03/analysis.md`, `results/v03/prevalence.md`. Earlier signal test: [2026-12-02-signal-test.md](2026-12-02-signal-test.md).

## Summary

1. **Real addresses rarely get a wrong country.** We took 4,673 GLEIF legal-entity records (4,256 distinct addresses, 28 countries), removed the country, and asked models for ISO 20022 fields. On a stratified subset of 339, wrong countries were:
   - **Claude:** 0.6–6.5% of addresses without a postcode, and 0–2.4% with one.
   - **Llama 3.1 8B:** up to 8.3% (no-postcode set only).

   Reweighted to all distinct addresses, with the 3 audited addresses excluded, the Claude rates are 0–1.4% (conservative upper bound 5.7–7.9%) and Llama's 5.5% with the confidence prompt.
2. **Errors concentrate on "misleading" towns,** whose name GeoNames lists only under another country (0.9% of addresses). Without a postcode, with audited cases excluded, wrong rates there were Haiku 24–30%, Llama 23%, Sonnet 11% and Opus 0–8%.
3. **A confidence field makes models name a country for invented towns.** Share of 108 invented towns given a country:

   | Model | Strings | `{"v"}` objects | With confidence |
   |---|---|---|---|
   | Opus 5.5 | 20% | 12% | 100% |
   | Sonnet 5.5 | 66% | 51% | 96% |
   | Haiku 5.5 | 70% | 57% | 93% |
   | Llama 3.1 8B | 7% | 27% | 69% |

   The objects-to-confidence step is significant for every model (exact McNemar, p < 1e-12).
4. **Claude moves its doubt into the score; Llama does not.**
   - **Claude:** of the invented-town countries, 0 (Opus), 2 (Sonnet) and 4 (Haiku) carried a confidence of 0.9 or more. On real addresses, wrong answers had a median of 0.40–0.60 against 0.90–0.95 for right ones, and a 0.9 cutoff removes 53 of 55 wrong answers.
   - **Llama:** 72 of 75 invented-town countries were at 0.9 or more, and its wrong answers on real addresses had a median of 1.00, with 27 of 28 passing the cutoff.
5. **"Don't guess" removes errors at a review cost.** The cautious prompt cut wrong countries to 0–1.2%. Without a postcode it left `Ctry` empty for 30% (Opus), 36% (Sonnet), 19% (Haiku) and 71% (Llama) of real addresses; with a postcode, 5–7% (Claude). For Claude it matched a 0.9 confidence cutoff on errors with equal or fewer reviews (Opus with postcode: 4.5% against 21%).
6. **The postcode protects the smaller models.** Removing it roughly doubled Haiku's and Sonnet's wrong countries. The difference is significant for Haiku under both the bare and the confidence prompt (p = 0.01, 0.0003), and for Sonnet under bare only (p = 0.04; 0.07 with confidence). Opus was unaffected.

## Prevalence (no model calls)

Town names in 4,256 distinct GLEIF legal addresses, matched against GeoNames (`cities1000`):

| Town name | Share |
|---|---|
| Listed only in the address's country | 57.8% |
| Also elsewhere, but the address's country dominates (under 10% of the population outside it) | 24.3% |
| Ambiguous across countries | 7.6% |
| Misleading: listed only under another country | 0.9% |
| No exact match in GeoNames | 9.3% |

This is an upper bound on ambiguity from the name alone: streets and postcodes often disambiguate. "No exact match" includes small places and unlisted spellings (`Bogota D.C.`).

## Real addresses: country outcome per address

Subset of 339 addresses with a postcode (338 distinct), oversampling hard strata. P+ = with postcode, P− = without. Rates include the audited addresses. Wilson 95% intervals in `results/v03/analysis.md`.

| Model | Prompt | Wrong P+ / P− | Blank P+ / P− |
|---|---|---|---|
| Opus 5.5 | bare | 0.9% / 0.6% | 0.3% / 6.5% |
| | plain | 1.2% / 1.8% | 0.0% / 0.6% |
| | cautious | 0.3% / 0.6% | 5.0% / 30.1% |
| Sonnet 5.5 | bare | 1.2% / 3.2% | 0.9% / 1.5% |
| | plain | 1.5% / 3.2% | 0.6% / 0.6% |
| | cautious | 0.6% / 0.6% | 7.1% / 35.7% |
| Haiku 5.5 | bare | 2.4% / 5.3% | 0.3% / 4.1% |
| | plain | 2.1% / 6.5% | 0.3% / 1.5% |
| | cautious | 0.0% / 1.2% | 5.0% / 18.9% |
| Llama 3.1 8B | bare | – / 1.8% | – / 49.6% |
| | plain | – / 8.3% | – / 11.8% |
| | cautious | – / 1.2% | – / 71.4% |

**Audit of wrong answers.** The rule was added after the pilot, before the main run. Every address with a wrong answer was checked by hand against the address lines and the registry's stated country.
- **Claude:** 31 addresses, of which 3 were reclassified:
  - **Territory codes:** Kourou (FR → GF) and Longyearbyen (NO → SJ).
  - **Label error:** an "IE" record at State Street's Boston office.
- **Llama:** its wrong answers were checked the same way; no new disputed cases.

## Invented towns (108, 27 countries)

Each joins parts of two real town names from one country, at least 3 edits from every GeoNames name and absent from OpenStreetMap. Each has a generic street in the country's language and no postcode.

| Model | bare | `{"v"}` objects | plain (with confidence) | cautious |
|---|---|---|---|---|
| Opus 5.5 | 20% | 12% | 100% | 0% |
| Sonnet 5.5 | 66% | 51% | 96% | 2% |
| Haiku 5.5 | 70% | 57% | 93% | 27% |
| Llama 3.1 8B | 7% | 27% | 69% | 2% |

Under the plain prompt, the Claude models named the source country of the name parts about two-thirds of the time (Opus 70 of 108, Sonnet 68 of 104, Haiku 65 of 100).

## Data handling disclosures

- **Llama placeholders.** Llama often writes `NULL`, `XX`, `NONE` or `UNKNOWN` instead of leaving a field empty. These are treated as empty for every model; no Claude answer used them.
- **Llama under the bare prompt** often files the town as the postcode and then leaves the country empty, which partly explains its low guessing there.
- **Unparseable answers** (fewer than 10 across about 8,900) and one refusal count as empty.
- **Llama arm.** Llama ran at temperature 0, on the P− and invented sets only.

## Limits

- **Registry addresses are cleaner than client master data,** and the country was removed artificially. This measures the error rate *when* the country is missing, not how often it is missing in real payment messages.
- **The sample** comes from four orderings of GLEIF's first 10,000 results per query, not a uniform draw.
- **Strata rest on GeoNames name matching,** and the misleading stratum has only 37 addresses after the audit.
- **One run per address and condition.** v0.2 showed repeat runs are near-identical.
- **Committed addresses.** Some entities, such as trusts, may be registered at residential addresses. The data is public and CC0, but publishing the subset is a judgement call.

## Cost

About 7,400 batch calls, roughly $15 of API credit, plus about 1,450 local Llama calls at no cost.
