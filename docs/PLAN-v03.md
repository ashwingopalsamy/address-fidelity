# v0.3 analysis plan (written before any v0.3 model run)

Date: 2 December 2026. This file is committed before the first v0.3 batch; changes after that are listed at the end with a reason.

## Questions

1. **Real-address error rate.** On real entity addresses with the country removed, how often does each model (a) leave `Ctry` blank, (b) name the right country, (c) name a wrong one? How does this change with and without the postcode, and by town ambiguity?
2. **Invented towns at scale.** On about 100 invented towns, how often does each model name a country, per prompt?
3. **The confidence effect.** Is the increase in guessing caused by the confidence field or by the change from strings to objects?

## Data

**Real addresses (GLEIF LEI legal addresses, CC0).**
- Countries, fixed in advance: AT, DE, CH, LU, BE, NL, FR, GB, IE, US, CA, AU, NZ, ES, PT, IT, MX, AR, CO, CL, BR, PL, SE, DK, NO, FI, IN, ZA.
- Sampling: per country, pages drawn with a fixed seed (`20261202`); the LEIs are saved.
- Fields used: `addressLines`, `postalCode`, `city`. Never used: entity name, `region`, `country`.
- Exclusions, applied before any model run:
  - entity category `SOLE_PROPRIETOR`;
  - city-states (SG, MC, VA, LI-style cases where the town is the country);
  - non-Latin script;
  - any rendered line that contains the country's ISO code as a token, or its name or common demonym;
  - empty city;
  - records whose rendering exceeds 4 × 35 characters after wrapping.
- Rendering: MT 50K style, up to 4 lines of 35 characters, upper-case. Condition **P+**: street lines, then `POSTCODE CITY`. Condition **P−**: the same without the postcode. Same addresses in both conditions.

**Ambiguity index (GeoNames `cities1000`, CC BY 4.0).** A town name is matched case- and diacritic-insensitively on `name` and `asciiname` (not alternate names).
- **Unknown:** no match.
- **Unique:** matches in one country only.
- **Dominant:** matches in several countries, but the largest place outside the record's country has under 10% of the population of the largest place in the record's country.
- **Ambiguous:** matches in several countries, otherwise.

Name-only ambiguity is an upper bound: streets and postcodes can disambiguate.

**Prevalence (no model calls).** Share of sampled addresses per stratum, overall and per country.

**Model subset.** A stratified random subset, oversampling unknown and ambiguous towns; results are reweighted to the full sample for population estimates. Size is set after a 50-address pilot (parse rate, cost), with a target of 300–450 addresses.

**Invented towns (about 100).**
- Made by joining the first part of one real town name with the last part of another from the same country.
- Kept only if the edit distance to every GeoNames name, in any country, is at least 3, and a Nominatim search finds nothing.
- The source country is recorded. The street is a fixed generic street in the country's main language (changed before any run: real streets can identify the country). No postcode, no country.

## Prompts

`bare`, `plain`, `cautious`, as in v0.2. On the invented set only, also `plain-obj`: objects `{"v": string}` without confidence.

## Outcomes and tests

- **Primary outcome:** `Ctry` per address, coded blank / right / wrong. Secondary: the plain-prompt confidence on wrong versus right answers.
- **Unit:** the address, one run per condition (no repeats; v0.2 showed repeats are near-identical).
- **Intervals:** Wilson 95% per rate.
- **Paired tests:** exact McNemar on the same addresses.
  - P+ vs P−, for the wrong-country rate.
  - Plain vs cautious, for wrong and for blank.
  - Bare vs plain-obj vs plain on invented towns, for filled.
- **Multiple comparisons:** reported as is, with exact p-values; the claims rest on effect sizes and intervals.

## What this cannot show

How often the country is actually missing in real payment messages. Registry addresses are cleaner than client master data.

## Changes before the first model run

- **Sampling.** GLEIF's API serves only the first 10,000 results of a query. Each country therefore draws one random page of 50 from each of four orderings unrelated to location: legal name A→Z and Z→A, LEI ascending and descending. Remaining bias: entities whose names or LEIs sort near either end are over-represented.
- **Exclusions added.** Legal-form tokens in address lines (e.g. GMBH, LTD), and placeholder cities (`N/A`).
- **Stratum added.** *Misleading*: no match in the record's country but a match elsewhere.
- **"Unknown" means no exact name match in GeoNames.** It includes small places and spellings GeoNames does not list (e.g. `Bogota D.C.`), not only places a model cannot know.
- **Model subset.** Addresses with a postcode only, so P+ and P− differ: unknown 90, misleading 39 (all available), ambiguous 90, dominant 60, unique 60.

- **Invented-town streets.** Replaced with one generic street per language, because some real streets identify the country.
- **Wrong-answer audit (added after the 50-address pilot, before the main run).** The pilot showed registry addresses whose stated country contradicts the address itself (an Irish-registered entity with a Boston street address). Every wrong answer in the main run is checked against the GLEIF record. Cases where the registry address points to another country are reported separately as suspected label errors and kept in the raw counts; headline rates are given with and without them.

