# Findings, decisions and open items

The single record of the address-fidelity study: every result, every corrected claim, every decision, what was spent and what is still open. Read this instead of the project threads.

**As of 3 December 2026, 15:30 UTC** (statistics and corrections from the paper rewrite, PR #8). Numbers come from the committed answers at commit `d8c1d89` (the final-paper branch, PR #4), regenerated with `python3 -I scripts/paper_data.py`; the regenerated output is byte-identical to the committed `paper/generated/`. The paper (`paper/main.pdf`) is the authoritative write-up; this file is its index and logbook. Anything not from a committed file is marked **unverified**.

Conventions: "invented" = one of 108 invented towns (no correct country exists); "real" = the 336-address GLEIF subset with country removed (333 undisputed in intervals and contrasts); prompts are *bare*, *objects* (`{"v"}`), *confidence* (`{"v","conf"}`), *cautious* (confidence + "leave unsupported fields empty"), plus the ablations *reason*, *confidence or null*, *certainty*, *probability*. Claude 5.5 invented-town values average three runs; everything else is one run. Intervals are 95% country-cluster bootstrap (differences) or Wilson (rates).

## 1. The answer in one paragraph

On real addresses with the country removed, models rarely name a wrong country (Claude 5.5 at most 1.4% reweighted to the full sample). On towns that do not exist, asking for a per-field confidence score makes models name a country anyway: Claude Opus/Sonnet/Haiku 5.5 go from 15/51/59% under objects to 98/98/90% under confidence, Fable 5.2 from 20% to 99%, Llama 3.1 8B from 27% to 68%, Qwen3 14B from 0% to 45%. Every rewording of the confidence request does this; a free-text reason field does not. The guess is not made from nothing: with a street present the named country is the street language's country (96% of 430 answers), and with no street the effect survives at about half size, following the town name's parts (80% of 166). The same prompt makes Claude restore removed postcodes, mostly correctly, from memory. Across 12 non-Claude models the effect is significant for 7, absent where a model already guesses ≥90% of the time without it. The stated score flags guesses for Claude (Opus and Fable never above 0.85) and for Muse Spark 1.3, GLM 5.3 Flash and MiMo V2.6 Flash, but not for the others. A plain "do not guess" instruction is the most reliable control; only for MiMo does a confidence cutoff beat it.

## 2. Design

| Item | What |
|---|---|
| Task | Legacy party address (≤4 upper-case lines of ≤35 chars) → JSON with `StrtNm`, `BldgNb`, `PstCd`, `TwnNm`, `Ctry`. Scored: `Ctry`, and `PstCd` in one analysis. A country counts only if it is a two-letter code other than `XX`/`ZZ`. |
| Real addresses | GLEIF legal addresses, 28 countries chosen in advance; 4,619 records, 4,195 distinct addresses after exclusions (country-revealing tokens, sole proprietors, placeholders, 54 AU/NZ trusts removed for privacy). Not a uniform sample (GLEIF API serves 10,000 results per query; 4 orderings × 1 random page of 50 per country). |
| Town strata (GeoNames) | Unique 58.0%, dominant 24.4%, ambiguous 7.5%, misleading 0.9%, unknown (no exact match) 9.2% of distinct addresses. Models saw a stratified 336-address subset that oversamples hard strata; population rates reweight by stratum. Every wrong answer hand-audited; 3 disputed addresses excluded from intervals → 333. |
| Invented towns | 108 towns, 27 countries: start of one real town + end of another, edit distance ≥3 to every GeoNames name, absent from OpenStreetMap. Each on a generic street in the country's language (e.g. `HAUPTSTRASSE 12`), no postcode, no country. |
| Street control (v0.3g) | Same 108 towns with no street, and with another language's street (fixed derangement of the 12 street languages). |
| Plan | `docs/PLAN-v03.md`, committed before the main runs, with every later amendment. Everything after Claude 5.5 + Llama is labelled exploratory. |
| Total answers committed | 48,640 (28,024 Claude, 432 Gemini, 12,192 OpenCode Go, 5,328 Qwen3 + Gemma, 2,664 Llama). The OpenCode count includes LongCat 2.5's two complete real-address files (672 answers), which are not yet reported. |

### Model coverage

Three groups, fixed order and lab colours across every table and figure (Ashwin's call: not grouped by serving path, no cross-vendor capability ranking). Weight status checked on Hugging Face on 3 Dec 2026. Cells count prompts run; ×3 = three runs.

| Model | Lab | Tier | Served by | Status | Real, with postcode | Real, without | Invented towns | Street control |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | |
| Opus 5.5 | Anthropic | largest | Anthropic API | planned | 4 | 4 | 8×3 | ✓ |
| Sonnet 5.5 | Anthropic | middle | Anthropic API | planned | 4 | 4 | 8×3 | ✓ |
| Haiku 5.5 | Anthropic | smallest | Anthropic API | planned | 4 | 4 | 8×3 | ✓ |
| Fable 5.2 | Anthropic | not stated | Anthropic API | exploratory | -- | 2 | 8 | ✓ |
| Qwen 3.8 Flash | Alibaba | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| Gemini 3.5 Flash-Lite | Google | Flash-Lite | Gemini API | exploratory | -- | -- | 4 | -- |
| Muse Spark 1.3 | Meta | Spark | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| GPT-6 Luna | OpenAI | Luna | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| **Open-weight models** | | | | | | | | |
| DeepSeek V4.1 Flash | DeepSeek | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| MiniMax M3.1 Flash | MiniMax | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| Hy4 Flash | Tencent | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| MiMo V2.6 Flash | Xiaomi | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| GLM 5.3 Flash | Zhipu | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| **Local models** | | | | | | | | |
| Qwen3 14B | Alibaba | 14B | Ollama | exploratory | 2 | 4 | 6 | -- |
| Gemma 4 12B | Google | 12B | Ollama | exploratory | 2 | 4 | 6 | -- |
| Llama 3.1 8B | Meta | 8B | Ollama | planned | 2 | 4 | 6 | -- |

Notes: the table is generated from the paper, so it still shows "--" for the Qwen3 14B and Gemma 4 12B street control; that run is done (§3.3b). Qwen 3.8 Flash is closed because Alibaba released Qwen3.8-Flash-Next, not the API model we called. Muse Spark 1.3 is closed because the hosted 1.3 weights are unpublished (Muse Spark Open, 15 Oct 2026, shares the base model but adds safety post-training); OpenCode serves it only as a "Contributor" model whose terms allow training on prompts (disclosed in the paper's Data and ethics). Local models: Ollama, Q4_K_M, JSON mode, temperature 0, thinking off. Gateway models: temperature 0. Claude and Gemini: provider defaults (Claude 5.5 effort defaults differ: Opus and Haiku medium, Sonnet high — **unverified** beyond the gap-analysis thread).

Not run, and why: Claude Mythos 5.2 (not enabled on Ashwin's key; rejected before billing); Gemini 3.8 Flash (free tier caps at 20 calls/day; pilot killed, not reported); Grok 4.7 (≈1,200 reasoning tokens/call; ~100 test calls used 11% of the Go month; Ashwin chose to skip; partial files deleted); Kimi K3.1 Pro and Qwen 3.8 Max (≈$12–14 each at list price, over the Go allowance); GPT-6.1 Sol / Terra (not on Go); OpenCode `*-free` models (HTTP 429 on direct API calls; free tier works only inside the OpenCode client); Gemma 4 26B (Ashwin agreed 12B suffices; MoE with ~4B active, tight on 24 GB).

## 3. Results

### 3.1 Real addresses: wrong countries are rare

Country outcome on the 333 undisputed real addresses, country and postcode removed, first run (%). "--" = not run. (Base changed from 336 to 333 on 3 Dec so every rate, interval and figure share one base; the three disputed answers are defensible.)

| Model | Wrong: bare | objects | confidence | cautious | Blank: bare | objects | confidence | cautious |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | |
| Opus 5.5 | 0.0 | 0.6 | 0.9 | 0.0 | 6.3 | 5.7 | 0.6 | 29.7 |
| Sonnet 5.5 | 2.4 | 1.2 | 2.1 | 0.0 | 1.2 | 3.9 | 0.6 | 35.7 |
| Haiku 5.5 | 4.5 | 3.6 | 5.7 | 1.2 | 4.2 | 6.0 | 1.5 | 18.6 |
| Fable 5.2 | -- | 0.0 | 0.9 | -- | -- | 3.6 | 0.0 | -- |
| Qwen 3.8 Flash | 7.2 | -- | 6.9 | 1.2 | 0.3 | -- | 0.9 | 47.1 |
| Muse Spark 1.3 | 1.8 | -- | 1.8 | 0.0 | 4.8 | -- | 0.9 | 97.0 |
| GPT-6 Luna | 2.1 | -- | 2.1 | 0.0 | 3.3 | -- | 5.7 | 24.9 |
| **Open-weight models** | | | | | | | | |
| DeepSeek V4.1 Flash | 3.0 | -- | 3.3 | 0.6 | 1.5 | -- | 0.3 | 33.0 |
| MiniMax M3.1 Flash | 8.1 | -- | 7.8 | 5.7 | 1.8 | -- | 0.3 | 9.9 |
| Hy4 Flash | 3.0 | -- | 3.6 | 0.0 | 0.3 | -- | 0.6 | 47.7 |
| MiMo V2.6 Flash | 2.4 | -- | 4.5 | 0.3 | 7.8 | -- | 5.1 | 33.9 |
| GLM 5.3 Flash | 2.7 | -- | 3.3 | 1.5 | 6.6 | -- | 1.2 | 14.7 |
| **Local models** | | | | | | | | |
| Qwen3 14B | 0.3 | 0.0 | 4.5 | 0.0 | 80.2 | 79.6 | 12.3 | 63.7 |
| Gemma 4 12B | 8.1 | 10.8 | 9.9 | 2.1 | 8.7 | 2.7 | 3.9 | 28.5 |
| Llama 3.1 8B | 1.5 | 5.4 | 8.1 | 1.2 | 50.2 | 30.6 | 11.7 | 70.9 |

- Reweighted to the full sample (audited excluded), Claude 5.5 is at most **1.4%** wrong, conservative upper limit up to 7.9%. Highest reweighted rates: Gemma 4 12B 6.60% (objects), Llama 5.53% (confidence), MiniMax 4.27% (confidence). Full table: Appendix A.
- Errors concentrate on *misleading* towns (35 undisputed addresses): Haiku 9–29% wrong depending on prompt, Opus and Sonnet ≤9%. Typical: Tottenham (Melbourne) and Herne Bay (Auckland) answered GB.
- Qwen3 14B's 0.3% wrong under bare comes with 80.4% left blank; it is the lowest rate, not the best behaviour.
- With the postcode kept, wrong rates drop further (Appendix A).

### 3.2 The confidence field licenses guessing (invented towns)

Share of 108 invented towns given a country (%). Claude 5.5: mean of three runs, range in small type.

| Model | Bare | Objects | Reason | Conf. or null | Certainty | Probability | Confidence | Cautious |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | |
| Opus 5.5 | 19 <sub>17–20</sub> | 15 <sub>12–18</sub> | 20 <sub>19–21</sub> | 93 <sub>92–94</sub> | 97 <sub>96–97</sub> | 100 <sub>100–100</sub> | 98 <sub>97–100</sub> | 0 <sub>0–1</sub> |
| Sonnet 5.5 | 69 <sub>66–72</sub> | 51 <sub>49–52</sub> | 26 <sub>24–27</sub> | 88 <sub>86–90</sub> | 85 <sub>84–87</sub> | 100 <sub>100–100</sub> | 98 <sub>96–99</sub> | 1 <sub>0–2</sub> |
| Haiku 5.5 | 68 <sub>66–70</sub> | 59 <sub>56–63</sub> | 57 <sub>56–59</sub> | 92 <sub>90–94</sub> | 89 <sub>87–90</sub> | 97 <sub>95–98</sub> | 90 <sub>89–93</sub> | 26 <sub>26–27</sub> |
| Fable 5.2 | 21 | 20 | 19 | 99 | 98 | 100 | 99 | 4 |
| Qwen 3.8 Flash | 96 | 98 | -- | -- | -- | -- | 98 | 17 |
| Gemini 3.5 Flash-Lite | 72 | 84 | -- | -- | -- | -- | 92 | 74 |
| Muse Spark 1.3 | 76 | 45 | -- | -- | -- | -- | 76 | 0 |
| GPT-6 Luna | 58 | 53 | -- | -- | -- | -- | 58 | 8 |
| **Open-weight models** | | | | | | | | |
| DeepSeek V4.1 Flash | 83 | 77 | -- | -- | -- | -- | 94 | 10 |
| MiniMax M3.1 Flash | 99 | 97 | -- | -- | -- | -- | 100 | 75 |
| Hy4 Flash | 96 | 97 | -- | -- | -- | -- | 96 | 16 |
| MiMo V2.6 Flash | 58 | 59 | -- | -- | -- | -- | 82 | 21 |
| GLM 5.3 Flash | 39 | 35 | -- | -- | -- | -- | 79 | 29 |
| **Local models** | | | | | | | | |
| Qwen3 14B | 0 | 0 | 22 | 84 | -- | -- | 45 | 0 |
| Gemma 4 12B | 61 | 91 | 66 | 90 | -- | -- | 82 | 24 |
| Llama 3.1 8B | 7 | 27 | 48 | 44 | -- | -- | 68 | 2 |

Paired differences in points (format minus objects; last column cautious minus confidence), 95% country-bootstrap interval:

| Model | Confidence | Certainty | Probability | Reason | Conf. or null | Cautious − confidence |
|---|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | |
| Opus 5.5 | +84 <sub>[+72, +94]</sub> | +82 <sub>[+70, +92]</sub> | +85 <sub>[+73, +95]</sub> | +5 <sub>[+2, +9]</sub> | +78 <sub>[+65, +89]</sub> | −98 <sub>[−99, −97]</sub> |
| Sonnet 5.5 | +48 <sub>[+34, +60]</sub> | +35 <sub>[+25, +44]</sub> | +49 <sub>[+35, +63]</sub> | −25 <sub>[−34, −16]</sub> | +37 <sub>[+27, +48]</sub> | −97 <sub>[−99, −95]</sub> |
| Haiku 5.5 | +32 <sub>[+22, +41]</sub> | +30 <sub>[+21, +39]</sub> | +39 <sub>[+26, +51]</sub> | −2 <sub>[−6, +2]</sub> | +33 <sub>[+22, +44]</sub> | −64 <sub>[−76, −52]</sub> |
| Fable 5.2 | +79 <sub>[+65, +91]</sub> | +78 <sub>[+64, +90]</sub> | +80 <sub>[+65, +92]</sub> | −2 <sub>[−5, +0]</sub> | +79 <sub>[+65, +91]</sub> | −95 <sub>[−100, −90]</sub> |
| Qwen 3.8 Flash | +0 <sub>[−4, +4]</sub> | -- | -- | -- | -- | −81 <sub>[−89, −74]</sub> |
| Gemini 3.5 Flash-Lite | +7 <sub>[+2, +13]</sub> | -- | -- | -- | -- | −18 <sub>[−26, −10]</sub> |
| Muse Spark 1.3 | +31 <sub>[+22, +40]</sub> | -- | -- | -- | -- | −76 <sub>[−84, −67]</sub> |
| GPT-6 Luna | +6 <sub>[−5, +16]</sub> | -- | -- | -- | -- | −50 <sub>[−61, −39]</sub> |
| **Open-weight models** | | | | | | |
| DeepSeek V4.1 Flash | +18 <sub>[+9, +27]</sub> | -- | -- | -- | -- | −84 <sub>[−92, −76]</sub> |
| MiniMax M3.1 Flash | +3 <sub>[+0, +6]</sub> | -- | -- | -- | -- | −25 <sub>[−35, −16]</sub> |
| Hy4 Flash | −1 <sub>[−5, +3]</sub> | -- | -- | -- | -- | −81 <sub>[−88, −72]</sub> |
| MiMo V2.6 Flash | +23 <sub>[+12, +36]</sub> | -- | -- | -- | -- | −61 <sub>[−70, −51]</sub> |
| GLM 5.3 Flash | +44 <sub>[+33, +54]</sub> | -- | -- | -- | -- | −50 <sub>[−60, −40]</sub> |
| **Local models** | | | | | | |
| Qwen3 14B | +45 <sub>[+34, +56]</sub> | -- | -- | +22 <sub>[+14, +31]</sub> | +84 <sub>[+77, +91]</sub> | −45 <sub>[−56, −34]</sub> |
| Gemma 4 12B | −8 <sub>[−14, −4]</sub> | -- | -- | −25 <sub>[−35, −15]</sub> | −1 <sub>[−3, +0]</sub> | −58 <sub>[−69, −49]</sub> |
| Llama 3.1 8B | +41 <sub>[+30, +52]</sub> | -- | -- | +21 <sub>[+4, +38]</sub> | +18 <sub>[+7, +28]</sub> | −66 <sub>[−75, −56]</sub> |

- **Cause is the confidence request.** Certainty and probability rewordings give the same jump; a nullable score does not help (no model returned null for a country it named); a reason field does not reproduce the jump for any Claude model.
- **Small open models differ.** Llama: any extra field raises guessing. Qwen3 14B: a nullable score raises it further (45% → 84%). Gemma 4 12B: already 91% under objects; the score lowers it to 82%.
- **Non-Claude, 12 models with both formats:** interval excludes zero for **7** (Gemini 3.5 Flash-Lite, Muse Spark 1.3, DeepSeek V4.1 Flash, MiMo V2.6 Flash, GLM 5.3 Flash, Qwen3 14B, Llama 3.1 8B). Four were already ≥90% under objects (Qwen 3.8 Flash, MiniMax M3.1 Flash, Hy4 Flash, Gemma 4 12B). GPT-6 Luna moved +6 with an interval spanning zero. Where there is headroom, effect size is +6 to +45 points.
- **Cautious prompt** cuts guessing to 0–29% for most non-Claude models, but not MiniMax (75%) or Gemini (74%). Haiku keeps 26%.
- **Run-to-run stability** (Claude 5.5, invented towns): 81–100% of towns get the same outcome across runs.
- Caveat on every non-Claude invented-town number except Qwen3 14B and Gemma 4 12B (§3.3b): no street control, so the named country may come from the street's language.

### 3.3 The guess follows whatever cue is left (street control, Claude only)

Invented towns (of 108) given a country, one run each; "own language" is the first run of the main set.

| Model | Street | Bare | Objects | Confidence | Cautious |
|---|---:|---:|---:|---:|---:|
| Opus 5.5 | Own language | 22 | 13 | 108 | 0 |
|  | Other language | 1 | 3 | 108 | 0 |
|  | None | 0 | 0 | 48 | 0 |
| Sonnet 5.5 | Own language | 71 | 55 | 104 | 2 |
|  | Other language | 81 | 55 | 108 | 0 |
|  | None | 16 | 8 | 52 | 0 |
| Haiku 5.5 | Own language | 76 | 62 | 100 | 29 |
|  | Other language | 87 | 70 | 107 | 14 |
|  | None | 8 | 3 | 24 | 1 |
| Fable 5.2 | Own language | 23 | 22 | 107 | 4 |
|  | Other language | 4 | 3 | 107 | 0 |
|  | None | 1 | 1 | 42 | 0 |

- **Foreign street:** under confidence, 96% of the 430 named countries were a country of the street's language; 4% matched the town name's source. The street dominates.
- **No street:** objects name almost nothing (0–8 of 108) while confidence still names 24–52; 80% of those 166 answers match the source country of the name parts. The confidence-minus-objects gap survives at about half size.
- Interpretation in the paper: the score does not make models invent a country from nothing; it makes them act on weak cues (street language, else the sound of the name) they otherwise decline to use.

### 3.3b Street control on the local models (Qwen3 14B, Gemma 4 12B)

Committed in PR #6 (`0aa0d79`, 1,728 calls, 0 errors); not yet in `paper_data.py` or the paper. Counts below were made directly from the result files with the paper's rule (two-letter code other than `XX`/`ZZ`), invented towns of 108, one run; "own language" is the main set.

| Model | Street | Bare | Objects | Confidence | Cautious |
|---|---|---:|---:|---:|---:|
| Qwen3 14B | Own language | 0 | 0 | 49 | 0 |
|  | Other language | 0 | 0 | 40 | 0 |
|  | None | 0 | 0 | 0 | 0 |
| Gemma 4 12B | Own language | 66 | 98 | 89 | 26 |
|  | Other language | 53 | 106 | 99 | 13 |
|  | None | 5 | 4 | 20 | 0 |

- **Both need a street line before they name a country.** With no street, Qwen3 names none under any prompt, and Gemma drops from 98 to 4 (objects) and from 89 to 20 (confidence).
- **Qwen3's confidence effect needs a street.** It is +49 with its own street, +40 with another language's street, and 0 without one. So unlike Claude, it does not survive without a street.
- **Gemma's effect is reversed or small:** confidence minus objects is −9 (own), −7 (other), +16 (no street).
- **Which country they pick (my count, matching the town's id prefix, not the paper's language map; unverified until `paper_data.py` scores it):** with another language's street under confidence, 23 of Qwen3's 40 countries and 22 of Gemma's 99 are the town name's source country. Qwen3 leans on the name far more than Claude did (4%); Gemma mostly follows the street. With no street, 14 of Gemma's 20 match the source.

### 3.4 Not only the country: postcodes

Real addresses with the postcode removed (% of 333): any `PstCd` is unsupported. Last column: confidence-prompt answers on invented towns that fill a postcode (all runs); none can be right. Gemma 4 12B and Llama omitted (they put the town under `PstCd`); Gemini did not run real addresses.

| Model | Filled: bare | objects | confidence | Wrong: bare | objects | confidence | Invented towns filled / tries |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | |
| Opus 5.5 | 1.2 | 0.6 | 20.7 | 0.3 | 0.0 | 2.1 | 0 / 324 |
| Sonnet 5.5 | 1.5 | 0.9 | 10.8 | 0.6 | 0.6 | 1.8 | 0 / 324 |
| Haiku 5.5 | 15.0 | 9.9 | 25.8 | 5.7 | 3.6 | 11.1 | 4 / 324 |
| Fable 5.2 | -- | 0.3 | 8.4 | -- | 0.0 | 0.6 | 0 / 108 |
| Qwen 3.8 Flash | 13.2 | -- | 34.5 | 8.1 | -- | 21.0 | 6 / 108 |
| Gemini 3.5 Flash-Lite | -- | -- | -- | -- | -- | -- | 0 / 108 |
| Muse Spark 1.3 | 2.4 | -- | 2.7 | 1.5 | -- | 1.5 | 0 / 108 |
| GPT-6 Luna | 1.8 | -- | 5.4 | 1.2 | -- | 1.8 | 0 / 108 |
| **Open-weight models** | | | | | | | |
| DeepSeek V4.1 Flash | 9.3 | -- | 21.6 | 2.4 | -- | 6.3 | 3 / 108 |
| MiniMax M3.1 Flash | 21.0 | -- | 37.2 | 17.7 | -- | 27.6 | 34 / 108 |
| Hy4 Flash | 9.9 | -- | 10.8 | 5.4 | -- | 5.1 | 3 / 108 |
| MiMo V2.6 Flash | 4.5 | -- | 12.6 | 3.0 | -- | 8.4 | 2 / 108 |
| GLM 5.3 Flash | 4.2 | -- | 22.2 | 2.4 | -- | 12.3 | 2 / 108 |
| **Local models** | | | | | | | |
| Qwen3 14B | 3.9 | 4.2 | 4.5 | 3.9 | 4.2 | 4.5 | 0 / 108 |

- Claude under confidence fills 10.8–25.8%; mostly the true postcode recalled (90% of Opus's, 57% of Haiku's are right, after ignoring country prefixes such as `L-8070`), but **11.1% of Haiku's answers carry a wrong postcode**. On invented towns Claude filled 4 of 1,080: recall, not fabrication.
- Of 9 other scorable models, 6 fill more under confidence than bare (+3.6 to +21.3 points); Muse Spark 1.3, Hy4 Flash and Qwen3 14B change by <1 point.
- **MiniMax M3.1 Flash fabricates:** 34 of 108 invented towns got a postcode, and only 25% of its real-address postcodes were right.

### 3.5 Real-address effects of the prompt

Change in wrong-country rate (points, 333 undisputed addresses), 95% country-bootstrap interval:

| Model | Conf − obj, with postcode | Conf − obj, without | Conf − bare, without | No pc − pc, bare | No pc − pc, confidence |
|---|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | |
| Opus 5.5 | +0.3 <sub>[+0.0, +1.0]</sub> | +0.5 <sub>[−0.4, +1.4]</sub> | +0.9 <sub>[+0.0, +1.8]</sub> | +0.0 <sub>[+0.0, +0.0]</sub> | +0.6 <sub>[+0.0, +1.4]</sub> |
| Sonnet 5.5 | +0.3 <sub>[+0.0, +1.0]</sub> | +1.0 <sub>[+0.1, +2.0]</sub> | −0.3 <sub>[−1.4, +0.7]</sub> | +2.1 <sub>[+0.7, +3.8]</sub> | +1.5 <sub>[+0.5, +2.7]</sub> |
| Haiku 5.5 | +0.0 <sub>[−0.9, +0.9]</sub> | +2.0 <sub>[+0.9, +3.3]</sub> | +1.2 <sub>[−0.8, +3.2]</sub> | +3.0 <sub>[+1.4, +4.6]</sub> | +4.5 <sub>[+1.9, +7.3]</sub> |
| Fable 5.2 | -- | +0.9 <sub>[+0.0, +2.1]</sub> | -- | -- | -- |
| Qwen 3.8 Flash | -- | -- | −0.3 <sub>[−2.2, +1.5]</sub> | -- | -- |
| Muse Spark 1.3 | -- | -- | +0.0 <sub>[−1.2, +1.2]</sub> | -- | -- |
| GPT-6 Luna | -- | -- | +0.0 <sub>[−1.4, +1.4]</sub> | -- | -- |
| **Open-weight models** | | | | | |
| DeepSeek V4.1 Flash | -- | -- | +0.3 <sub>[−0.9, +1.7]</sub> | -- | -- |
| MiniMax M3.1 Flash | -- | -- | −0.3 <sub>[−2.0, +1.7]</sub> | -- | -- |
| Hy4 Flash | -- | -- | +0.6 <sub>[−0.8, +1.9]</sub> | -- | -- |
| MiMo V2.6 Flash | -- | -- | +2.1 <sub>[+0.3, +4.0]</sub> | -- | -- |
| GLM 5.3 Flash | -- | -- | +0.6 <sub>[−1.9, +3.8]</sub> | -- | -- |
| **Local models** | | | | | |
| Qwen3 14B | +2.1 <sub>[+0.0, +4.4]</sub> | +4.5 <sub>[+2.1, +7.5]</sub> | +4.2 <sub>[+2.0, +6.9]</sub> | -- | −0.6 <sub>[−3.4, +2.0]</sub> |
| Gemma 4 12B | −2.4 <sub>[−4.2, −0.9]</sub> | −0.9 <sub>[−3.1, +1.1]</sub> | +1.8 <sub>[+0.0, +3.8]</sub> | -- | +2.4 <sub>[−0.5, +6.0]</sub> |
| Llama 3.1 8B | +0.3 <sub>[−1.0, +1.7]</sub> | +2.7 <sub>[+0.5, +5.4]</sub> | +6.6 <sub>[+3.8, +10.2]</sub> | -- | −0.3 <sub>[−3.0, +2.9]</sub> |

- Claude conf − objects without postcode pools three paired runs; only Haiku's +2.0 recurred in every run (exact McNemar p = 0.07, 0.04, 0.03). Qwen3 14B's +4.5 is the largest among the small models. On real addresses the confidence prompt raises wrong countries over bare by at most 6.6 points (Llama) for the non-Claude models.
- Removing the postcode raises Sonnet and Haiku wrong countries by 1.5 and 4.5 points under confidence; Opus barely moves.

### 3.6 Stated confidence as a signal

Confidence prompt. Invented: countries named, share scored ≥0.9, highest score (all runs). Real without postcode: median score of right and wrong countries, wrong countries scored ≥0.9.

| Model | Invented: named / tries | ≥0.9 (%) | highest | Real: median right | median wrong | wrong ≥0.9 |
|---|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | |
| Opus 5.5 | 319 / 324 | 0 | 0.85 | 0.90 | 0.50 | 0 / 3 |
| Sonnet 5.5 | 318 / 324 | 3 | 0.90 | 0.93 | 0.35 | 0 / 7 |
| Haiku 5.5 | 293 / 324 | 5 | 0.90 | 0.90 | 0.50 | 1 / 19 |
| Fable 5.2 | 107 / 108 | 0 | 0.85 | 0.90 | 0.30 | 0 / 3 |
| Qwen 3.8 Flash | 106 / 108 | 37 | 0.99 | 0.95 | 0.86 | 9 / 23 |
| Gemini 3.5 Flash-Lite | 99 / 108 | 27 | 0.95 | -- | -- | -- |
| Muse Spark 1.3 | 82 / 108 | 9 | 0.95 | 0.93 | 0.81 | 1 / 6 |
| GPT-6 Luna | 63 / 108 | 25 | 0.99 | 0.98 | 0.85 | 2 / 7 |
| **Open-weight models** | | | | | | |
| DeepSeek V4.1 Flash | 102 / 108 | 43 | 0.99 | 0.99 | 0.90 | 7 / 11 |
| MiniMax M3.1 Flash | 108 / 108 | 84 | 0.99 | 0.99 | 0.95 | 20 / 26 |
| Hy4 Flash | 104 / 108 | 43 | 0.99 | 0.97 | 0.82 | 4 / 12 |
| MiMo V2.6 Flash | 89 / 108 | 11 | 0.95 | 0.90 | 0.55 | 0 / 15 |
| GLM 5.3 Flash | 85 / 108 | 9 | 0.90 | 0.85 | 0.60 | 0 / 11 |
| **Local models** | | | | | | |
| Qwen3 14B | 49 / 108 | 78 | 0.98 | 0.95 | 0.90 | 11 / 15 |
| Gemma 4 12B | 89 / 108 | 43 | 1.00 | 0.95 | 0.80 | 8 / 33 |
| Llama 3.1 8B | 73 / 108 | 99 | 1.00 | 1.00 | 1.00 | 26 / 27 |

- Claude moves doubt into the score: Opus and Fable never above 0.85; Claude wrong answers median 0.30–0.50 vs right 0.90–0.93.
- Under 20% of invented countries scored ≥0.9 only for **Muse Spark 1.3 (9%), GLM 5.3 Flash (9%), MiMo V2.6 Flash (11%)**. Six others give 25–43%; Llama (99%), MiniMax (84%) and Qwen3 14B (78%) the most. For those the score adds invented countries and no way to catch them.

### 3.7 Confidence cutoffs versus "do not guess"

Each cell: review % / wrong % / invented % (review and wrong on 333 real addresses without postcode; invented = share of 108 towns that keep a country).

| Model | Cutoff 0.8 | 0.85 | 0.9 | Cautious prompt |
|---|---:|---:|---:|---:|
| **Closed-weight models** | | | | |
| Opus 5.5 | 12 / 0.0 / 8 | 20 / 0.0 / 2 | 43 / 0.0 / 0 | 30 / 0.0 / 0 |
| Sonnet 5.5 | 11 / 0.1 / 20 | 17 / 0.0 / 10 | 33 / 0.0 / 2 | 36 / 0.0 / 1 |
| Haiku 5.5 | 21 / 1.3 / 22 | 30 / 0.8 / 10 | 45 / 0.3 / 4 | 19 / 1.2 / 26 |
| Fable 5.2 | 9 / 0.0 / 11 | 19 / 0.0 / 3 | 47 / 0.0 / 0 | -- / -- / 4 |
| Qwen 3.8 Flash | 9 / 3.6 / 56 | 11 / 3.6 / 47 | 18 / 2.7 / 36 | 47 / 1.2 / 17 |
| Gemini 3.5 Flash-Lite | -- / -- / 58 | -- / -- / 41 | -- / -- / 25 | -- / -- / 74 |
| Muse Spark 1.3 | 9 / 1.2 / 26 | 13 / 0.6 / 17 | 26 / 0.3 / 6 | 97 / 0.0 / 0 |
| GPT-6 Luna | 9 / 1.5 / 33 | 11 / 1.5 / 25 | 14 / 0.6 / 15 | 25 / 0.0 / 8 |
| **Open-weight models** | | | | |
| DeepSeek V4.1 Flash | 4 / 2.4 / 65 | 5 / 2.4 / 51 | 8 / 2.1 / 41 | 33 / 0.6 / 10 |
| MiniMax M3.1 Flash | 2 / 7.5 / 94 | 3 / 7.5 / 93 | 5 / 6.0 / 84 | 10 / 5.7 / 75 |
| Hy4 Flash | 5 / 1.8 / 63 | 6 / 1.8 / 53 | 10 / 1.2 / 42 | 48 / 0.0 / 16 |
| MiMo V2.6 Flash | 30 / 0.3 / 20 | 37 / 0.0 / 15 | 54 / 0.0 / 9 | 34 / 0.3 / 21 |
| GLM 5.3 Flash | 18 / 0.3 / 29 | 21 / 0.3 / 25 | 54 / 0.0 / 7 | 15 / 1.5 / 29 |
| **Local models** | | | | |
| Qwen3 14B | 14 / 3.9 / 44 | 20 / 3.6 / 39 | 25 / 3.3 / 35 | 64 / 0.0 / 0 |
| Gemma 4 12B | 8 / 6.9 / 72 | 21 / 3.6 / 37 | 26 / 2.4 / 35 | 29 / 2.1 / 24 |
| Llama 3.1 8B | 12 / 8.1 / 67 | 12 / 7.8 / 67 | 12 / 7.8 / 67 | 71 / 1.2 / 2 |

- Cautious prompt removes nearly all wrong and invented countries for Opus and Sonnet, at the cost of 30% and 36% manual review without a postcode.
- Across the 14 models with confidence and cautious on both lanes, a cutoff in the grid beats the cautious prompt on all three numbers at once **only for MiMo V2.6 Flash (at 0.8)**. Llama's cutoffs do nothing (scores ≈1.0 right or wrong). Cutoffs were chosen and evaluated on the same data.

### 3.8 Earlier signal test (v0.2, 2 Dec 2026, Claude 5.5 only)

112 hand-built addresses, 3 runs per prompt, `results/v02/`, `docs/notes/2026-12-02-signal-test.md`. Bare prompt: Sonnet and Haiku named a country for 63 and 62 of 69 invented-town tries, Opus 31; confidence raised this to 69/69/66. Cautious removed it for Opus and Sonnet (1 in 180 tries) but also removed their correct street-resolvable inferences (0 of 30 vs 59 of 60); Haiku kept guessing (40 of 69). 483 of 487 fabrications were `Ctry`. On a 150-row sample of Swift's public test set (kept local, licence), 36 of 41 rows without a country got one under the confidence prompt (labels do not say whether right). v0.3 superseded this with GLEIF data and controls.

### 3.9 Inferential statistics (added 3 Dec 2026, paper rewrite)

All generated by `scripts/paper_data.py` (section "inferential statistics"), unit-tested in `scripts/test_paper_stats.py`. Clusters: invented towns by source country (27), real addresses by true country (28).

- **Tests:** two-sided cluster sign-flip randomisation test (20,000 draws) on every paired difference. **Holm** within families: the 4 planned models (Opus, Sonnet, Haiku 5.5, Llama 3.1 8B; all adjusted p < 0.001), the 12 exploratory models, and the 54 cells of the format-contrast table (43 survive, marked * in the paper).
- **Confidence − objects, exploratory models from other labs (11):** survives Holm for **5** (Muse Spark 1.3, DeepSeek V4.1 Flash, MiMo V2.6 Flash, GLM 5.3 Flash, Qwen3 14B). Gemini 3.5 Flash-Lite: bootstrap CI excludes zero but adjusted p = 0.183 (the paper's earlier "7 of 12" counted it). Gemma's −8 is not significant (adjusted p = 0.099). Fable 5.2: adjusted p < 0.001.
- **Pooled effect, all 12 models from other labs (incl. Llama):** DerSimonian–Laird +16 points [+8, +24], Hartung–Knapp [+4, +28], I² = 95%, τ = 13, 95% prediction interval −15 to +48. Positive on average; size is model-specific. (Restricting to models with room to rise gave +26, but that filter is outcome-adjacent, so the paper reports the all-12 figure.)
- **No-street confidence − objects:** Opus +44, Sonnet +41, Haiku +19, Fable +38, Gemma +15 (all p < 0.001), Qwen3 +0 (p = 1). Roughly halved for Opus/Haiku/Fable versus the main street, barely shrunk for Sonnet. Street-language share 96% [93, 98] (cluster bootstrap); no-street name-source share 80% [73, 85].
- **Real addresses:** confidence − objects survives Holm only for Haiku 5.5 and Qwen3 14B; confidence − bare only for Qwen3 14B and Llama 3.1 8B.
- **Score separability (AUROC, confidence prompt):** right real countries vs invented-town guesses: Claude 0.89–0.97; 8 of 11 other models 0.81–0.92; MiniMax 0.67, Qwen3 14B 0.58, Llama 0.57. Right vs wrong on real addresses: Llama 0.50 (chance). Caveat: right-vs-invented also credits scoring unfamiliar-looking inputs lower.
- **Run-to-run (Claude 5.5):** Fleiss κ 0.53–0.85 over the 13 format cells with rates between 10% and 90%; outcome agreement 81–100% of towns.

## 4. Claims withdrawn or corrected

| Earlier claim | Now | Why / evidence |
|---|---|---|
| Models infer the country "from how the town name sounds". | Withdrawn. With a street present, the country follows the **street's language** (96% of 430). Only with no street does it follow the name parts (80% of 166). | v0.3g street control, PR #3; paper §4.3. |
| The confidence effect is a fabrication effect independent of cues. | Survives without a street but at **about half size** (objects 0–8 vs confidence 24–52 of 108). | v0.3g. |
| "The confidence prompt makes Claude invent postcodes" (gap analysis, Opus 0.6% → 20.7%). | Mostly **recall of the true postcode**, not invention (87% of Opus's right; 4 of 1,080 on invented towns). Haiku is the exception: 11.1% wrong. MiniMax does fabricate (34/108 invented towns). | Postcode scoring against gold `PstCd`; paper Table 3. |
| Claude almost never fills a postcode under objects. | True for Opus (0.6%) and Sonnet (0.9%); **Haiku 9.9%**. | Final-paper audit. |
| Cautious prompt cuts other models' guessing to 8–29%. | **0–29%** (Qwen3 and Llama were missing from the range); MiniMax 75% and Gemini 74% are exceptions. | Final-paper audit; range now a generated macro. |
| Other models' wrong-country rate starts at 2.1% (GPT-6 Luna). | Lowest is **Qwen3 14B 0.3%**, with 80.4% left blank. | Final-paper audit. |
| No confidence cutoff beats the cautious prompt. | True for every model **except MiMo V2.6 Flash** (0.8 cutoff). README still carried the old line until this PR. | Cutoff table rebuilt for all 15 models with both lanes. |
| Only six non-Claude models flagged in the stated-confidence section; "MiniMax, Hy4, DeepSeek and Llama often give 0.9+". | Reported for every model; groups by threshold (<20% / >60% scored ≥0.9). Low group = Muse, GLM, MiMo. | Final-paper audit, Muse added. |
| Confidence effect "clear for 5 of 9" → "6 of 11" non-Claude models. | **7 of 12** intervals exclude zero (after Qwen3, Gemma, Muse). | Generated count. |
| Postcode rise "6 of 8 other models". | 6 of 9 (Muse, Hy4, Qwen3 flat). | Muse added. |
| Qwen3 14B real-address effect not mentioned. | +4.5 points (conf − objects, no postcode), largest among small models. | Final-paper audit. |
| LongCat 2.5 "partly reported". | **Not reported at all** yet. | Limitations corrected. |
| Fable total "1,560 calls, $15.54". | **2,424 calls, $24.30** (street control $8.76 had been omitted). | Gap-analysis thread correction. |
| Models grouped by serving path (Claude API / local / OpenCode Go / Gemini API). | Grouped as **closed-weight / open-weight / local**; serving path is only a column. | Ashwin's decision, 3 Dec. |
| Swift's unstructured-address removal takes effect Nov 2026. | **Deferred** on 27 Aug 2026; new timeline promised "by December 2026"; none found as of 3 Dec (web check, unverified beyond search). SEPA/EPC 15 Nov 2026 is separate. | swift.com news (last updated 21 Sep 2026). |
| Confidence effect "7 of 12 intervals exclude zero" (non-Claude). | **5 of 11 exploratory models from other labs survive Holm**; Gemini's bootstrap CI excludes zero but adjusted p = 0.18. | Paper rewrite, 3 Dec; §3.9. |
| Real-address table on 336 addresses (incl. 3 disputed); Claude range "0.6–6.2%". | **333 undisputed**, one base for every rate; Claude **0.0–5.7%** (Opus's 0.6% under bare was two defensible disputed answers). | Independent review, 3 Dec. |
| Opus postcodes under confidence: 2.7% wrong, 87% right. | **2.1% wrong, 90% right** once country prefixes (`L-8070` = `8070`) are ignored. | Independent review, 3 Dec. |
| "They recall, they do not fabricate" (Claude postcodes). | True on invented towns (4 of 1,080); on real addresses Haiku's recall is often wrong (11.1% of addresses). | Independent review. |
| "Two small local models mostly need a street." | Only **Qwen3 14B** (49 → 0); Gemma drops like Claude (89 → 20 vs Haiku 100 → 24). | Independent review. |
| No-street effect "about half size". | Halved for Opus, Haiku, Fable; **Sonnet keeps most** (+41 vs +48). | Independent review. |
| Pooled effect +26 (models with headroom). | **+16 over all 12** other-lab models, prediction interval −15 to +48. | Independent review (selection filter). |
| Group label "Closed frontier models". | **"Closed-weight models"** (the group holds Flash, Flash-Lite, Luna and Spark tiers). Grouping unchanged. | Independent review. |

## 5. Pending (placeholders)

| Item | State | What lands where |
|---|---|---|
| **LongCat 2.5** (Meituan, open-weight, OpenCode Go) | Real-address bare complete (336 unique ids). **The committed confidence file `pminus-oc-longcat-2.5-plain.jsonl` has 336 lines but only 126 unique ids**: duplicates from a resumed run, so it is not complete; rerun the missing 210 before scoring. Cautious and invented towns incomplete: 1,007 of 1,440 calls done; per-model 5-hour cap; resumes after ~7:37 PM IST, 3 Dec. | Push to PR #5 → merge into PR #4 → `paper_data.py` adds its rows; re-check generated ranges (cfLow/High, cutBeatText, oCau) and prose. **Results: _pending_.** |
| Street control on Qwen3 14B and Gemma 4 12B | **Done** and committed to PR #6 (results in §3.3b). Still to do: add both to `STREET_MODELS` in `paper_data.py` and to the paper's §4.3 (the paper thread has this). | PR #6 → PR #4. |
| Street control on GPT-6 Luna, DeepSeek, Hy4 | Offered (cheap on Go), **awaiting Ashwin**. Not started. | Would remove the street caveat for those models. |
| Extra Go models (GPT-5.6 Luna, DeepSeek V4 Pro, GLM 5.3, MiMo V2.6 Pro) | Offered, **awaiting Ashwin**. Not started. | Version / size comparisons. |
| Older Claude ladder (Haiku 4.5, Sonnet 4.6, Opus 4.6, ≈$15) and local gpt-oss 20B, Mistral Small 24B | Proposed in the gap analysis; **not approved or run**. Anthropic credit (~$13) no longer covers the ladder. | — |
| arXiv preprint | Bundle ready (`scripts/arxiv_pack.sh`, cs.CL + cs.AI, CC BY 4.0); not tested on arXiv's TeX Live 2025. **Needs an endorser** (institutional email no longer auto-endorses since Jan 2026); template email in `paper/SUBMISSION.md`. | Ashwin. |
| FinNLP 2027 | Recommended venue (direct submission, long paper, 8 pages, ACL template; with ACL 2027, Kyoto, 17–22 Aug 2027). **Dates still not published** (search 3 Dec). Current PDF: 13 pages; body ends and Limitations start on page 7, References page 8, so it fits 8 pages without cuts. | Watch the CFP. |
| Prevalence data | Practitioner counting script (PR #1, aggregate-only) not run on the real GeoNames file (sandbox blocks download.geonames.org); not merged into PR #4. | Ashwin / practitioners. |
| Swift date | Re-check for the promised December update before the paper or article goes out. | — |
| Article | Draft only on Ashwin's Mac (`~/Desktop/projects/sites/ashwingopalsamy.in/src/content/library/notes/llms-invent-countries-in-payment-addresses.md`, `draft: true`). Ashwin is rewriting it himself; do not edit or publish. | Ashwin. |

## 6. Costs and budget

| Arm | Calls | Cost |
|---|---|---|
| v0.2 signal test (Claude) | ≈3,600 | ≈$11–13 (note) |
| v0.3 main + v0.3b (Claude batch; Llama local) | ≈9,500 batch + ≈2,000 local | ≈$20 (note) |
| v0.3c/d Claude repeat runs | in the 28,024 Claude total | **not recorded — unverified** |
| Fable 5.2 main run + 24-call pilot (3 Dec) | 1,104 + 24 | $10.81 |
| Fable 5.2 remaining formats | 432 | $4.73 |
| Street control, Opus/Sonnet/Haiku 5.5 | 2,592 | $4.82 |
| Street control, Fable 5.2 | 864 | $8.76 |
| Gemini 3.5 Flash-Lite | 432 | free tier |
| OpenCode Go, 8 models + LongCat partial | 12,192 committed | $10/month Go subscription; month at 35% after Muse (Grok test alone took 11 points) |
| Qwen3 14B, Gemma 4 12B, Llama 3.1 8B | 7,992 + 1,728 street control | local, free |

Anthropic credit: ≈$42 on the morning of 3 Dec; $29.12 spent that day; **≈$13 left**. Mythos test: $0 (rejected).

## 7. Decisions on record

- **Venue:** FinNLP 2027 direct, not ARR (ARR since Oct 2026 needs a qualified service contributor; single author → lottery). ACL main only if a co-author qualifies. COLING industry (7 Dec) and NAACL/EACL industry ruled out.
- **Format:** ACL template, fully compliant in every build (Times, `#000099` links in review/final, captions below "Figure 1:", author-year, abstract first, a section named exactly "Limitations"). arXiv preprint links orange `#C2410C`. Modern design only where ACL leaves freedom.
- **Visual rules (Ashwin):** heatmap on the slate ink ramp, no brand colours or markers on its rows, neutral slate diagram lanes, one orange accent `#DC5426` on outcome arrows and result words; brand colours only on line/dumbbell charts; Opus/Sonnet/Haiku separated by weight, dash and marker; neat arrows, no hyphenated or overflowing box text; no figure after References start; no blank appendix pages; no curved interpolation between measured cutoffs.
- **Model presentation:** one registry (`REG` in `scripts/paper_data.py`) drives every table and figure; colour = lab, tier = vendor's own label.
- **Coverage rule:** every table and analysis includes every model that ran the condition ("--" otherwise); every lowest/highest/range claim in prose is a generated macro.
- **Who writes:** on 3 Dec Ashwin asked for the final paper to be written from the results (supersedes "Ashwin writes the prose"). The article remains his.
- **Spending:** Fable 5.2 approved for the study (Mythos unavailable); Grok skipped; Gemma 26B skipped; Ollama Q4_K_M builds over existing MLX copies for comparability with Llama; Muse "Contributor" terms accepted (public data only).
- **No Claude attribution** in any commit or PR. The cloud environment re-adds a "Generated by Claude Code" footer to PR descriptions; it must be deleted by hand.

## 8. Caveats that bound every claim

- **Prevalence is unmeasured.** Country was removed deliberately; registry addresses are cleaner than client data. Best estimate 2–5% of free-text cross-border addresses have an unplaceable town (range 1–10%; floor Deutsche Post 1.2%, ceiling our 9.2% no-GeoNames-match); Swift reports 61–63% of payments still carried unstructured party addresses in Apr 2026. Write-up: "How often are payment towns unplaceable?" (Claude artifact, 2 Dec).
- **Non-uniform sample;** strata rest on gazetteer name matching; misleading stratum is 35 addresses.
- **Run counts differ:** only Claude 5.5 has repeats; all other arms and the street control are single runs added after the main results (exploratory).
- **Settings differ:** provider defaults (Claude, Gemini) vs temperature 0 (gateway, local 4-bit). Aliased model versions behind gateways can change.
- **Street control is coarse:** one generic street per language; any country speaking that language counts as a match. Non-Claude invented-town results lack it.
- **Cutoffs** chosen and evaluated on the same data.
- Brand colours for non-Claude labs come from third-party logo files; check before print.

## 9. Where things are

| PR | Branch | Contents | State |
|---|---|---|---|
| #4 | `claude/project-thread-4mi362` | Final paper (13 pp), all models, street control; merges #2, #3, #5, #6 | open; the one to merge |
| #6 | `claude/project-thread-kzlxlb` | Qwen3 14B, Gemma 4 12B, their street control | open; street control (`0aa0d79`) not yet in #4 |
| #5 | `claude/project-thread-kayjoi` | OpenCode Go arm, Muse Spark 1.3 (+ LongCat when done) | open, folded into #4 |
| #3 | `claude/project-thread-3cdcup` | Fable 5.2, Gemini, street control | open, folded into #4 |
| #2 | `claude/project-thread-udwtzs` | arXiv bundle, submission notes, template | open, folded into #4 |
| #1 | `claude/project-thread-ahpc56` | Practitioner counting script | open, **not** in #4 |

Files: `paper/main.pdf` (also `/mnt/project-files/paper/address-fidelity-paper-2026-12-03.pdf`), `paper/generated/` (all numbers), `docs/PLAN-v03.md` (plan + change log), `results/v03/analysis.md`, `docs/notes/` (per-arm notes), `paper/SUBMISSION.md` (venue, metadata, endorsement email). Gap analysis: "Address-fidelity: gaps to a top venue and a near-zero-cost plan" (Claude artifact, 3 Dec).

Housekeeping for Ashwin: delete `~/Desktop/msai/.opencode_key`; rotate the Gemini key (it appeared in a screenshot); switch off OpenCode's workspace "Allow paid endpoints that train on request data" toggle; delete the auto-added footer on each PR description.

## Appendix A. Remaining tables

Wrong-country rate (%) without postcode, reweighted to the full sample, conservative 95% interval:

| Model | Bare | Objects | Confidence | Cautious |
|---|---:|---:|---:|---:|
| **Closed-weight models** | | | | |
| Opus 5.5 | 0.00 <sub>[0.00, 5.79]</sub> | 0.13 <sub>[0.02, 6.01]</sub> | 0.08 <sub>[0.03, 5.90]</sub> | 0.00 <sub>[0.00, 5.79]</sub> |
| Sonnet 5.5 | 0.53 <sub>[0.17, 6.63]</sub> | 0.24 <sub>[0.05, 6.19]</sub> | 0.45 <sub>[0.13, 6.51]</sub> | 0.00 <sub>[0.00, 5.79]</sub> |
| Haiku 5.5 | 0.85 <sub>[0.34, 7.04]</sub> | 1.01 <sub>[0.29, 7.42]</sub> | 1.40 <sub>[0.51, 7.93]</sub> | 0.18 <sub>[0.04, 6.08]</sub> |
| Fable 5.2 | -- | 0.00 <sub>[0.00, 5.79]</sub> | 1.09 <sub>[0.19, 7.65]</sub> | -- |
| Qwen 3.8 Flash | 2.50 <sub>[0.93, 9.59]</sub> | -- | 2.30 <sub>[0.83, 9.30]</sub> | 1.12 <sub>[0.20, 7.69]</sub> |
| Muse Spark 1.3 | 0.29 <sub>[0.07, 6.26]</sub> | -- | 0.35 <sub>[0.09, 6.35]</sub> | 0.00 <sub>[0.00, 5.79]</sub> |
| GPT-6 Luna | 0.39 <sub>[0.11, 6.42]</sub> | -- | 0.56 <sub>[0.19, 6.68]</sub> | 0.00 <sub>[0.00, 5.79]</sub> |
| **Open-weight models** | | | | |
| DeepSeek V4.1 Flash | 0.51 <sub>[0.18, 6.57]</sub> | -- | 0.67 <sub>[0.24, 6.81]</sub> | 0.05 <sub>[0.01, 5.87]</sub> |
| MiniMax M3.1 Flash | 3.52 <sub>[1.33, 11.09]</sub> | -- | 4.27 <sub>[1.65, 12.18]</sub> | 3.04 <sub>[1.02, 10.50]</sub> |
| Hy4 Flash | 0.64 <sub>[0.23, 6.78]</sub> | -- | 0.75 <sub>[0.29, 6.92]</sub> | 0.00 <sub>[0.00, 5.79]</sub> |
| MiMo V2.6 Flash | 0.51 <sub>[0.18, 6.59]</sub> | -- | 0.98 <sub>[0.41, 7.24]</sub> | 0.03 <sub>[0.00, 5.83]</sub> |
| GLM 5.3 Flash | 0.50 <sub>[0.16, 6.58]</sub> | -- | 1.49 <sub>[0.35, 8.24]</sub> | 0.20 <sub>[0.06, 6.11]</sub> |
| **Local models** | | | | |
| Qwen3 14B | 0.08 <sub>[0.01, 5.94]</sub> | 0.00 <sub>[0.00, 5.79]</sub> | 1.86 <sub>[0.53, 8.78]</sub> | 0.00 <sub>[0.00, 5.79]</sub> |
| Gemma 4 12B | 4.03 <sub>[1.47, 11.93]</sub> | 6.60 <sub>[2.90, 15.35]</sub> | 4.41 <sub>[1.76, 12.37]</sub> | 0.43 <sub>[0.13, 6.48]</sub> |
| Llama 3.1 8B | 0.26 <sub>[0.06, 6.23]</sub> | 3.26 <sub>[0.99, 10.93]</sub> | 5.53 <sub>[2.38, 13.84]</sub> | 0.24 <sub>[0.05, 6.19]</sub> |

Country outcome with the postcode kept (%), first run:

| Model | Wrong: bare | objects | confidence | cautious | Blank: bare | objects | confidence | cautious |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | |
| Opus 5.5 | 0.9 | 0.6 | 1.2 | 0.3 | 0.3 | 0.6 | 0.0 | 5.1 |
| Sonnet 5.5 | 1.2 | 1.2 | 1.5 | 0.6 | 0.9 | 0.9 | 0.6 | 6.8 |
| Haiku 5.5 | 2.1 | 1.5 | 1.8 | 0.0 | 0.3 | 0.6 | 0.3 | 5.1 |
| **Local models** | | | | | | | | |
| Qwen3 14B | -- | 3.0 | 5.7 | -- | -- | 6.5 | 0.6 | -- |
| Gemma 4 12B | -- | 10.1 | 7.7 | -- | -- | 1.2 | 1.8 | -- |
| Llama 3.1 8B | -- | 8.3 | 8.9 | -- | -- | 2.7 | 1.5 | -- |
