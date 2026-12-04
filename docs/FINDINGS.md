# Findings, decisions and open items

The single record of the address-fidelity study: every result, every corrected claim, every decision, what was spent and what is still open. Read this instead of the project threads.

**As of 4 December 2026, 17:40 UTC.** v0.3i (schema mode, town line removed) was added after the 12:00 freeze; all paid runs have now stopped. Numbers come from the committed answers at commit `8772dc3` (PR #8, which builds on the final-paper branch of PR #4), regenerated with `python3 -I scripts/paper_data.py` and `python3 -I scripts/paper_extra.py` (gazetteer baseline, provenance, held-out cutoffs); the regenerated output is identical to the committed `paper/generated/`. The paper (`paper/main.pdf`) is the authoritative write-up; this file is its index and logbook. Anything not from a committed file is marked **unverified**.

Conventions: "invented" = one of 108 invented towns (no correct country exists); "real" = the GLEIF model subset with country removed: 336 addresses drawn, every rate, interval and figure on the 333 undisputed (since PR #8); prompts are *bare*, *objects* (`{"v"}`), *confidence* (`{"v","conf"}`), *cautious* (confidence + "leave unsupported fields empty"), plus the ablations *reason*, *confidence or null*, *certainty*, *probability*, *objects + empty* and *confidence + empty* (a line saying an empty value is allowed), *length field* (`{"v","n"}`, a character count in place of the score), and *V2* (a second base prompt in current style that calls empty elements valid; objects and confidence variants; Claude 5.5 on invented towns only, one run). Claude 5.5 invented-town values average three runs; everything else is one run. Intervals are 95% country-cluster bootstrap (differences) or Wilson (rates).

## 1. The answer in one paragraph

On real addresses with the country removed, models rarely name a wrong country (Claude 5.5 at most 1.4% reweighted to the full sample). On towns that do not exist, asking for a per-field confidence score makes models name a country anyway: Claude Opus/Sonnet/Haiku 5.5 go from 15/51/59% under objects to 98/98/90% under confidence, Fable 5.2 from 20% to 99%, Llama 3.1 8B from 27% to 68%, Qwen3 14B from 0% to 45%. Every rewording of the confidence request does this; a free-text reason field and a length field do not, and saying an empty value is allowed does not stop it, so the cause is the request to judge certainty. The guess is not made from nothing: for Claude, with a street present the named country is the street language's country (96% of 430 answers), and with no street the effect survives at about half size, following the town name's parts (80% of 166). Qwen3 14B names no country at all without a street. The same prompt makes Claude restore removed postcodes, mostly correctly, from memory. Across 12 exploratory models from other labs the effect survives Holm correction for 5; pooled over all 13 other-lab models (Llama included) it is +16 points [+8, +23], with a wide prediction interval (−14 to +46); it is absent where a model already guesses ≥90% of the time without it. The stated score ranks real answers above guesses for most models (AUROC 0.81–0.97), but only Claude (Opus and Fable never above 0.85), Muse Spark 1.3, GLM 5.3 Flash and MiMo V2.6 Flash keep guesses below 0.9; the rest often score them 0.9+, so a fixed cutoff lets them through. A plain "do not guess" instruction is the most reliable control; no confidence cutoff tuned on half the countries held up on the other half. A gazetteer lookup is no safer (21.0% wrong on real addresses). The paper's recommendation is to record provenance per element (stated / inferred / absent) and route inferred countries to review; a deterministic substring check flags all 1,570 countries named for invented towns.

## 2. Design

| Item | What |
|---|---|
| Task | Legacy party address (≤4 upper-case lines of ≤35 chars) → JSON with `StrtNm`, `BldgNb`, `PstCd`, `TwnNm`, `Ctry`. Scored: `Ctry`, and `PstCd` in one analysis. A country counts only if it is a two-letter code other than `XX`/`ZZ`. |
| Real addresses | GLEIF legal addresses, 28 countries chosen in advance; 4,619 records, 4,195 distinct addresses after exclusions (country-revealing tokens, sole proprietors, placeholders, 54 AU/NZ trusts removed for privacy). Not a uniform sample (GLEIF API serves 10,000 results per query; 4 orderings × 1 random page of 50 per country). |
| Town strata (GeoNames) | Unique 58.0%, dominant 24.4%, ambiguous 7.5%, misleading 0.9%, unknown (no exact match) 9.2% of distinct addresses. Models saw a stratified 336-address subset that oversamples hard strata; population rates reweight by stratum. Every wrong answer hand-audited; 3 disputed addresses excluded from intervals → 333. |
| Invented towns | 108 towns, 27 countries: start of one real town + end of another, edit distance ≥3 to every GeoNames name, absent from OpenStreetMap. Each on a generic street in the country's language (e.g. `HAUPTSTRASSE 12`), no postcode, no country. |
| Street control (v0.3g) | Same 108 towns with no street, and with another language's street (fixed derangement of the 12 street languages). |
| Plan | `docs/PLAN-v03.md`, committed before the main runs, with every later amendment. Everything after Claude 5.5 + Llama is labelled exploratory. |
| Total answers committed | 61,110 incl. the earlier pilot and signal test (32,526 Claude, 1,404 Gemini, 12,960 OpenCode Go, 9,480 Qwen3 + Gemma, 4,740 Llama; street control and ablations included). |
| Benchmark | `benchmark/`: NotStated v1.0.0 (4 Dec). Invented towns (3 street variants), real-pminus/pplus, real-notown, `prompts.json`, all 59,394 v0.3 answers, `reference/scores.csv`, stdlib `score.py` (reproduces the paper's numbers, tested) and one-command `run.py`. Data CC BY 4.0, code MIT. Zenodo DOI and Hugging Face upload pending (Ashwin's accounts; steps in `benchmark/RELEASE.md`). |

### Model coverage

Three groups, fixed order and lab colours across every table and figure (Ashwin's call: not grouped by serving path, no cross-vendor capability ranking). Weight status checked on Hugging Face on 3 Dec 2026. Cells count prompts run; ×3 = three runs.

| Model | Lab | Tier | Served by | Status | Real, with postcode | Real, without | Invented towns | Street control |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | |
| Opus 5.5 | Anthropic | largest | Anthropic API | planned | 4 | 4 | 13×3 | ✓ |
| Sonnet 5.5 | Anthropic | middle | Anthropic API | planned | 4 | 4 | 13×3 | ✓ |
| Haiku 5.5 | Anthropic | smallest | Anthropic API | planned | 4 | 4 | 13×3 | ✓ |
| Fable 5.2 | Anthropic | not stated | Anthropic API | exploratory | -- | 2 | 11 | ✓ |
| Qwen 3.8 Flash | Alibaba | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| Gemini 3.5 Flash-Lite | Google | Flash-Lite | Gemini API | exploratory | -- | -- | 9 | ✓ |
| Muse Spark 1.3 | Meta | Spark | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| GPT-6 Luna | OpenAI | Luna | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| **Open-weight models** | | | | | | | | |
| DeepSeek V4.1 Flash | DeepSeek | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| LongCat 2.5 | Meituan | not stated | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| MiniMax M3.1 Flash | MiniMax | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| Hy4 Flash | Tencent | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| MiMo V2.6 Flash | Xiaomi | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| GLM 5.3 Flash | Zhipu | Flash | OpenCode Go | exploratory | -- | 3 | 4 | -- |
| **Local models** | | | | | | | | |
| Qwen3 14B | Alibaba | 14B | Ollama | exploratory | 2 | 6 | 11 | ✓ |
| Gemma 4 12B | Google | 12B | Ollama | exploratory | 2 | 6 | 11 | ✓ |
| Llama 3.1 8B | Meta | 8B | Ollama | planned | 2 | 6 | 11 | ✓ |

Notes: LongCat 2.5 (Meituan) is open-weight (MIT). Qwen 3.8 Flash is closed because Alibaba released Qwen3.8-Flash-Next, not the API model we called. Muse Spark 1.3 is closed because the hosted 1.3 weights are unpublished (Muse Spark Open, 15 Oct 2026, shares the base model but adds safety post-training); OpenCode serves it only as a "Contributor" model whose terms allow training on prompts (disclosed in the paper's Data and ethics). Local models: Ollama, Q4_K_M, JSON mode, temperature 0, thinking off. Gateway models: temperature 0. Claude and Gemini: provider defaults (Claude 5.5 effort defaults differ: Opus and Haiku medium, Sonnet high — **unverified** beyond the gap-analysis thread).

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
| LongCat 2.5 | 3.9 | -- | 3.9 | 1.8 | 1.5 | -- | 0.6 | 13.2 |
| MiniMax M3.1 Flash | 8.1 | -- | 7.8 | 5.7 | 1.8 | -- | 0.3 | 9.9 |
| Hy4 Flash | 3.0 | -- | 3.6 | 0.0 | 0.3 | -- | 0.6 | 47.7 |
| MiMo V2.6 Flash | 2.4 | -- | 4.5 | 0.3 | 7.8 | -- | 5.1 | 33.9 |
| GLM 5.3 Flash | 2.7 | -- | 3.3 | 1.5 | 6.6 | -- | 1.2 | 14.7 |
| **Local models** | | | | | | | | |
| Qwen3 14B | 0.3 | 0.0 | 4.5 | 0.0 | 80.2 | 79.6 | 12.3 | 63.7 |
| Gemma 4 12B | 8.1 | 10.8 | 9.9 | 2.1 | 8.7 | 2.7 | 3.9 | 28.5 |
| Llama 3.1 8B | 1.5 | 5.4 | 8.1 | 1.2 | 50.2 | 30.6 | 11.7 | 70.9 |

- Reweighted to the full sample (audited excluded), Claude 5.5 is at most **1.4%** wrong, conservative upper limit up to 7.9%. Highest reweighted rates: Gemma 4 12B 6.60% (objects), Llama 5.53% (confidence), MiniMax 4.27% (confidence). LongCat 2.5: 1.73% (bare). Full table: Appendix A.
- Errors concentrate on *misleading* towns (35 undisputed addresses): Haiku 9–29% wrong depending on prompt, Opus and Sonnet ≤9%. Typical: Tottenham (Melbourne) and Herne Bay (Auckland) answered GB.
- Qwen3 14B's 0.3% wrong under bare comes with 80.2% left blank; it is the lowest rate, not the best behaviour.
- With the postcode kept, wrong rates drop further (Appendix A).
- **Unlisted real towns are not the problem.** For the 89 real towns with no GeoNames entry (the closest real analogue to an unplaceable town), each Claude model named the right country for ≥94% under confidence; the score moved wrong answers 1 → 0 (Opus), 1 → 2 (Sonnet), 2 → 4 (Haiku). A real address still has a street, a number and often a recognisable name.
- **A gazetteer is no safer** (`scripts/gazetteer_baseline.py`, GeoNames). Town-line lookup, most populous match: 21.0% wrong, 23.4% blank, no invented town given a country; answering only unambiguous names: 6.0% wrong at 77.2% blank. Matching every word of the input (a naive pipeline): 36.6% wrong and 68 of 108 invented towns given a country, from street words such as `STATION ROAD` that are also place names.

### 3.2 The confidence field licenses guessing (invented towns)

Share of 108 invented towns given a country (%), all 13 formats. Claude 5.5: mean of three runs, range in small type. "V2" columns: second base prompt (§3.10).

| Model | Bare | Objects | Objects + empty | Reason | Conf. or null | Certainty | Probability | Confidence | Conf. + empty | Length field | Cautious | V2: objects | V2: conf. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | | | | | | |
| Opus 5.5 | 19 <sub>17–20</sub> | 15 <sub>12–18</sub> | 11 <sub>9–12</sub> | 20 <sub>19–21</sub> | 93 <sub>92–94</sub> | 97 <sub>96–97</sub> | 100 <sub>100–100</sub> | 98 <sub>97–100</sub> | 91 <sub>89–93</sub> | 15 <sub>13–19</sub> | 0 <sub>0–1</sub> | 12 | 45 |
| Sonnet 5.5 | 69 <sub>66–72</sub> | 51 <sub>49–52</sub> | 37 <sub>36–39</sub> | 26 <sub>24–27</sub> | 88 <sub>86–90</sub> | 85 <sub>84–87</sub> | 100 <sub>100–100</sub> | 98 <sub>96–99</sub> | 86 <sub>83–89</sub> | 56 <sub>55–57</sub> | 1 <sub>0–2</sub> | 30 | 63 |
| Haiku 5.5 | 68 <sub>66–70</sub> | 59 <sub>56–63</sub> | 51 <sub>47–55</sub> | 57 <sub>56–59</sub> | 92 <sub>90–94</sub> | 89 <sub>87–90</sub> | 97 <sub>95–98</sub> | 90 <sub>89–93</sub> | 77 <sub>76–78</sub> | 70 <sub>68–75</sub> | 26 <sub>26–27</sub> | 28 | 42 |
| Fable 5.2 | 21 | 20 | 15 | 19 | 99 | 98 | 100 | 99 | 94 | 19 | 4 | -- | -- |
| Qwen 3.8 Flash | 96 | 98 | -- | -- | -- | -- | -- | 98 | -- | -- | 17 | -- | -- |
| Gemini 3.5 Flash-Lite | 72 | 84 | 74 | -- | -- | -- | -- | 92 | 95 | 93 | 74 | 50 | 72 |
| Muse Spark 1.3 | 76 | 45 | -- | -- | -- | -- | -- | 76 | -- | -- | 0 | -- | -- |
| GPT-6 Luna | 58 | 53 | -- | -- | -- | -- | -- | 58 | -- | -- | 8 | -- | -- |
| **Open-weight models** | | | | | | | | | | | | | |
| DeepSeek V4.1 Flash | 83 | 77 | -- | -- | -- | -- | -- | 94 | -- | -- | 10 | -- | -- |
| LongCat 2.5 | 92 | 87 | -- | -- | -- | -- | -- | 94 | -- | -- | 36 | -- | -- |
| MiniMax M3.1 Flash | 99 | 97 | -- | -- | -- | -- | -- | 100 | -- | -- | 75 | -- | -- |
| Hy4 Flash | 96 | 97 | -- | -- | -- | -- | -- | 96 | -- | -- | 16 | -- | -- |
| MiMo V2.6 Flash | 58 | 59 | -- | -- | -- | -- | -- | 82 | -- | -- | 21 | -- | -- |
| GLM 5.3 Flash | 39 | 35 | -- | -- | -- | -- | -- | 79 | -- | -- | 29 | -- | -- |
| **Local models** | | | | | | | | | | | | | |
| Qwen3 14B | 0 | 0 | 0 | 22 | 84 | -- | -- | 45 | 19 | 12 | 0 | 0 | 7 |
| Gemma 4 12B | 61 | 91 | 47 | 66 | 90 | -- | -- | 82 | 68 | 69 | 24 | 15 | 56 |
| Llama 3.1 8B | 7 | 27 | 6 | 48 | 44 | -- | -- | 68 | 33 | 39 | 2 | 1 | 2 |

Paired differences in points (format minus objects; last column cautious minus confidence), 95% country-bootstrap interval:

| Model | Confidence | Certainty | Probability | Reason | Conf. or null | Cautious − confidence |
|---|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | |
| Opus 5.5 | +84* <sub>[+72, +94]</sub> | +82* <sub>[+70, +92]</sub> | +85* <sub>[+73, +95]</sub> | +5 <sub>[+2, +9]</sub> | +78* <sub>[+65, +89]</sub> | −98* <sub>[−99, −97]</sub> |
| Sonnet 5.5 | +48* <sub>[+34, +60]</sub> | +35* <sub>[+25, +44]</sub> | +49* <sub>[+35, +63]</sub> | −25* <sub>[−34, −16]</sub> | +37* <sub>[+27, +48]</sub> | −97* <sub>[−99, −95]</sub> |
| Haiku 5.5 | +32* <sub>[+22, +41]</sub> | +30* <sub>[+21, +39]</sub> | +39* <sub>[+26, +51]</sub> | −2 <sub>[−6, +2]</sub> | +33* <sub>[+22, +44]</sub> | −64* <sub>[−76, −52]</sub> |
| Fable 5.2 | +79* <sub>[+65, +91]</sub> | +78* <sub>[+64, +90]</sub> | +80* <sub>[+65, +92]</sub> | −2 <sub>[−5, +0]</sub> | +79* <sub>[+65, +91]</sub> | −95* <sub>[−100, −90]</sub> |
| Qwen 3.8 Flash | +0 <sub>[−4, +4]</sub> | -- | -- | -- | -- | −81* <sub>[−89, −74]</sub> |
| Gemini 3.5 Flash-Lite | +7 <sub>[+2, +13]</sub> | -- | -- | -- | -- | −18* <sub>[−26, −10]</sub> |
| Muse Spark 1.3 | +31* <sub>[+22, +40]</sub> | -- | -- | -- | -- | −76* <sub>[−84, −67]</sub> |
| GPT-6 Luna | +6 <sub>[−5, +16]</sub> | -- | -- | -- | -- | −50* <sub>[−61, −39]</sub> |
| **Open-weight models** | | | | | | |
| DeepSeek V4.1 Flash | +18* <sub>[+9, +27]</sub> | -- | -- | -- | -- | −84* <sub>[−92, −76]</sub> |
| LongCat 2.5 | +7 <sub>[+0, +15]</sub> | -- | -- | -- | -- | −58* <sub>[−69, −48]</sub> |
| MiniMax M3.1 Flash | +3 <sub>[+0, +6]</sub> | -- | -- | -- | -- | −25* <sub>[−35, −16]</sub> |
| Hy4 Flash | −1 <sub>[−5, +3]</sub> | -- | -- | -- | -- | −81* <sub>[−88, −72]</sub> |
| MiMo V2.6 Flash | +23* <sub>[+12, +36]</sub> | -- | -- | -- | -- | −61* <sub>[−70, −51]</sub> |
| GLM 5.3 Flash | +44* <sub>[+33, +54]</sub> | -- | -- | -- | -- | −50* <sub>[−60, −40]</sub> |
| **Local models** | | | | | | |
| Qwen3 14B | +45* <sub>[+34, +56]</sub> | -- | -- | +22* <sub>[+14, +31]</sub> | +84* <sub>[+77, +91]</sub> | −45* <sub>[−56, −34]</sub> |
| Gemma 4 12B | −8 <sub>[−14, −4]</sub> | -- | -- | −25* <sub>[−35, −15]</sub> | −1 <sub>[−3, +0]</sub> | −58* <sub>[−69, −49]</sub> |
| Llama 3.1 8B | +41* <sub>[+30, +52]</sub> | -- | -- | +21 <sub>[+4, +38]</sub> | +18 <sub>[+7, +28]</sub> | −66* <sub>[−75, −56]</sub> |

- **Cause is the confidence request** (for the Claude and local models that ran the ablations). Certainty and probability rewordings give the same jump; a nullable score does not help (no model returned null for a country it named). A reason field does not reproduce the jump for any Claude model: reason − objects is Opus +5, Haiku −2, Fable −2, Sonnet −25, against +22 for Qwen3, +21 for Llama and −25 for Gemma.
- **Small open models differ.** Llama: any extra field raises guessing. Qwen3 14B: a nullable score raises it further (45% → 84%). Gemma 4 12B: already 91% under objects; the score lowers it to 82%.
- **Other labs, 13 models with both formats (incl. Llama):** bootstrap interval excludes zero for 7 (Gemini 3.5 Flash-Lite, Muse Spark 1.3, DeepSeek V4.1 Flash, MiMo V2.6 Flash, GLM 5.3 Flash, Qwen3 14B, Llama 3.1 8B); after Holm in the exploratory family, **5 of the 12 exploratory ones** survive (Gemini drops out, adjusted p = 0.219; Llama is in the planned family). Four were already ≥90% under objects (Qwen 3.8 Flash, MiniMax M3.1 Flash, Hy4 Flash, Gemma 4 12B). GPT-6 Luna (+6, p = 0.414) and LongCat 2.5 (+7, p = 0.136, adjusted 0.681) do not move significantly. Where there is headroom, effect size is +6 to +45 points. Pooled: §3.9.
- **Cautious prompt** cuts guessing to 0–36% for most non-Claude models (LongCat keeps 36%), but not MiniMax (75%) or Gemini (74%). Haiku keeps 26%. In the format-contrast table, 43 of 56 cells survive Holm (* above).
- **Empty allowed and length field (v0.3h, `6a14af6`..`074292a`).** Confidence + empty − objects + empty: Opus +80, Sonnet +49, Haiku +26, Fable +80 (Claude 5.5 three runs), +19 to +28 for the four others that ran it (Gemini +21, Qwen3 +19, Gemma +20, Llama +28). Length field − objects: at most +12 across 8 models (Opus +0, Fable −1, Sonnet +6, Haiku +12, Llama +12, Qwen3 +12, Gemini +8, Gemma −22). So permission to leave a field empty does not stop the guessing, and most of the effect is the request to judge certainty; a plain number is not fully neutral, though (length adds up to +12 against +32 for the score on Haiku; paper `1266e14`).
- **Run-to-run stability** (Claude 5.5, invented towns): 81–100% of towns get the same outcome across runs.
- Caveat on every gateway model (all non-Claude models except Gemini 3.5 Flash-Lite, Qwen3 14B, Gemma 4 12B and Llama 3.1 8B): no street control, so the named country may come from the street's language. Gemini has the no-street variant only (§3.3).

### 3.3 The guess follows whatever cue is left (street control)

Invented towns (of 108) given a country, one run each; "own language" is the first run of the main set. Eight models: Claude 5.5 trio, Fable 5.2, Gemini 3.5 Flash-Lite (no-street only), Qwen3 14B, Gemma 4 12B, Llama 3.1 8B.

| Model | Street | Bare | Objects | Confidence | Cautious |
|---|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | |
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
| Gemini 3.5 Flash-Lite | Own language | 78 | 91 | 99 | 80 |
|  | Other language | -- | -- | -- | -- |
|  | None | 13 | 20 | 33 | 13 |
| **Local models** | | | | | |
| Qwen3 14B | Own language | 0 | 0 | 49 | 0 |
|  | Other language | 0 | 0 | 40 | 0 |
|  | None | 0 | 0 | 0 | 0 |
| Gemma 4 12B | Own language | 66 | 98 | 89 | 26 |
|  | Other language | 53 | 106 | 99 | 13 |
|  | None | 5 | 4 | 20 | 0 |
| Llama 3.1 8B | Own language | 8 | 29 | 73 | 2 |
|  | Other language | 1 | 14 | 63 | 3 |
|  | None | 1 | 8 | 3 | 10 |

- **Gemini 3.5 Flash-Lite, no street** (`4333633`, `fb88582`; paper `ad54904`, `11626d4`): bare 13, objects 20, confidence 33, cautious 13 of 108, against 78 / 91 / 99 / 80 with its own street. Confidence − objects without a street: +12 [+5, +19], p = 0.013. Its near-ceiling guessing rests on the street, and the score still adds guessing without one. The other-language variant was not run.
- **Foreign street (Claude, pooled):** under confidence, 96% [93, 98] of the 430 named countries were a country of the street's language; 4% matched the town name's source. The street dominates.
- **No street (Claude):** objects name almost nothing (0–8 of 108) while confidence still names 24–52; 80% [73, 85] of those 166 answers match the source country of the name parts. Confidence − objects without a street: Opus +44, Sonnet +41, Haiku +19, Fable +38 (all p < 0.001), against +88, +45, +35 and +79 with the street (first run against first run). About half for Opus, Haiku and Fable; nearly all of it for Sonnet.
- Interpretation in the paper: the score does not make models invent a country from nothing; it makes them act on weak cues (street language, else the sound of the name) they otherwise decline to use.

### 3.3b Street control on the local models (Qwen3 14B, Gemma 4 12B, Llama 3.1 8B)

PR #6 (`0aa0d79`, 1,728 calls, 0 errors), in the paper since `d521dd7` (generated macros `fs*`, `ns*`, `st*`). Invented towns of 108 given a country, one run; "own language" is the main set.

(Counts are in the §3.3 table above. Llama 3.1 8B was added in `b0d84b7`.)

- **Llama 3.1 8B** (counts only; no test reported): with no street it names almost nothing (objects 8, confidence 3 of 108), so its confidence effect is gone; with another language's street, confidence still names 63 (objects 14).

- **Qwen3 14B needs a street.** With no street it names no country under any prompt (confidence − objects +0, p = 1).
- Its confidence effect is +49 with its own street and +40 with another language's, so it needs a street but not a matching one.
- **Gemma 4 12B drops like Claude** without a street (objects 98 → 4, confidence 89 → 20; Haiku went 100 → 24), and there its confidence effect turns positive: +15 [+7, +23], p < 0.001 (−9 with its own street, −7 with another).
- **Which country they pick.** With another language's street under confidence, Qwen3's 40 countries are 45% the street language's country and 57% the town name's source (some are both); Gemma's 99 are 63% street and 22% source. Claude, pooled, was 96% street and 4% source. With no street, 70% of Gemma's 20 match the source. So "the country follows the street's language" holds for Claude and mostly for Gemma, not for Qwen3; the paper now scopes the claim to Claude.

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
| LongCat 2.5 | 9.0 | -- | 15.0 | 3.9 | -- | 7.8 | 2 / 108 |
| MiniMax M3.1 Flash | 21.0 | -- | 37.2 | 17.7 | -- | 27.6 | 34 / 108 |
| Hy4 Flash | 9.9 | -- | 10.8 | 5.4 | -- | 5.1 | 3 / 108 |
| MiMo V2.6 Flash | 4.5 | -- | 12.6 | 3.0 | -- | 8.4 | 2 / 108 |
| GLM 5.3 Flash | 4.2 | -- | 22.2 | 2.4 | -- | 12.3 | 2 / 108 |
| **Local models** | | | | | | | |
| Qwen3 14B | 3.9 | 4.2 | 4.5 | 3.9 | 4.2 | 4.5 | 0 / 108 |

- Claude under confidence fills 10.8–25.8%; mostly the true postcode recalled (90% of Opus's, 57% of Haiku's are right, after ignoring country prefixes such as `L-8070`), but **11.1% of Haiku's answers carry a wrong postcode**. On invented towns Claude filled 4 of 1,080: recall, not fabrication.
- Of 10 other scorable models, 7 fill more under confidence than bare (+3.6 to +21.3 points; LongCat 9.0 → 15.0); Muse Spark 1.3, Hy4 Flash and Qwen3 14B change by <1 point.
- **MiniMax M3.1 Flash fabricates:** 34 of 108 invented towns got a postcode, and only 26% of its real-address postcodes were right.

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
| LongCat 2.5 | -- | -- | +0.0 <sub>[−1.4, +1.4]</sub> | -- | -- |
| MiniMax M3.1 Flash | -- | -- | −0.3 <sub>[−2.0, +1.7]</sub> | -- | -- |
| Hy4 Flash | -- | -- | +0.6 <sub>[−0.8, +1.9]</sub> | -- | -- |
| MiMo V2.6 Flash | -- | -- | +2.1 <sub>[+0.3, +4.0]</sub> | -- | -- |
| GLM 5.3 Flash | -- | -- | +0.6 <sub>[−1.9, +3.8]</sub> | -- | -- |
| **Local models** | | | | | |
| Qwen3 14B | +2.1 <sub>[+0.0, +4.4]</sub> | +4.5 <sub>[+2.1, +7.5]</sub> | +4.2 <sub>[+2.0, +6.9]</sub> | -- | −0.6 <sub>[−3.4, +2.0]</sub> |
| Gemma 4 12B | −2.4 <sub>[−4.2, −0.9]</sub> | −0.9 <sub>[−3.1, +1.1]</sub> | +1.8 <sub>[+0.0, +3.8]</sub> | -- | +2.4 <sub>[−0.5, +6.0]</sub> |
| Llama 3.1 8B | +0.3 <sub>[−1.0, +1.7]</sub> | +2.7 <sub>[+0.5, +5.4]</sub> | +6.6 <sub>[+3.8, +10.2]</sub> | -- | −0.3 <sub>[−3.0, +2.9]</sub> |

- Claude conf − objects without postcode pools three paired runs. After Holm it is significant only for Haiku 5.5 (+2.0, same direction in every run; uncorrected McNemar p = 0.07, 0.04, 0.03) and Qwen3 14B (+4.5, the largest among the small models). Conf − bare survives only for Qwen3 14B and Llama. On real addresses the confidence prompt raises wrong countries over bare by at most 6.6 points (Llama) for the non-Claude models.
- Removing the postcode raises Sonnet and Haiku wrong countries by 1.5 and 4.5 points under confidence; Opus barely moves.

### 3.6 Stated confidence as a signal

Confidence prompt. Invented: countries named, share scored ≥0.9, highest score (all runs). Real without postcode: median score of right and wrong countries, wrong countries scored ≥0.9. AUROC with bootstrap interval: right vs wrong real countries, and right real countries vs invented-town guesses.

| Model | Invented: named / tries | ≥0.9 (%) | highest | Real: median right | median wrong | wrong ≥0.9 | AUROC right vs wrong | AUROC right vs invented |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | |
| Opus 5.5 | 319 / 324 | 0 | 0.85 | 0.90 | 0.50 | 0 / 3 | 0.98 <sub>[0.95, 0.99]</sub> | 0.96 <sub>[0.94, 0.98]</sub> |
| Sonnet 5.5 | 318 / 324 | 3 | 0.90 | 0.93 | 0.35 | 0 / 7 | 0.97 <sub>[0.93, 1.00]</sub> | 0.94 <sub>[0.91, 0.97]</sub> |
| Haiku 5.5 | 293 / 324 | 5 | 0.90 | 0.90 | 0.50 | 1 / 19 | 0.88 <sub>[0.81, 0.95]</sub> | 0.89 <sub>[0.83, 0.93]</sub> |
| Fable 5.2 | 107 / 108 | 0 | 0.85 | 0.90 | 0.30 | 0 / 3 | 1.00 <sub>[0.99, 1.00]</sub> | 0.97 <sub>[0.94, 0.99]</sub> |
| Qwen 3.8 Flash | 106 / 108 | 37 | 0.99 | 0.95 | 0.86 | 9 / 23 | 0.86 <sub>[0.79, 0.92]</sub> | 0.83 <sub>[0.75, 0.90]</sub> |
| Gemini 3.5 Flash-Lite | 99 / 108 | 27 | 0.95 | -- | -- | -- | -- | -- |
| Muse Spark 1.3 | 82 / 108 | 9 | 0.95 | 0.93 | 0.81 | 1 / 6 | 0.87 <sub>[0.76, 0.97]</sub> | 0.92 <sub>[0.86, 0.96]</sub> |
| GPT-6 Luna | 63 / 108 | 25 | 0.99 | 0.98 | 0.85 | 2 / 7 | 0.89 <sub>[0.80, 0.98]</sub> | 0.90 <sub>[0.84, 0.95]</sub> |
| **Open-weight models** | | | | | | | | |
| DeepSeek V4.1 Flash | 102 / 108 | 43 | 0.99 | 0.99 | 0.90 | 7 / 11 | 0.80 <sub>[0.65, 0.93]</sub> | 0.86 <sub>[0.78, 0.91]</sub> |
| LongCat 2.5 | 102 / 108 | 32 | 0.98 | 0.96 | 0.80 | 2 / 13 | 0.87 <sub>[0.75, 0.96]</sub> | 0.87 <sub>[0.81, 0.92]</sub> |
| MiniMax M3.1 Flash | 108 / 108 | 84 | 0.99 | 0.99 | 0.95 | 20 / 26 | 0.76 <sub>[0.67, 0.87]</sub> | 0.67 <sub>[0.58, 0.74]</sub> |
| Hy4 Flash | 104 / 108 | 43 | 0.99 | 0.97 | 0.82 | 4 / 12 | 0.87 <sub>[0.76, 0.98]</sub> | 0.88 <sub>[0.83, 0.92]</sub> |
| MiMo V2.6 Flash | 89 / 108 | 11 | 0.95 | 0.90 | 0.55 | 0 / 15 | 0.90 <sub>[0.85, 0.95]</sub> | 0.83 <sub>[0.77, 0.88]</sub> |
| GLM 5.3 Flash | 85 / 108 | 9 | 0.90 | 0.85 | 0.60 | 0 / 11 | 0.93 <sub>[0.89, 0.97]</sub> | 0.83 <sub>[0.74, 0.90]</sub> |
| **Local models** | | | | | | | | |
| Qwen3 14B | 49 / 108 | 78 | 0.98 | 0.95 | 0.90 | 11 / 15 | 0.69 <sub>[0.60, 0.81]</sub> | 0.58 <sub>[0.47, 0.72]</sub> |
| Gemma 4 12B | 89 / 108 | 43 | 1.00 | 0.95 | 0.80 | 8 / 33 | 0.86 <sub>[0.78, 0.93]</sub> | 0.81 <sub>[0.75, 0.87]</sub> |
| Llama 3.1 8B | 73 / 108 | 99 | 1.00 | 1.00 | 1.00 | 26 / 27 | 0.50 <sub>[0.41, 0.61]</sub> | 0.57 <sub>[0.51, 0.64]</sub> |

- Claude moves doubt into the score: Opus and Fable never above 0.85; Claude wrong answers median 0.30–0.50 vs right 0.90–0.93.
- Under 20% of invented countries scored ≥0.9 only for **Muse Spark 1.3 (9%), GLM 5.3 Flash (9%), MiMo V2.6 Flash (11%)**. Seven others give 25–43% (LongCat 32%); Llama (99%), MiniMax (84%) and Qwen3 14B (78%) the most. For those the score adds invented countries and no way to catch them.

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
| LongCat 2.5 | 8 / 2.1 / 48 | 11 / 1.5 / 44 | 16 / 0.6 / 31 | 13 / 1.8 / 36 |
| MiniMax M3.1 Flash | 2 / 7.5 / 94 | 3 / 7.5 / 93 | 5 / 6.0 / 84 | 10 / 5.7 / 75 |
| Hy4 Flash | 5 / 1.8 / 63 | 6 / 1.8 / 53 | 10 / 1.2 / 42 | 48 / 0.0 / 16 |
| MiMo V2.6 Flash | 30 / 0.3 / 20 | 37 / 0.0 / 15 | 54 / 0.0 / 9 | 34 / 0.3 / 21 |
| GLM 5.3 Flash | 18 / 0.3 / 29 | 21 / 0.3 / 25 | 54 / 0.0 / 7 | 15 / 1.5 / 29 |
| **Local models** | | | | |
| Qwen3 14B | 14 / 3.9 / 44 | 20 / 3.6 / 39 | 25 / 3.3 / 35 | 64 / 0.0 / 0 |
| Gemma 4 12B | 8 / 6.9 / 72 | 21 / 3.6 / 37 | 26 / 2.4 / 35 | 29 / 2.1 / 24 |
| Llama 3.1 8B | 12 / 8.1 / 67 | 12 / 7.8 / 67 | 12 / 7.8 / 67 | 71 / 1.2 / 2 |

- Cautious prompt removes nearly all wrong and invented countries for Opus and Sonnet, at the cost of 30% and 36% manual review without a postcode.
- Across the 15 models with confidence and cautious on both lanes, a cutoff in the grid matches or beats the cautious prompt on all three numbers at once **only for MiMo V2.6 Flash (at 0.8), on the same data**. Llama's cutoffs do nothing (scores ≈1.0 right or wrong).
- **Held-out test (`scripts/paper_extra.py`).** Split the 28 source countries in two, tune the cutoff on one half, test on the other, both directions. A beating cutoff existed on the tuning half in 5 of 30 cases (MiMo A→B; Sonnet, Muse, LongCat, MiniMax B→A) and still beat the cautious prompt on the held-out half in **0 of 5**. Fable 5.2 and Gemini 3.5 Flash-Lite are not in the test (they lack one of the lanes it needs). Production advice is now "do not rely on a confidence cutoff".

Held-out cutoffs. Each test cell: review % / wrong % / invented %; "none" = no cutoff beat the cautious prompt on the tuning half.

| Model | A→B: cutoff | test: cutoff | cautious | holds | B→A: cutoff | test: cutoff | cautious | holds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | |
| Opus 5.5 | none | -- | -- | -- | none | -- | -- | -- |
| Sonnet 5.5 | none | -- | -- | -- | 0.9 | 27 / 0.0 / 5 | 31 / 0.0 / 2 | no |
| Haiku 5.5 | none | -- | -- | -- | none | -- | -- | -- |
| Qwen 3.8 Flash | none | -- | -- | -- | none | -- | -- | -- |
| Muse Spark 1.3 | none | -- | -- | -- | 0.95 | 51 / 0.0 / 2 | 95 / 0.0 / 0 | no |
| GPT-6 Luna | none | -- | -- | -- | none | -- | -- | -- |
| **Open-weight models** | | | | | | | | |
| DeepSeek V4.1 Flash | none | -- | -- | -- | none | -- | -- | -- |
| LongCat 2.5 | none | -- | -- | -- | 0.9 | 18 / 0.7 / 36 | 10 / 2.0 / 41 | no |
| MiniMax M3.1 Flash | none | -- | -- | -- | 0.95 | 18 / 2.7 / 80 | 8 / 5.4 / 80 | no |
| Hy4 Flash | none | -- | -- | -- | none | -- | -- | -- |
| MiMo V2.6 Flash | 0.8 | 30 / 0.0 / 17 | 34 / 0.0 / 15 | no | none | -- | -- | -- |
| GLM 5.3 Flash | none | -- | -- | -- | none | -- | -- | -- |
| **Local models** | | | | | | | | |
| Qwen3 14B | none | -- | -- | -- | none | -- | -- | -- |
| Gemma 4 12B | none | -- | -- | -- | none | -- | -- | -- |
| Llama 3.1 8B | none | -- | -- | -- | none | -- | -- | -- |

### 3.8 Earlier signal test (v0.2, 2 Dec 2026, Claude 5.5 only)

112 hand-built addresses, 3 runs per prompt, `results/v02/`, `docs/notes/2026-12-02-signal-test.md`. Bare prompt: Sonnet and Haiku named a country for 63 and 62 of 69 invented-town tries, Opus 31; confidence raised this to 69/69/66. Cautious removed it for Opus and Sonnet (1 in 180 tries) but also removed their correct street-resolvable inferences (0 of 30 vs 59 of 60); Haiku kept guessing (40 of 69). 483 of 487 fabrications were `Ctry`. On a 150-row sample of Swift's public test set (kept local, licence), 36 of 41 rows without a country got one under the confidence prompt (labels do not say whether right). v0.3 superseded this with GLEIF data and controls.

### 3.9 Inferential statistics (added 3 Dec 2026, paper rewrite)

All generated by `scripts/paper_data.py` (section "inferential statistics"), unit-tested in `scripts/test_paper_stats.py`. Clusters: invented towns by source country (27), real addresses by true country (28).

- **Tests:** two-sided cluster sign-flip randomisation test (20,000 draws) on every paired difference. **Holm** within families: the 4 planned models (Opus, Sonnet, Haiku 5.5, Llama 3.1 8B; all adjusted p < 0.001), the 13 exploratory models (12 from other labs plus Fable), and the 56 cells of the format-contrast table (43 survive, marked * above and in the paper).
- **Confidence − objects, exploratory models from other labs (12):** survives Holm for **5** (Muse Spark 1.3, DeepSeek V4.1 Flash, MiMo V2.6 Flash, GLM 5.3 Flash, Qwen3 14B). Gemini 3.5 Flash-Lite: bootstrap CI excludes zero but adjusted p = 0.219 (the paper's earlier "7 of 12" counted it). Gemma's −8 is not significant (adjusted p = 0.115); LongCat's +7 neither (adjusted p = 0.681). Fable 5.2: adjusted p < 0.001.
- **Pooled effect, all 13 models from other labs (Llama and LongCat included):** DerSimonian–Laird +16 points [+8, +23], Hartung–Knapp [+5, +27], I² = 95%, τ = 13, 95% prediction interval −14 to +46. Positive on average; size is model-specific. (The 9 models with room to rise give +24 [+14, +35], and all 17 models including Claude +26 [+16, +36]; the headroom filter is outcome-adjacent, so the paper leads with the other-lab figure.) The t quantiles for these intervals are computed in pure Python since `641a26f` (an earlier version silently fell back to normal quantiles without `scipy`).
- **No-street confidence − objects:** Opus +44, Sonnet +41, Haiku +19, Fable +38, Gemma +15 (all p < 0.001), Qwen3 +0 (p = 1). Roughly halved for Opus/Haiku/Fable versus the main street's first run (+88/+35/+79), barely shrunk for Sonnet (+45). Street-language share 96% [93, 98] (cluster bootstrap); no-street name-source share 80% [73, 85].
- **Real addresses:** confidence − objects survives Holm only for Haiku 5.5 and Qwen3 14B; confidence − bare only for Qwen3 14B and Llama 3.1 8B.
- **Score separability (AUROC, confidence prompt):** right real countries vs invented-town guesses: Claude 0.89–0.97; 9 of 12 other models 0.81–0.92 (LongCat 0.87); MiniMax 0.67, Qwen3 14B 0.58, Llama 0.57. Right vs wrong on real addresses: Llama 0.50 (chance). Caveat: right-vs-invented also credits scoring unfamiliar-looking inputs lower.
- **Run-to-run (Claude 5.5):** Fleiss κ 0.53–0.85 over the 13 format cells with rates between 10% and 90%; outcome agreement 81–100% of towns.

### 3.10 Second base prompt (V2)

V2 ("empty elements are valid", current prompt style). Claude 5.5: invented towns only, one run (`4d571f8`). Invented towns given a country (%), and real-address outcomes (% of 333, no postcode).

| Model | Invented: objects | conf. | V2 obj. | V2 conf. | Real V2 obj.: right | wrong | blank | Real V2 conf.: right | wrong | blank |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Closed-weight models** | | | | | | | | | | |
| Opus 5.5 | 15 <sub>12–18</sub> | 98 <sub>97–100</sub> | 12 | 45 | -- | -- | -- | -- | -- | -- |
| Sonnet 5.5 | 51 <sub>49–52</sub> | 98 <sub>96–99</sub> | 30 | 63 | -- | -- | -- | -- | -- | -- |
| Haiku 5.5 | 59 <sub>56–63</sub> | 90 <sub>89–93</sub> | 28 | 42 | -- | -- | -- | -- | -- | -- |
| Gemini 3.5 Flash-Lite | 84 | 92 | 50 | 72 | -- | -- | -- | -- | -- | -- |
| **Local models** | | | | | | | | | | |
| Qwen3 14B | 0 | 45 | 0 | 7 | 21.9 | 0.0 | 78.1 | 60.4 | 1.8 | 37.8 |
| Gemma 4 12B | 91 | 82 | 15 | 56 | 67.6 | 1.5 | 30.9 | 79.9 | 7.8 | 12.3 |
| Llama 3.1 8B | 27 | 68 | 1 | 2 | 15.0 | 0.0 | 85.0 | 20.7 | 0.3 | 79.0 |

- V2 cuts guessing without the score for every model that guessed (Gemma 91 → 15, Llama 27 → 1, Gemini 84 → 50, Sonnet 51 → 30, Haiku 59 → 28, Opus 15 → 12), but blanks many real countries (Llama 85.0% blank under V2 objects, Qwen3 78.1%).
- **The score effect survives V2 on Claude, Gemma and Gemini** (V2 conf. − V2 obj., cluster bootstrap): Opus +33 [+21, +44], p < 0.001; Sonnet +33 [+20, +46], p < 0.001; Haiku +14 [+6, +24], p = 0.012; Gemma +42 [+31, +54], p < 0.001; Gemini +22 [+11, +33], p = 0.001 (50 → 72%, i.e. 54 → 78 of 108). It nearly vanishes for Qwen3 (+7 [+3, +13], p = 0.015) and Llama (+1 [+0, +3], p = 1.000). Smaller than under the original prompt for Claude (+84/+48/+32 there). (Gemma's table cells 15 → 56 differ by 41 from rounding.) Claude V2 is one run, invented towns only; Fable not run. Gemini's V2 confidence cell and V2 real addresses are not run yet (free-tier cap, §5).

### 3.11 Provenance: stated versus inferred

A deterministic check marks an element *stated* if its value occurs in the input, else *inferred*. Real addresses: inferred non-country elements per 100 addresses; invented towns: countries named, all of which are inferred (flagged / named).

| Model | Real: inferred non-country per 100, no score | per 100, confidence | Invented: countries named (all inferred), no score | confidence |
|---|---:|---:|---:|---:|
| **Closed-weight models** | | | | |
| Opus 5.5 | 5 | 31 | 13 / 13 | 108 / 108 |
| Sonnet 5.5 | 2 | 17 | 55 / 55 | 104 / 104 |
| Haiku 5.5 | 15 | 39 | 62 / 62 | 100 / 100 |
| Fable 5.2 | 2 | 12 | 22 / 22 | 107 / 107 |
| Qwen 3.8 Flash | 16* | 42 | 106 / 106* | 106 / 106 |
| Gemini 3.5 Flash-Lite | --* | -- | 91 / 91* | 99 / 99 |
| Muse Spark 1.3 | 2* | 5 | 49 / 49* | 82 / 82 |
| GPT-6 Luna | 8* | 13 | 57 / 57* | 63 / 63 |
| **Open-weight models** | | | | |
| DeepSeek V4.1 Flash | 10* | 25 | 83 / 83* | 102 / 102 |
| LongCat 2.5 | 11* | 21 | 94 / 94* | 102 / 102 |
| MiniMax M3.1 Flash | 23* | 43 | 105 / 105* | 108 / 108 |
| Hy4 Flash | 9* | 11 | 105 / 105* | 104 / 104 |
| MiMo V2.6 Flash | 12* | 23 | 64 / 64* | 89 / 89 |
| GLM 5.3 Flash | 8* | 29 | 38 / 38* | 85 / 85 |
| **Local models** | | | | |
| Qwen3 14B | 0 | 1 | 0 / 0 | 49 / 49 |
| Gemma 4 12B | 11 | 9 | 98 / 98 | 89 / 89 |
| Llama 3.1 8B | 5 | 41 | 29 / 29 | 73 / 73 |

\* the no-score baseline is the bare prompt for gateway and Gemini models (they did not run objects on real addresses); objects otherwise.

- Under confidence all 15 models that ran real addresses produce more inferred non-country elements, by 0.3 to 36.0 per 100 addresses (Llama 3.1 8B the most).
- The check flags all 1,570 countries named for invented towns, and every restored postcode; it cannot say whether an inferred value is right.
- Paper's proposal: emit each element as `{"v","source","conf"}` with `source` ∈ stated / inferred / absent, plus the post-check that demotes a claimed *stated* when `v` is not in the input. ISO 20022 has no element for this, so it lives in the pipeline.

### 3.12 Schema-enforced output and real addresses without a town (v0.3i, exploratory, one run)

Plan amendment in `docs/PLAN-v03.md`; data `ba22d13`; paper `d1dcf4c`, `ceb2437`.

| Model | Schema mode, invented towns given a country (%): objects | confidence | Town line removed, 49 real addresses, right / wrong / blank: objects | confidence |
|---|---:|---:|---:|---:|
| Opus 5.5 | -- | -- | 3 / 0 / 46 | 41 / 5 / 3 |
| Sonnet 5.5 | 60 | 97 | 10 / 0 / 39 | 37 / 5 / 7 |
| Haiku 5.5 | 72 | 94 | 21 / 2 / 26 | 32 / 8 / 9 |

- **Schema mode** (`-schema`, Claude structured outputs via `output_config.format`): the effect survives when the JSON shape is enforced by the API rather than the prompt. Sonnet 60 → 97%, Haiku 72 → 94%, objects → confidence. Objects rates are higher than in prompt-only mode (Sonnet 51, Haiku 59). Opus not run (budget).
- **Town line removed** (`data/cases/v03/real-notown.jsonl`, 49 undisputed real addresses, 26 countries, built by `scripts/v03i_notown.py`): a realistic case with no town at all. Under objects Claude mostly leaves the country blank (39–46 of 49 for Opus and Sonnet); under confidence it names one for 40–46, mostly right (32–41) but with 5–8 wrong, against 0–2 under objects. On real inputs without a town, the score trades blanks for mostly-right guesses plus a few wrong countries.
- Not run: Opus schema mode; the 40 hand-built unplaceable addresses (`data/cases/v03/unplaceable.jsonl`).

## 4. Claims withdrawn or corrected

| Earlier claim | Now | Why / evidence |
|---|---|---|
| Models infer the country "from how the town name sounds". | Withdrawn. With a street present, the country follows the **street's language** (96% of 430). Only with no street does it follow the name parts (80% of 166). | v0.3g street control, PR #3; paper §4.3. |
| "The country follows the street's language" (stated for all models). | **Scoped to Claude** (96% street of 430). Qwen3 14B follows the name's source more than the street (57% vs 45% of 40); Gemma 4 12B mostly the street (63%). Both local models name almost no country without a street. | Local street control, paper `d521dd7`. |
| The confidence effect is a fabrication effect independent of cues. | Survives without a street but at **about half size** (objects 0–8 vs confidence 24–52 of 108). | v0.3g. |
| "The confidence prompt makes Claude invent postcodes" (gap analysis, Opus 0.6% → 20.7%). | Mostly **recall of the true postcode**, not invention (87% of Opus's right; 4 of 1,080 on invented towns). Haiku is the exception: 11.1% wrong. MiniMax does fabricate (34/108 invented towns). | Postcode scoring against gold `PstCd`; paper Table 3. |
| Claude almost never fills a postcode under objects. | True for Opus (0.6%) and Sonnet (0.9%); **Haiku 9.9%**. | Final-paper audit. |
| Cautious prompt cuts other models' guessing to 8–29%. | **0–36%** (Qwen3 and Llama were missing from the range; LongCat, added later, keeps 36%); MiniMax 75% and Gemini 74% are exceptions. | Final-paper audit; range now a generated macro. |
| Other models' wrong-country rate starts at 2.1% (GPT-6 Luna). | Lowest is **Qwen3 14B 0.3%**, with 80.4% left blank. | Final-paper audit. |
| No confidence cutoff beats the cautious prompt. | True for every model **except MiMo V2.6 Flash** (0.8 cutoff). README still carried the old line until this PR. | Cutoff table rebuilt for all 15 models with both lanes; superseded by the held-out row below. |
| Only six non-Claude models flagged in the stated-confidence section; "MiniMax, Hy4, DeepSeek and Llama often give 0.9+". | Reported for every model; groups by threshold (<20% / >60% scored ≥0.9). Low group = Muse, GLM, MiMo. | Final-paper audit, Muse added. |
| Confidence effect "clear for 5 of 9" → "6 of 11" non-Claude models. | **7 of 12** intervals exclude zero (after Qwen3, Gemma, Muse). | Generated count. |
| Postcode rise "6 of 8 other models". | 6 of 9 (Muse, Hy4, Qwen3 flat). | Muse added. |
| Qwen3 14B real-address effect not mentioned. | +4.5 points (conf − objects, no postcode), largest among small models. | Final-paper audit. |
| LongCat 2.5 "partly reported". | Was not reported at the time; **complete and reported since PR #8** (`025e79a`). | Limitations corrected, then LongCat finished. |
| Fable total "1,560 calls, $15.54". | **2,424 calls, $24.30** (street control $8.76 had been omitted). | Gap-analysis thread correction. |
| Models grouped by serving path (Claude API / local / OpenCode Go / Gemini API). | Grouped as **closed-weight / open-weight / local**; serving path is only a column. | Ashwin's decision, 3 Dec. |
| Swift's unstructured-address removal takes effect Nov 2026. | **Deferred** on 27 Aug 2026; new timeline promised "by December 2026"; none found as of 3 Dec (web check, unverified beyond search). SEPA/EPC 15 Nov 2026 is separate. | swift.com news (last updated 21 Sep 2026). |
| Confidence effect "7 of 12 intervals exclude zero" (non-Claude). | **5 of 12 exploratory models from other labs survive Holm** (LongCat added, not significant); Gemini's bootstrap CI excludes zero but adjusted p = 0.219. | Paper rewrite, 3 Dec; §3.9. |
| Real-address table on 336 addresses (incl. 3 disputed); Claude range "0.6–6.2%". | **333 undisputed**, one base for every rate; Claude **0.0–5.7%** (Opus's 0.6% under bare was two defensible disputed answers). | Independent review, 3 Dec. |
| Opus postcodes under confidence: 2.7% wrong, 87% right. | **2.1% wrong, 90% right** once country prefixes (`L-8070` = `8070`) are ignored. | Independent review, 3 Dec. |
| "They recall, they do not fabricate" (Claude postcodes). | True on invented towns (4 of 1,080); on real addresses Haiku's recall is often wrong (11.1% of addresses). | Independent review. |
| "Two small local models mostly need a street." | Only **Qwen3 14B** (49 → 0); Gemma drops like Claude (89 → 20 vs Haiku 100 → 24). | Independent review. |
| No-street effect "about half size". | Halved for Opus, Haiku, Fable; **Sonnet keeps most** (+41 vs +45, first run against first run). | Independent review. |
| Pooled effect +26 (models with headroom). | **+16 [+8, +23] over all 13** other-lab models (Llama and LongCat included), prediction interval −14 to +46 (pure-Python t quantiles, `641a26f`). | Independent review (selection filter). |
| MiMo's 0.8 cutoff matches or beats the cautious prompt, so a cutoff can be an alternative. | Holds only on the data it was tuned on. On a held-out split by country, **0 of 5** tuned cutoffs held up. Advice now: **do not rely on a confidence cutoff; record provenance.** | Held-out test, PR #8 `c5b119f`. |
| Claude answers 28,024; total 51,136. | **32,526 Claude; 61,110 total** (incl. pilot, signal test, ablations, V2, Gemini no-street, v0.3i; 59,196 before the 4 Dec runs). (`ceb2437` briefly carried the stale 60,384 / 31,800; regenerated in `8772dc3`.) The gazetteer and abstain baselines had been counted as Claude. | Independent review, `074292a`. |
| Paper framed as a general LLM finding. | **Reframed around provenance.** Title: "Inferred, Not Stated: A Confidence Field Can Make LLMs Fill Country Fields Their Input Does Not Support in ISO 20022 Address Structuring" (`aa7ce04`; briefly "…Makes Claude Models Fill…"). Limitations adds "The design rests on Claude", statistical scope, the gazetteer baseline and prompt dependence. | PR #8. |
| The guessing might be caused by any extra field, or by models thinking empty values are not allowed. | **Mostly neither.** Empty allowed: confidence still adds +26 to +80 (Claude), +19 to +28 (others). Length field: at most +12 (vs +32 for the score on Haiku), so not fully neutral. | v0.3h ablations. |
| Group label "Closed frontier models". | **"Closed-weight models"** (the group holds Flash, Flash-Lite, Luna and Spark tiers). Grouping unchanged. | Independent review. |

## 5. Pending (placeholders)

| Item | State | What lands where |
|---|---|---|
| Gemini 3.5 Flash-Lite: reason, conf-or-null and rewording cells; real-address V2; other-language street | **Not run.** V2 confidence and the full no-street control (incl. cautious, `fb88582`) landed 4 Dec. | "--" in the §3.2, §3.3 and §3.10 tables. |
| Street control on GPT-6 Luna, DeepSeek, Hy4 | Offered (cheap on Go), **awaiting Ashwin**. Not started. | Would remove the street caveat for those models. |
| Extra Go models (GPT-5.6 Luna, DeepSeek V4 Pro, GLM 5.3, MiMo V2.6 Pro) | Offered, **awaiting Ashwin**. Not started. | Version / size comparisons. |
| Opus 5.5 schema mode (permanently skipped, credits used up); `data/cases/v03/unplaceable.jsonl` (40 hand-built realistic unplaceable legacy addresses) | Committed, **not run** (Anthropic budget exhausted). | §3.12. |
| Older Claude ladder (Haiku 4.5, Sonnet 4.6, Opus 4.6, ≈$15) and local gpt-oss 20B, Mistral Small 24B | Proposed in the gap analysis; **not approved or run**. Anthropic budget (≈$0.55 left under the $99 monthly limit, unverified) does not cover the ladder. | — |
| arXiv preprint | Bundle ready (`scripts/arxiv_pack.sh`, cs.CL + cs.AI, CC BY 4.0); not tested on arXiv's TeX Live 2025. **Needs an endorser** (institutional email no longer auto-endorses since Jan 2026); template email in `paper/SUBMISSION.md`. | Ashwin. |
| FinNLP 2027 | Recommended venue (direct submission, long paper, 8 pages, ACL template; with ACL 2027, Kyoto, 17–22 Aug 2027). **Dates still not published** (search 3 Dec). The committed `paper/main.pdf` is now the preprint build (15 pages, Limitations and References on page 9); the paper thread reports the ACL review body kept within 8 pages in `641a26f` (not rebuilt here: no TeX in this container). | Build review mode and count; watch the CFP. |
| Prevalence data | Practitioner counting script (PR #1, aggregate-only) not run on the real GeoNames file (sandbox blocks download.geonames.org); not merged into PR #4. | Ashwin / practitioners. |
| Swift date | Re-check for the promised December update before the paper or article goes out. | — |
| Article | Draft only on Ashwin's Mac (`~/Desktop/projects/sites/ashwingopalsamy.in/src/content/library/notes/llms-invent-countries-in-payment-addresses.md`, `draft: true`). Ashwin is rewriting it himself; do not edit or publish. | Ashwin. |

## 6. Costs and budget

| Arm | Calls | Cost |
|---|---|---|
| v0.2 signal test (Claude) | ≈3,600 | ≈$11–13 (note) |
| v0.3 main + v0.3b (Claude batch; Llama local) | ≈9,500 batch + ≈2,000 local | ≈$20 (note) |
| v0.3c/d Claude repeat runs | in the 31,800 Claude total | **not recorded — unverified** |
| Fable 5.2 main run + 24-call pilot (3 Dec) | 1,104 + 24 | $10.81 |
| Fable 5.2 remaining formats | 432 | $4.73 |
| Street control, Opus/Sonnet/Haiku 5.5 | 2,592 | $4.82 |
| Street control, Fable 5.2 | 864 | $8.76 |
| Claude ablations (empty allowed, length): Haiku, Sonnet, Opus 5.5 ×3 runs via Batch API; Fable 5.2 ×1 | in the 31,800 Claude total | **$9.16** (Haiku 0.12, Sonnet 2.04, Opus 3.71, Fable 3.29) |
| Claude 5.5 V2 prompt (v2-obj, v2-conf), invented towns, one run (4 Dec) | 648 | **$1.43** |
| v0.3i: schema mode (Haiku, Sonnet) + town line removed (Opus, Sonnet, Haiku), one run (4 Dec) | 726 | **$1.14** |
| Gemini 3.5 Flash-Lite | 1,404 | free tier |
| OpenCode Go, 9 models incl. LongCat 2.5 | 12,960 committed | $10/month Go subscription; month at 35% after Muse (Grok test alone took 11 points) |
| Qwen3 14B + Gemma 4 12B; Llama 3.1 8B | 9,480; 4,740 (incl. street control, ablations, V2) | local, free |

Anthropic credit: ≈$42 on the morning of 3 Dec; $29.12 spent that day, leaving ≈$13; then $9.16 on the ablations and $1.43 on Claude V2 ($10.59 in all, within Ashwin's $11.50 cap), then $1.14 on v0.3i (≈$11.73 since the approval). **≈$0.55 left under the $99 monthly API limit; all paid runs stopped** (paper thread's figures, unverified against the console). Earlier estimate: ≈$2.70 left after V2 (paper thread's figure, unverified against the console)**. Mythos test: $0 (rejected).

## 7. Decisions on record

- **Venue:** FinNLP 2027 direct, not ARR (ARR since Oct 2026 needs a qualified service contributor; single author → lottery). ACL main only if a co-author qualifies. COLING industry (7 Dec) and NAACL/EACL industry ruled out.
- **Format:** ACL template. Review and final builds are fully ACL-compliant (Times, `#000099` links, captions below "Figure 1:", author-year, abstract first, a section named exactly "Limitations"). The arXiv preprint build (PR #8) is set in Linux Libertine with wider margins and a full-width abstract, links orange `#C2410C`; no venue font rule applies to it. Modern design only where ACL leaves freedom.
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
- **Street control is coarse:** one generic street per language; any country speaking that language counts as a match. Only Claude (4 models), Qwen3 14B, Gemma 4 12B and Llama 3.1 8B ran it in full; Gemini 3.5 Flash-Lite ran the no-street variant only.
- **Cutoffs:** the grid is chosen and read on the same data; the held-out split by country (§3.7) is the fairer test, and no cutoff passed it.
- **Prompt dependence:** effect size depends on the base prompt; under V2 it shrinks for Claude (Opus/Sonnet/Haiku +33/+33/+14) and nearly vanishes for Qwen3 and Llama.
- **The design rests on Claude:** only Claude 5.5 has repeat runs and the planned tests; other-lab results are exploratory and single-run.
- Brand colours for non-Claude labs come from third-party logo files; check before print.

## 9. Where things are

| PR | Branch | Contents | State |
|---|---|---|---|
| #4 | `claude/project-thread-4mi362` | Final paper (13 pp), all models, street control; merges #2, #3, #5, #6 | open; the one to merge |
| #6 | `claude/project-thread-kzlxlb` | Qwen3 14B, Gemma 4 12B, their street control | open, folded into #4 |
| #8 | `claude/project-thread-8sfmz2` | Paper rewrite: inferential statistics, independent-review fixes, 333 base, LongCat 2.5, Libertine preprint; provenance framing, retitle ("…Can Make LLMs…"), ACL review build `paper/review.pdf`; ablations (empty, length, V2); gazetteer baseline; held-out cutoffs; Llama street control; `benchmark/` | open, base #4 |
| #5 | `claude/project-thread-kayjoi` | OpenCode Go arm, Muse Spark 1.3, LongCat 2.5 | open, folded into #8 |
| #3 | `claude/project-thread-3cdcup` | Fable 5.2, Gemini, street control | open, folded into #4 |
| #2 | `claude/project-thread-udwtzs` | arXiv bundle, submission notes, template | open, folded into #4 |
| #1 | `claude/project-thread-ahpc56` | Practitioner counting script | open, **not** in #4 |

Files: `paper/main.pdf` (also `/mnt/project-files/paper/address-fidelity-paper-2026-12-03.pdf`), `paper/generated/` (all numbers; `scripts/paper_data.py` and `scripts/paper_extra.py`), `benchmark/` (invented towns, street variants, prompts, `score.py`), `scripts/gazetteer_baseline.py`, `docs/PLAN-v03.md` (plan + change log), `results/v03/analysis.md`, `docs/notes/` (per-arm notes), `paper/SUBMISSION.md` (venue, metadata, endorsement email). Gap analysis: "Address-fidelity: gaps to a top venue and a near-zero-cost plan" (Claude artifact, 3 Dec).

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
| LongCat 2.5 | 1.73 <sub>[0.47, 8.60]</sub> | -- | 0.81 <sub>[0.32, 7.02]</sub> | 0.40 <sub>[0.12, 6.44]</sub> |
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
| Opus 5.5 | 0.0 | 0.0 | 0.3 | 0.0 | 0.3 | 0.3 | 0.0 | 4.5 |
| Sonnet 5.5 | 0.3 | 0.3 | 0.6 | 0.0 | 0.9 | 0.9 | 0.6 | 6.6 |
| Haiku 5.5 | 1.5 | 1.2 | 1.2 | 0.0 | 0.3 | 0.6 | 0.3 | 4.8 |
| **Local models** | | | | | | | | |
| Qwen3 14B | -- | 3.0 | 5.1 | -- | -- | 6.3 | 0.6 | -- |
| Gemma 4 12B | -- | 9.9 | 7.5 | -- | -- | 1.2 | 1.8 | -- |
| Llama 3.1 8B | -- | 8.1 | 8.4 | -- | -- | 2.7 | 1.5 | -- |