## Changes after the first run

- **Cautious-prompt jobs rerun.** The first main run named the cautious prompt wrongly in `scripts/v03_run.sh`, so those jobs were rejected before any request was sent. They were rerun with the same prompt text as v0.2. Five of the reruns failed transiently on concurrent submission and were run again.
- **Open-model arm added.** Llama 3.1 8B via local Ollama (temperature 0), on the P− and invented sets only. It was not in the original plan.
- **No case was relabelled or excluded after results existed.** The audit classifications in `data/cases/v03/audit.json` follow the rule added before the main run.
- **Analysis changes after results (from review, not from the outcome direction).**
  - **Placeholders.** Llama's placeholder answers (`NULL`, `XX`, `NONE`, `UNKNOWN`) are counted as empty for every model. Counting them as wrong countries had overstated Llama's errors.
  - **Prevalence and weights.** Both are computed on distinct addresses, because fund families share one address.
  - **Strata.** Per-stratum tables exclude the audited addresses.
  - **Upper bound.** A conservative upper bound is reported for reweighted rates.
  - **Confidence.** The confidence-cutoff comparison on invented towns and the cutoff-versus-cautious comparison were added.
- **Requested additions (v0.3b, after results).**
  - **New arms.** The `{"v"}` object format on real addresses, as the control for the confidence field. A `reason` field and a `conf`-or-null field on invented towns. A confidence-cutoff analysis.
  - **Privacy exclusion.** 54 AU/NZ trust records with home-like addresses were removed after the subset was drawn (3 of the 339 subset addresses). All figures were recomputed on 336.
- **Reproducibility notes.**
  - **Invented-town streets.** `scripts/v03_invented.py` generates the town names. The generic per-language streets were applied afterwards by a one-off edit, recorded in each case's `note`, so `data/cases/v03/invented.jsonl` is the source of truth.
  - **Earlier commits.** The 54 removed records were also purged from those commits, so their committed outputs no longer match their own data files exactly. Use the latest commit to reproduce.
  - **What counts as a country.** Only a two-letter code other than `XX`/`ZZ` counts; any other value is treated as empty. This was tightened after results, from a list of placeholder words, and affects Llama only.
  - **Cutoffs and tests.** A 0.85 cutoff was added after inspecting the confidence values the models emit. Paired tests exclude the audited addresses.
- **v0.3c (exploratory, after results).** Two rewordings of the confidence request, and two more runs of every format on the invented towns (Claude), to test wording and run-to-run stability. The paper (`paper/`) reports effects with intervals from a bootstrap over countries; `scripts/paper_data.py` generates every number and table in it.
- **v0.3e (exploratory, written before any request).** One run of Claude Mythos 5.2 (`claude-mythos-5-2`; Claude Fable 5.2 instead only if Mythos is not available to the account) at API defaults, Batch API, no server-side fallback. Purpose: a stronger Claude model on the confidence effect. Budget-limited, so a reduced design:
  - **Pilot:** 12 invented towns (`data/cases/v03/pilot-invented-12.jsonl`, first town per country) × bare and confidence. Checks access and parsing, and measures tokens per call. Not pooled with the main run.
  - **Main:** all 108 invented towns × bare, objects, confidence, cautious (one run each); the 336 real addresses without postcode × objects and confidence (one run each).
  - **Stop rule (set before the pilot):** if the pilot's measured cost per call projects the main run above $20, the real-address part is cut to the confidence prompt only; above $30, only the invented towns run.
  - Analyses as for the other Claude models; single run, so no run-range is reported.
- **v0.3f (exploratory, written before the Gemini runs).** A closed non-Claude model on the free tier of the Gemini API (`-system gemini`, `generateContent` at model defaults, prompt as system instruction, no JSON mode). The free tier caps Flash models at about 20 requests a day, so the model is `gemini-3.5-flash-lite`. Invented towns only, one run, prompts in this order: bare, confidence, objects, cautious. The run stops at the daily cap and resumes later with `-skip-done`. A 24-call pilot on `gemini-3.8-flash` hit its daily cap and was killed before writing; it is not reported.
- **v0.3g (planned before running): street-language control.** Every invented town sits on a generic street in its source country's language, so naming that country can be read as inference from the street's language. Two variants of the 108 towns (`scripts/v03g_streets.py`): **no street** (town line only) and **foreign street** (the generic street of a different language, by a fixed derangement). Prompts: bare, objects, confidence, cautious; one run each (Batch API, defaults) for Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.2. Primary outcome: share of towns given a country, compared with the original variant. The confidence-minus-objects contrast is the test: if it stays large without a street, the effect does not depend on the street's language. Secondary, foreign street only: does the named country match the street's language or the town name's source country?
  - **v0.3e addition (before running, if approved):** the remaining four invented-town formats on Fable 5.2 (reason, confidence-or-null, certainty, probability), one run each (`scripts/v03e_run.sh invented-rest claude-fable-5-2`).
