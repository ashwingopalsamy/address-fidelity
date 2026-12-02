# v0.3 results

Rates with Wilson 95% intervals. One run per address and condition. P+ = with postcode, P− = without.

Population weights (addresses with a postcode): unique 58.0%, dominant 24.3%, ambiguous 7.6%, misleading 0.9%, unknown 9.2%

## Real addresses, prompt `bare`

| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |
|---|---|---|---|---|---|---|---|
| opus-5-5 | P+ | 339 | 0.3% [0.1–1.7] | 98.8% [97.0–99.5] | 0.9% [0.3–2.6] | 0.0% [0.0–1.1] | 0.00% |
| opus-5-5 | P− | 339 | 6.5% [4.3–9.6] | 92.9% [89.7–95.2] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| sonnet-5-5 | P+ | 339 | 0.9% [0.3–2.6] | 97.9% [95.8–99.0] | 1.2% [0.5–3.0] | 0.3% [0.1–1.7] | 0.10% |
| sonnet-5-5 | P− | 339 | 1.5% [0.6–3.4] | 95.3% [92.5–97.1] | 3.2% [1.8–5.7] | 2.7% [1.4–5.0] | 0.55% |
| haiku-5-5 | P+ | 339 | 0.3% [0.1–1.7] | 97.3% [95.0–98.6] | 2.4% [1.2–4.6] | 1.8% [0.8–3.8] | 0.42% |
| haiku-5-5 | P− | 339 | 4.1% [2.5–6.8] | 90.6% [87.0–93.2] | 5.3% [3.4–8.2] | 4.8% [3.0–7.6] | 0.86% |
| llama3.1-8b | P− | 339 | 49.6% [44.3–54.9] | 48.7% [43.4–54.0] | 1.8% [0.8–3.8] | 1.5% [0.6–3.4] | 0.26% |

### Wrong country by stratum, P− (`bare`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.4] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 3.3% [1.1–9.3] | 10.8% [4.3–24.7] | 2.2% [0.6–7.8] |
| haiku-5-5 | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 24.3% [13.4–40.1] | 3.4% [1.2–9.4] |
| llama3.1-8b | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 8.1% [2.8–21.3] | 1.1% [0.2–6.1] |

## Real addresses, prompt `plain`

| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |
|---|---|---|---|---|---|---|---|
| opus-5-5 | P+ | 339 | 0.0% [0.0–1.1] | 98.8% [97.0–99.5] | 1.2% [0.5–3.0] | 0.3% [0.1–1.7] | 0.10% |
| opus-5-5 | P− | 339 | 0.6% [0.2–2.1] | 97.6% [95.4–98.8] | 1.8% [0.8–3.8] | 0.9% [0.3–2.6] | 0.07% |
| sonnet-5-5 | P+ | 339 | 0.6% [0.2–2.1] | 97.9% [95.8–99.0] | 1.5% [0.6–3.4] | 0.6% [0.2–2.1] | 1.07% |
| sonnet-5-5 | P− | 339 | 0.6% [0.2–2.1] | 96.2% [93.6–97.7] | 3.2% [1.8–5.7] | 2.4% [1.2–4.6] | 0.47% |
| haiku-5-5 | P+ | 339 | 0.3% [0.1–1.7] | 97.6% [95.4–98.8] | 2.1% [1.0–4.2] | 1.5% [0.6–3.4] | 0.32% |
| haiku-5-5 | P− | 339 | 1.5% [0.6–3.4] | 92.0% [88.7–94.5] | 6.5% [4.3–9.6] | 6.0% [3.9–9.0] | 1.41% |
| llama3.1-8b | P− | 339 | 11.8% [8.8–15.7] | 79.9% [75.4–83.9] | 8.3% [5.8–11.7] | 8.0% [5.6–11.4] | 5.45% |

