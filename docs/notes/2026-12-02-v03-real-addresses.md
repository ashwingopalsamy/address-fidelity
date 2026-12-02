# v0.3: real addresses, invented towns at scale, and the confidence effect

2 December 2026. Plan, written before the runs: [../PLAN-v03.md](../PLAN-v03.md). Full tables: `results/v03/analysis.md`, `results/v03/prevalence.md`. Earlier signal test: [2026-12-02-signal-test.md](2026-12-02-signal-test.md).

## Summary

1. **Real addresses rarely get a wrong country, unless the town's name belongs to another country.** We took 4,673 real legal-entity addresses (GLEIF, 28 countries), removed the country, and asked three Claude models for ISO 20022 fields. On a stratified subset of 339, wrong countries were 0–6.5% of addresses (0–1.4% reweighted to the full sample). Almost all errors fall on "misleading" towns, whose name exists only elsewhere in the gazetteer (Tottenham in Melbourne → GB, Mons in Queensland → BE). There Haiku is wrong in 26–31% of cases and Sonnet in 15%. Misleading towns are 0.9% of the sample.
2. **Telling the model not to guess works, but costs a third of real addresses.** The cautious prompt cut wrong countries to 0–1.2%. Without the postcode, it also left `Ctry` empty for 30% (Opus) and 36% (Sonnet) of real addresses whose country is known, against 1% or less with the plain prompt. With the postcode, 5–7%.
3. **The confidence field causes the guessing on invented towns.** On 108 invented towns, Opus named a country for 20% with plain strings and 12% with `{"v"}` objects, but for 100% once each field carried a confidence. Sonnet went 66% → 51% → 96%, and Haiku 70% → 57% → 93%. Every step is significant (exact McNemar, p ≤ 0.02). The object format alone slightly reduces guessing; the confidence request drives it.
4. **For Claude, confidence separates right from wrong on real addresses.** Median stated confidence was 0.90–0.95 for right countries and 0.40–0.60 for wrong ones. At a 0.9 cutoff, 2 of 55 wrong answers survive, while 68–81% of right ones do.
5. **It replicates outside Claude.** Llama 3.1 8B (local, temperature 0; P− and invented sets only) shows the same confidence effect on invented towns: 7% with strings, 32% with `{"v"}` objects, 86% with confidence, 2% cautious. But it is far less reliable on real addresses: 15.3% wrong countries with the plain prompt (9.3% reweighted). Its confidence does not flag errors: median 0.90 on wrong answers, and 27 of 52 wrong answers survive a 0.9 cutoff. With the bare and cautious prompts it leaves 48% and 71% of real addresses blank.
6. **The postcode protects the smaller models.** Removing it raised wrong countries for Sonnet (p = 0.04, bare prompt) and Haiku (p = 0.0003, plain prompt); Opus was unaffected.

## Prevalence (no model calls)

Town names in 4,673 eligible GLEIF legal addresses, matched against GeoNames (`cities1000`):

| Town name | Share |
|---|---|
| Unique to the address's country | 57.8% |
| Also elsewhere, but the address's country dominates (under 10% of the population outside it) | 25.4% |
| Ambiguous across countries | 7.2% |
| Misleading: found only in another country | 0.9% |
| No exact match in GeoNames | 8.7% |

This is an upper bound on ambiguity from the name alone: streets and postcodes often disambiguate. "No exact match" includes small places and unlisted spellings (`Bogota D.C.`).

## Real addresses: country outcome per address

Subset of 339 addresses with a postcode, oversampling hard strata. P+ = with postcode, P− = without. Wilson 95% intervals in `results/v03/analysis.md`.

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
| Llama 3.1 8B | bare | – / 3.5% | – / 47.8% |
| | plain | – / 15.3% | – / 4.7% |
| | cautious | – / 1.2% | – / 71.4% |

**Audit of wrong answers** (rule added after the pilot, before the main run). All 31 addresses with any wrong answer were checked against the registry record.
- **Territory codes (2 addresses).** Kourou (registry FR, model GF) and Longyearbyen (registry NO, model SJ). The answers are defensible ISO codes.
- **Label error (1 address).** An "IE" record whose address is State Street's Boston office.
- **The rest are genuine errors.**

Rates are reported with and without these 3 addresses; excluding them removes all of Opus's and nearly all of Sonnet's P+ errors.

## Invented towns (108, 27 countries)

Each joins parts of two real town names from one country, at least 3 edits from every GeoNames name, absent from OpenStreetMap, with a generic street in the country's language and no postcode.

| Model | bare | `{"v"}` objects | plain (with confidence) | cautious |
|---|---|---|---|---|
| Opus 5.5 | 20% | 12% | 100% | 0% |
| Sonnet 5.5 | 66% | 51% | 96% | 2% |
| Haiku 5.5 | 70% | 57% | 93% | 27% |
| Llama 3.1 8B | 7% | 32% | 86% | 2% |

Under the plain prompt, the country they named was the source country of the name parts about two-thirds of the time (Opus 70 of 108, Sonnet 68 of 104, Haiku 65 of 100). They guess from how a name sounds.

## Limits

- **Registry addresses are cleaner than client master data,** and the country was removed artificially. This measures the error rate *when* the country is missing, not how often it is missing in real payment messages.
- **The sample** comes from four orderings of GLEIF's first 10,000 results per query, not a uniform draw.
- **Strata rest on GeoNames name matching,** and the misleading stratum has only 39 addresses.
- **One run per address and condition.** v0.2 showed repeat runs are near-identical.

## Cost

About 7,400 batch calls, roughly $15 of API credit, plus about 1,450 local Llama calls at no cost.