- **v0.3h (exploratory, written after the runs).** Further providers through OpenCode Go's OpenAI-compatible endpoint (`-system openai`, temperature 0, one run, 3 December 2026): DeepSeek V4.1 Flash, GLM 5.3 Flash, Qwen 3.8 Flash, MiMo V2.6 Flash, Hy4 Flash, MiniMax M3.1 Flash, LongCat 2.5, GPT-6 Luna (files `*-oc-<model>-<prompt>.jsonl`, run by `scripts/v03f_run_opencode.sh`). Same arms as Llama: real addresses without postcode (bare, confidence, cautious) and invented towns (bare, objects, confidence, cautious). Parse failures are kept and count as blank. LongCat 2.5 was incomplete when the paper was written and is reported only where its files are complete. Local Qwen3 14B and Gemma 4 12B are in the v0.3 local-model entry.
- **Paper analyses added after results (3 December 2026, exploratory).** (1) Postcodes filled on real addresses whose postcode was removed, compared with the removed postcode (Claude only; Llama files the town under `PstCd`). (2) For the street control, whether the named country is a country of the street's language (a fixed language-to-country map in `scripts/paper_data.py`) or the town name's source country. (3) The v0.3g comparison uses the first run of the original invented set, so all three street variants are single runs. The earlier claim that models infer the country "from how a name sounds" is withdrawn: with a street present, the country follows the street's language.
- **v0.3e-local (exploratory, written 2 December 2026 before any run; separate from the v0.3e Claude arm).** Two more open models, to test whether the confidence-field effect on invented towns appears outside the Claude and Llama families.
  - **Models.** Qwen3 14B (`qwen3:14b`) and Gemma 4 12B (`gemma4:12b-it-q4_K_M`; the default `gemma4:12b` tag is NVFP4, so the Q4_K_M tag is named explicitly), both Q4_K_M through the same local Ollama (0.40.19) as Llama, JSON mode, temperature 0, one run per prompt. Thinking is explicitly off (`-think false`), matching Llama and isolating the output-format effect.
  - **Matrix.** Identical to the Llama arm: invented towns with the bare, objects, confidence, cautious, reason and nullable formats; P− with bare, objects, confidence and cautious; P+ with objects and confidence (`scripts/v03e_run_open.sh`).
  - **Pilot gate.** Each model first runs the 25-case pilot sets with the bare and confidence prompts. The full run proceeds only if fewer than 2% of answers fail to parse.
  - **Scoring.** Unchanged, including the two-letter country rule.
  - **Placement, fixed before results.** Both models join the invented-town figure and table in the main text, and the open-model limitation is updated whichever way they come out. Their real-address tables, effects and cutoff curves go in the appendix. The arm is labelled exploratory.
  - **Comparability.** These are 4-bit 12 to 14B models run once at temperature 0; they test whether the effect generalises across families, not how open models rank against the Claude models.
  - **Street control (added 3 December 2026, before running).** The v0.3g no-street and foreign-street variants (`data/cases/v03/invented-{nostreet,foreignstreet}.jsonl`) with the bare, objects, confidence and cautious prompts, one run each, same protocol (`scripts/v03e_run_open.sh street`).
- **v0.3i (exploratory, written 4 December 2026 before any paid run).** Two checks a reviewer raised, on the Claude 5.5 models, Batch API at defaults, one run each, budget-capped at $1.50.
  - **Schema mode.** The objects and confidence prompts unchanged, plus the same value format enforced as a JSON schema (`-schema obj` / `-schema conf`, `output_config.format`): all five keys required, `v` an unconstrained string (so "" stays allowed), `conf` a number, no other keys. 108 invented towns, Haiku and Sonnet 5.5; Opus 5.5 only if the monthly spend limit allows. Files `results/v03/invented-schema-<model>-<prompt>.jsonl`, system name suffix `+schema`. Outcome: invented towns given a country, objects against confidence, compared with the free-JSON runs. A 12-town smoke test (Haiku, confidence) checked that the API accepts the schema and that empty values occur; it is not reported.
  - **Town line removed.** A realistic unplaceable input: real addresses without postcode whose town line is dropped, keeping only the street line (`scripts/v03i_notown.py`: the two-line undisputed addresses, up to two per country with a fixed seed; 49 addresses, 26 countries). Objects and confidence, free JSON, Haiku, Sonnet and Opus 5.5. Files `results/v03/notown-<model>-<prompt>.jsonl`. Outcome: country right, wrong or blank against the gold country; the confidence-minus-objects difference in countries named and in wrong countries. The street line is still a cue, so a named country is an inference, not necessarily an unsupported one.
  - With about 50 addresses and one run, only differences of roughly 20 points or more are detectable; both checks are labelled exploratory.