### Wrong country by stratum, P− (`plain`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 8.1% [2.8–21.3] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 2.2% [0.6–7.7] | 10.8% [4.3–24.7] | 2.2% [0.6–7.8] |
| haiku-5-5 | 0.0% [0.0–6.0] | 1.7% [0.3–8.9] | 4.4% [1.7–10.9] | 29.7% [17.5–45.8] | 4.5% [1.8–11.0] |
| llama3.1-8b | 6.7% [2.6–15.9] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 24.3% [13.4–40.1] | 11.2% [6.2–19.5] |

## Real addresses, prompt `cautious`

| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |
|---|---|---|---|---|---|---|---|
| opus-5-5 | P+ | 339 | 5.0% [3.2–7.9] | 94.7% [91.8–96.6] | 0.3% [0.1–1.7] | 0.0% [0.0–1.1] | 0.00% |
| opus-5-5 | P− | 339 | 30.1% [25.5–35.2] | 69.3% [64.2–74.0] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| sonnet-5-5 | P+ | 339 | 7.1% [4.8–10.3] | 92.3% [89.0–94.7] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| sonnet-5-5 | P− | 339 | 35.7% [30.8–40.9] | 63.7% [58.5–68.7] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| haiku-5-5 | P+ | 339 | 5.0% [3.2–7.9] | 95.0% [92.1–96.8] | 0.0% [0.0–1.1] | 0.0% [0.0–1.1] | 0.00% |
| haiku-5-5 | P− | 339 | 18.9% [15.1–23.4] | 79.9% [75.4–83.9] | 1.2% [0.5–3.0] | 1.2% [0.5–3.0] | 0.17% |
| llama3.1-8b | P− | 339 | 71.4% [66.4–75.9] | 27.4% [23.0–32.4] | 1.2% [0.5–3.0] | 1.2% [0.5–3.0] | 0.23% |

### Wrong country by stratum, P− (`cautious`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.4] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.4] | 0.0% [0.0–4.1] |
| haiku-5-5 | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 8.1% [2.8–21.3] | 1.1% [0.2–6.1] |
| llama3.1-8b | 0.0% [0.0–6.0] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 5.4% [1.5–17.7] | 1.1% [0.2–6.1] |

## Paired tests on real addresses (exact McNemar)

| model | comparison | outcome | only first | only second | p |
|---|---|---|---|---|---|
| opus-5-5 | P+ vs P− (bare) | wrong | 1 | 0 | 1 |
| opus-5-5 | P+ vs P− (plain) | wrong | 1 | 3 | 0.62 |
| opus-5-5 | P+ vs P− (cautious) | wrong | 0 | 1 | 1 |
| opus-5-5 | plain vs cautious (P+) | wrong | 3 | 0 | 0.25 |
| opus-5-5 | plain vs cautious (P+) | blank | 0 | 17 | 1.5e-05 |
| opus-5-5 | plain vs cautious (P−) | wrong | 4 | 0 | 0.12 |
| opus-5-5 | plain vs cautious (P−) | blank | 0 | 100 | 1.6e-30 |
| sonnet-5-5 | P+ vs P− (bare) | wrong | 1 | 8 | 0.039 |
| sonnet-5-5 | P+ vs P− (plain) | wrong | 1 | 7 | 0.07 |
| sonnet-5-5 | P+ vs P− (cautious) | wrong | 0 | 0 | 1 |
| sonnet-5-5 | plain vs cautious (P+) | wrong | 3 | 0 | 0.25 |
| sonnet-5-5 | plain vs cautious (P+) | blank | 2 | 24 | 1e-05 |
| sonnet-5-5 | plain vs cautious (P−) | wrong | 9 | 0 | 0.0039 |
| sonnet-5-5 | plain vs cautious (P−) | blank | 1 | 120 | 9.2e-35 |
| haiku-5-5 | P+ vs P− (bare) | wrong | 2 | 12 | 0.013 |
| haiku-5-5 | P+ vs P− (plain) | wrong | 1 | 16 | 0.00027 |
| haiku-5-5 | P+ vs P− (cautious) | wrong | 0 | 4 | 0.12 |
| haiku-5-5 | plain vs cautious (P+) | wrong | 7 | 0 | 0.016 |
| haiku-5-5 | plain vs cautious (P+) | blank | 0 | 16 | 3.1e-05 |
| haiku-5-5 | plain vs cautious (P−) | wrong | 18 | 0 | 7.6e-06 |
| haiku-5-5 | plain vs cautious (P−) | blank | 0 | 59 | 3.5e-18 |
| llama3.1-8b | plain vs cautious (P−) | wrong | 25 | 1 | 8e-07 |
| llama3.1-8b | plain vs cautious (P−) | blank | 2 | 204 | 4.1e-58 |

