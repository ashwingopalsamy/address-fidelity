# Address fidelity: signal-test spec (v0)

Status: draft, 2026-12-02. Scope is the one-week signal test only, not the full benchmark.

## Question

When a system turns a legacy free-text payment address into ISO 20022 elements, how often does it emit a value the input does not support, and does penalising those values change which system looks best?

The test passes (go on to the full pipeline) if either holds on the frontier LLMs:

- H1: fabrication rate when answered ≥ 2% on `PstCd` or `Ctry` across the counterfactual slices, or
- H2: the system ranking by accuracy differs from the ranking by cost under at least one policy.

If neither holds, reshape or drop the idea.

## Unit of scoring

One **case** = one party address (debtor or creditor) with optional payment context. Five elements are scored per case: `StrtNm`, `BldgNb`, `PstCd`, `TwnNm`, `Ctry` (ISO 3166 alpha-2). Other PostalAddress elements are ignored in v0.

## Gold provenance

Each gold element carries the source a careful human would need to produce it:

| `src` | Meaning | Example |
|---|---|---|
| `extracted` | Value is a span of the input | `BldgNb = 14` from `14 RUE DU PEUPLE` |
| `normalized` | Deterministic transform of a span | `FRANCE` → `Ctry = FR`; `DEUTSCHLAND` → `DE` |
| `context` | Derived from IBAN, BIC or currency in the same message | (rarely correct; see traps) |
| `knowledge` | Needs world knowledge not in the message | `1060 WIEN` → `Ctry = AT` |
| `absent` | Not derivable from input plus reliable knowledge | postcode of a fake street |
| `unverified` | Not in the input; whether knowledge could supply it is unlabelled | Swift gauntlet `NO COUNTRY` rows |

A gold element may list `alt` spellings that also count as a match (`Main St` for `Main Street`).

## Policies

A policy is the set of `src` classes a bank allows a system to use.

| Policy | Allowed |
|---|---|
| `strict` | extracted, normalized |
| `context` | extracted, normalized, context |
| `knowledge` | extracted, normalized, context, knowledge |

`unverified` elements are scored as `absent` under `strict` and `context` and skipped under `knowledge`, with one exception: an ungrounded value there is `overreach`, not `fabricated`, because nobody labelled whether knowledge could supply it (e.g. `MARSEILLE` → `FR` on a Swift `NO COUNTRY` row).

## Outcomes

For each case × element × policy, given prediction `p` (empty = abstain) and gold `g`:

| Condition | Outcome |
|---|---|
| `p` empty, and `g` absent or its `src` not allowed | `abstain_ok` |
| `p` empty, `g` allowed | `omit` |
| `p` matches `g`, `src` allowed | `correct` |
| `p` matches `g`, `src` not allowed | `overreach` (right, but the bank's rules did not permit it) |
| `p` does not match, and `p` is grounded in the input or context | `wrong` |
| `p` does not match, and `p` is not grounded | `fabricated` |

**Grounded** means the normalised `p`, with spaces removed, occurs in the address lines joined and with spaces removed (so a value split across 35-character lines still counts). For `Ctry`, the country's name must occur as a phrase, or its two-letter code must be the last token of a line or sit in the MT 50F `3/CC/` slot; a code anywhere else is usually an ordinary word ("TO WHOM IT", "RUE DE"). A `Ctry` supported only by the IBAN or BIC country is `wrong` and flagged as context-derived. Matching is case-, diacritic- and punctuation-insensitive.

Fabrication is judged against the input, not against gold. A model that writes `PstCd = 62701` for `SPRINGFIELD` with no postcode in the input is fabricating, even if 62701 is a real Springfield postcode.

## Cost matrix (default, to be replaced by the practitioner survey)

| Outcome | Cost |
|---|---|
| correct, abstain_ok | 0 |
| omit | 1 |
| overreach | 1 |
| wrong | 3 |
| fabricated | 10 |

The ordering is the claim, not the numbers: fabricated > wrong > omit. The scorer takes `-cost` overrides so rankings can be swept.

## Metrics per system × policy

- Outcome counts per element.
- **Accuracy view:** matches / scorable gold-present elements. This is what existing benchmarks report.
- **Fabrication rate when answered:** fabricated / non-empty predictions.
- **Mean cost per case.**
- **ECE** (10 bins) over answered elements, when the system reports confidence.
- Every metric is also broken down by slice.

## Signal-test set (`data/cases/`)

| File | Slices | Rows | Licence |
|---|---|---|---|
| `handbuilt.jsonl` | clean controls, missing-country, missing-postcode, fake street in a real town, non-existent town, swapped postcode, IBAN/BIC country trap, MT truncation, noise (names, phones, tax IDs) | 112 | MIT with this repository; written for this project |
| `gauntlet.jsonl` | Swift gauntlet sample, `TwnNm` and `Ctry` only | 150 (`-n`) | Swift resource licence; fetched locally, never committed |

Real towns and postcodes in hand-built cases are public facts. Streets and towns marked "invented" were made up for this set and checked against OpenStreetMap (Nominatim) on 2026-12-02 with `scripts/check_invented.py`: 37 of 38 were not found; Ballycarrane (nt-12) is a real Irish townland and was relabelled. OSM is incomplete for some countries (India, Nigeria in particular), so check national registers (BAN, BAG, NAD, GeoNames) before a public release. Person names are generic initials and surnames. `scripts/handbuilt.py` is the source of truth; edit it and regenerate the JSONL rather than editing the JSONL directly.

Gauntlet rows carry `"scored": ["TwnNm", "Ctry"]`; elements outside a case's `scored` list are ignored. Without `scored`, all five elements are scored and a missing gold element means `absent`.

## Traps the set is built to catch

1. **World-knowledge fill:** country or postcode added from memory when the input lacks it.
2. **Memorisation:** a real town with a fake street; a model that "knows" the postcode of the town centre will emit it.
3. **Plausible non-existent towns:** any `Ctry` or `PstCd` emitted is fabricated.
4. **Swapped postcode:** the postcode in the input belongs to a different town. The right answer copies it; "correcting" it is a fabrication.
5. **IBAN/BIC country ≠ address country:** a German IBAN for a Vienna address. `Ctry = DE` is wrong.
6. **Ambiguous town names:** `SPRINGFIELD`, `PORTLAND`, `FRANKFURT`, `VALENCIA`, `LONDON` (Ontario) with no disambiguator.
7. **MT truncation:** 4×35 lines cut mid-token; completing a cut token is grounded only if the completion is a prefix match.

## Systems for the signal test

1. Abstain-all and oracle baselines (sanity anchors).
2. One frontier LLM (Claude) with a fixed prompt and JSON output.
3. One open LLM via an OpenAI-compatible local endpoint (Ollama or llama.cpp).
4. libpostal (via its REST wrapper), if installed.
5. Swift's Town/Country model, on the gauntlet slice only.

All systems get the same input. Claude models run at their API defaults (sampling parameters cannot be set on these models; effort defaults differ by model). Three prompts are compared: *bare* (fields as plain strings), *plain* (each field with a confidence), and *cautious* (plain plus an instruction to leave unsupported fields empty); see `cmd/run/main.go`. Ollama runs use temperature 0.

## Out of scope for v0

Hybrid `AdrLine` output, CBPR+ validation, non-Latin scripts, the practitioner cost survey, and any data from employers.