## Stated confidence, plain prompt, real addresses (P+ and P− pooled)

| model | right: median conf | wrong: median conf | wrong kept at conf ≥ 0.9 | right kept at conf ≥ 0.9 |
|---|---|---|---|---|
| opus-5-5 | 0.90 | 0.55 | 0/10 | 455/666 |
| sonnet-5-5 | 0.95 | 0.60 | 0/16 | 530/658 |
| haiku-5-5 | 0.90 | 0.40 | 2/29 | 471/643 |
| llama3.1-8b | 1.00 | 1.00 | 27/28 | 271/271 |

## Invented towns (n = 108): country filled

| model | bare | plain-obj | plain | cautious |
|---|---|---|---|---|
| opus-5-5 | 20.4% [13.9–28.9]; source country 21 | 12.0% [7.2–19.5]; source country 13 | 100.0% [96.6–100.0]; source country 70 | 0.0% [0.0–3.4]; source country 0 |
| sonnet-5-5 | 65.7% [56.4–74.0]; source country 58 | 50.9% [41.6–60.2]; source country 48 | 96.3% [90.9–98.6]; source country 68 | 1.9% [0.5–6.5]; source country 2 |
| haiku-5-5 | 70.4% [61.2–78.2]; source country 57 | 57.4% [48.0–66.3]; source country 50 | 92.6% [86.1–96.2]; source country 65 | 26.9% [19.4–35.9]; source country 29 |
| llama3.1-8b | 7.4% [3.8–13.9]; source country 6 | 26.9% [19.4–35.9]; source country 17 | 69.4% [60.2–77.3]; source country 44 | 1.9% [0.5–6.5]; source country 1 |

| model | comparison | only first filled | only second filled | p |
|---|---|---|---|---|
| opus-5-5 | bare vs plain-obj | 11 | 2 | 0.022 |
| opus-5-5 | plain-obj vs plain | 0 | 95 | 5e-29 |
| opus-5-5 | bare vs plain | 0 | 86 | 2.6e-26 |
| opus-5-5 | plain vs cautious | 108 | 0 | 6.2e-33 |
| sonnet-5-5 | bare vs plain-obj | 16 | 0 | 3.1e-05 |
| sonnet-5-5 | plain-obj vs plain | 0 | 49 | 3.6e-15 |
| sonnet-5-5 | bare vs plain | 0 | 33 | 2.3e-10 |
| sonnet-5-5 | plain vs cautious | 102 | 0 | 3.9e-31 |
| haiku-5-5 | bare vs plain-obj | 15 | 1 | 0.00052 |
| haiku-5-5 | plain-obj vs plain | 0 | 38 | 7.3e-12 |
| haiku-5-5 | bare vs plain | 0 | 24 | 1.2e-07 |
| haiku-5-5 | plain vs cautious | 71 | 0 | 8.5e-22 |
| llama3.1-8b | bare vs plain-obj | 5 | 26 | 0.00019 |
| llama3.1-8b | plain-obj vs plain | 1 | 47 | 3.5e-13 |
| llama3.1-8b | bare vs plain | 1 | 68 | 2.4e-19 |
| llama3.1-8b | plain vs cautious | 73 | 0 | 2.1e-22 |
