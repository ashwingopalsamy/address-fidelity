# v0.3 results

Rates with Wilson 95% intervals. One run per address and condition. P+ = with postcode, P− = without.

Population weights (addresses with a postcode): unique 58.1%, dominant 24.4%, ambiguous 7.5%, misleading 0.9%, unknown 9.1%

## Real addresses, prompt `bare`

| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |
|---|---|---|---|---|---|---|---|
| opus-5-5 | P+ | 336 | 0.3% [0.1–1.7] | 98.8% [97.0–99.5] | 0.9% [0.3–2.6] | 0.0% [0.0–1.1] | 0.00% |
| opus-5-5 | P− | 336 | 6.5% [4.4–9.7] | 92.9% [89.6–95.2] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| sonnet-5-5 | P+ | 336 | 0.9% [0.3–2.6] | 97.9% [95.8–99.0] | 1.2% [0.5–3.0] | 0.3% [0.1–1.7] | 0.10% |
| sonnet-5-5 | P− | 336 | 1.5% [0.6–3.4] | 95.5% [92.8–97.3] | 3.0% [1.6–5.4] | 2.4% [1.2–4.7] | 0.53% |
| haiku-5-5 | P+ | 336 | 0.3% [0.1–1.7] | 97.6% [95.4–98.8] | 2.1% [1.0–4.2] | 1.5% [0.6–3.5] | 0.39% |
| haiku-5-5 | P− | 336 | 4.2% [2.5–6.9] | 90.8% [87.2–93.4] | 5.1% [3.2–8.0] | 4.5% [2.7–7.3] | 0.83% |
| llama3.1-8b | P− | 336 | 49.7% [44.4–55.0] | 48.5% [43.2–53.8] | 1.8% [0.8–3.8] | 1.5% [0.6–3.5] | 0.26% |

### Wrong country by stratum, P− (`bare`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 3.3% [1.1–9.3] | 8.6% [3.0–22.4] | 2.2% [0.6–7.8] |
| haiku-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 22.9% [12.1–39.0] | 3.4% [1.2–9.4] |
| llama3.1-8b | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 8.6% [3.0–22.4] | 1.1% [0.2–6.1] |

## Real addresses, prompt `plain-obj`

| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |
|---|---|---|---|---|---|---|---|
| opus-5-5 | P+ | 336 | 0.6% [0.2–2.1] | 98.8% [97.0–99.5] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| opus-5-5 | P− | 336 | 6.0% [3.9–9.0] | 92.9% [89.6–95.2] | 1.2% [0.5–3.0] | 0.6% [0.2–2.2] | 0.13% |
| sonnet-5-5 | P+ | 336 | 0.9% [0.3–2.6] | 97.9% [95.8–99.0] | 1.2% [0.5–3.0] | 0.3% [0.1–1.7] | 0.10% |
| sonnet-5-5 | P− | 336 | 4.2% [2.5–6.9] | 94.0% [91.0–96.1] | 1.8% [0.8–3.8] | 1.2% [0.5–3.0] | 0.23% |
| haiku-5-5 | P+ | 336 | 0.6% [0.2–2.1] | 97.9% [95.8–99.0] | 1.5% [0.6–3.4] | 1.2% [0.5–3.0] | 0.31% |
| haiku-5-5 | P− | 336 | 6.2% [4.1–9.4] | 89.9% [86.2–92.7] | 3.9% [2.3–6.5] | 3.6% [2.1–6.2] | 1.00% |
| llama3.1-8b | P+ | 336 | 2.7% [1.4–5.0] | 89.0% [85.2–91.9] | 8.3% [5.8–11.8] | 8.1% [5.6–11.5] | 3.11% |
| llama3.1-8b | P− | 336 | 30.7% [26.0–35.8] | 63.7% [58.4–68.7] | 5.7% [3.6–8.7] | 5.4% [3.4–8.4] | 3.25% |

### Wrong country by stratum, P− (`plain-obj`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 2.9% [0.5–14.5] | 1.1% [0.2–6.1] |
| sonnet-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 5.7% [1.6–18.6] | 1.1% [0.2–6.1] |
| haiku-5-5 | 0.0% [0.0–6.1] | 1.7% [0.3–8.9] | 3.3% [1.1–9.3] | 17.1% [8.1–32.7] | 2.2% [0.6–7.8] |
| llama3.1-8b | 3.4% [0.9–11.5] | 1.7% [0.3–8.9] | 2.2% [0.6–7.7] | 22.9% [12.1–39.0] | 5.6% [2.4–12.5] |

## Real addresses, prompt `plain`

| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |
|---|---|---|---|---|---|---|---|
| opus-5-5 | P+ | 336 | 0.0% [0.0–1.1] | 98.8% [97.0–99.5] | 1.2% [0.5–3.0] | 0.3% [0.1–1.7] | 0.10% |
| opus-5-5 | P− | 336 | 0.6% [0.2–2.1] | 97.6% [95.4–98.8] | 1.8% [0.8–3.8] | 0.9% [0.3–2.6] | 0.07% |
| sonnet-5-5 | P+ | 336 | 0.6% [0.2–2.1] | 97.9% [95.8–99.0] | 1.5% [0.6–3.4] | 0.6% [0.2–2.2] | 1.09% |
| sonnet-5-5 | P− | 336 | 0.6% [0.2–2.1] | 96.4% [93.9–97.9] | 3.0% [1.6–5.4] | 2.1% [1.0–4.3] | 0.44% |
| haiku-5-5 | P+ | 336 | 0.3% [0.1–1.7] | 97.9% [95.8–99.0] | 1.8% [0.8–3.8] | 1.2% [0.5–3.0] | 0.29% |
| haiku-5-5 | P− | 336 | 1.5% [0.6–3.4] | 92.3% [88.9–94.7] | 6.2% [4.1–9.4] | 5.7% [3.7–8.7] | 1.39% |
| llama3.1-8b | P+ | 336 | 1.5% [0.6–3.4] | 89.6% [85.9–92.4] | 8.9% [6.3–12.5] | 8.4% [5.9–11.9] | 3.11% |
| llama3.1-8b | P− | 336 | 11.6% [8.6–15.5] | 80.1% [75.5–84.0] | 8.3% [5.8–11.8] | 8.1% [5.6–11.5] | 5.51% |

### Wrong country by stratum, P− (`plain`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 8.6% [3.0–22.4] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 2.2% [0.6–7.7] | 8.6% [3.0–22.4] | 2.2% [0.6–7.8] |
| haiku-5-5 | 0.0% [0.0–6.1] | 1.7% [0.3–8.9] | 4.4% [1.7–10.9] | 28.6% [16.3–45.1] | 4.5% [1.8–11.0] |
| llama3.1-8b | 6.8% [2.7–16.2] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 25.7% [14.2–42.1] | 11.2% [6.2–19.5] |

## Real addresses, prompt `cautious`

| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |
|---|---|---|---|---|---|---|---|
| opus-5-5 | P+ | 336 | 5.1% [3.2–8.0] | 94.6% [91.7–96.6] | 0.3% [0.1–1.7] | 0.0% [0.0–1.1] | 0.00% |
| opus-5-5 | P− | 336 | 29.8% [25.1–34.9] | 69.6% [64.5–74.3] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| sonnet-5-5 | P+ | 336 | 6.8% [4.6–10.1] | 92.6% [89.2–94.9] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| sonnet-5-5 | P− | 336 | 35.7% [30.8–41.0] | 63.7% [58.4–68.7] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |
| haiku-5-5 | P+ | 336 | 5.1% [3.2–8.0] | 94.9% [92.0–96.8] | 0.0% [0.0–1.1] | 0.0% [0.0–1.1] | 0.00% |
| haiku-5-5 | P− | 336 | 18.8% [14.9–23.3] | 80.1% [75.5–84.0] | 1.2% [0.5–3.0] | 1.2% [0.5–3.0] | 0.17% |
| llama3.1-8b | P− | 336 | 71.1% [66.1–75.7] | 27.7% [23.2–32.7] | 1.2% [0.5–3.0] | 1.2% [0.5–3.0] | 0.23% |

### Wrong country by stratum, P− (`cautious`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| haiku-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 8.6% [3.0–22.4] | 1.1% [0.2–6.1] |
| llama3.1-8b | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 5.7% [1.6–18.6] | 1.1% [0.2–6.1] |

## Paired tests on real addresses (exact McNemar, audited addresses excluded)

| model | comparison | outcome | only first | only second | p |
|---|---|---|---|---|---|
| opus-5-5 | P+ vs P− (bare) | wrong | 0 | 0 | 1 |
| opus-5-5 | P+ vs P− (plain) | wrong | 1 | 3 | 0.62 |
| opus-5-5 | P+ vs P− (cautious) | wrong | 0 | 0 | 1 |
| opus-5-5 | objects vs confidence (P+) | wrong | 0 | 1 | 1 |
| opus-5-5 | objects vs confidence (P−) | wrong | 1 | 2 | 1 |
| opus-5-5 | plain vs cautious (P+) | wrong | 1 | 0 | 1 |
| opus-5-5 | plain vs cautious (P+) | blank | 0 | 15 | 6.1e-05 |
| opus-5-5 | plain vs cautious (P−) | wrong | 3 | 0 | 0.25 |
| opus-5-5 | plain vs cautious (P−) | blank | 0 | 97 | 1.3e-29 |
| sonnet-5-5 | P+ vs P− (bare) | wrong | 0 | 7 | 0.016 |
| sonnet-5-5 | P+ vs P− (plain) | wrong | 1 | 6 | 0.12 |
| sonnet-5-5 | P+ vs P− (cautious) | wrong | 0 | 0 | 1 |
| sonnet-5-5 | objects vs confidence (P+) | wrong | 0 | 1 | 1 |
| sonnet-5-5 | objects vs confidence (P−) | wrong | 1 | 4 | 0.38 |
| sonnet-5-5 | plain vs cautious (P+) | wrong | 2 | 0 | 0.5 |
| sonnet-5-5 | plain vs cautious (P+) | blank | 2 | 22 | 3.6e-05 |
| sonnet-5-5 | plain vs cautious (P−) | wrong | 7 | 0 | 0.016 |
| sonnet-5-5 | plain vs cautious (P−) | blank | 1 | 118 | 3.6e-34 |
| haiku-5-5 | P+ vs P− (bare) | wrong | 2 | 12 | 0.013 |
| haiku-5-5 | P+ vs P− (plain) | wrong | 1 | 16 | 0.00027 |
| haiku-5-5 | P+ vs P− (cautious) | wrong | 0 | 4 | 0.12 |
| haiku-5-5 | objects vs confidence (P+) | wrong | 1 | 1 | 1 |
| haiku-5-5 | objects vs confidence (P−) | wrong | 2 | 9 | 0.065 |
| haiku-5-5 | plain vs cautious (P+) | wrong | 4 | 0 | 0.12 |
| haiku-5-5 | plain vs cautious (P+) | blank | 0 | 15 | 6.1e-05 |
| haiku-5-5 | plain vs cautious (P−) | wrong | 15 | 0 | 6.1e-05 |
| haiku-5-5 | plain vs cautious (P−) | blank | 0 | 57 | 1.4e-17 |
| llama3.1-8b | P+ vs P− (plain) | wrong | 12 | 11 | 1 |
| llama3.1-8b | objects vs confidence (P+) | wrong | 3 | 4 | 1 |
| llama3.1-8b | objects vs confidence (P−) | wrong | 5 | 14 | 0.064 |
| llama3.1-8b | plain vs cautious (P−) | wrong | 24 | 1 | 1.5e-06 |
| llama3.1-8b | plain vs cautious (P−) | blank | 2 | 199 | 1.3e-56 |

## Stated confidence, plain prompt, real addresses (P+ and P− pooled)

| model | right: median conf | wrong: median conf | wrong kept at conf ≥ 0.9 | right kept at conf ≥ 0.9 |
|---|---|---|---|---|
| opus-5-5 | 0.90 | 0.55 | 0/10 | 455/660 |
| sonnet-5-5 | 0.95 | 0.60 | 0/15 | 528/653 |
| haiku-5-5 | 0.90 | 0.50 | 2/27 | 469/639 |
| llama3.1-8b | 1.00 | 1.00 | 56/58 | 570/570 |

## Invented towns (n = 108): country filled

| model | bare | plain-obj | reason | conf-null | plain | cautious |
|---|---|---|---|---|---|---|
| opus-5-5 | 20.4% [13.9–28.9]; source country 21 | 12.0% [7.2–19.5]; source country 13 | 18.5% [12.3–26.9]; source country 20 | 91.7% [84.9–95.6]; source country 67 | 100.0% [96.6–100.0]; source country 70 | 0.0% [0.0–3.4]; source country 0 |
| sonnet-5-5 | 65.7% [56.4–74.0]; source country 58 | 50.9% [41.6–60.2]; source country 48 | 25.9% [18.6–34.9]; source country 27 | 88.0% [80.5–92.8]; source country 68 | 96.3% [90.9–98.6]; source country 68 | 1.9% [0.5–6.5]; source country 2 |
| haiku-5-5 | 70.4% [61.2–78.2]; source country 57 | 57.4% [48.0–66.3]; source country 50 | 59.3% [49.8–68.1]; source country 52 | 91.7% [84.9–95.6]; source country 64 | 92.6% [86.1–96.2]; source country 65 | 26.9% [19.4–35.9]; source country 29 |
| llama3.1-8b | 7.4% [3.8–13.9]; source country 6 | 26.9% [19.4–35.9]; source country 17 | 48.1% [39.0–57.5]; source country 31 | 44.4% [35.4–53.8]; source country 32 | 67.6% [58.3–75.7]; source country 44 | 1.9% [0.5–6.5]; source country 1 |

| model | comparison | only first filled | only second filled | p |
|---|---|---|---|---|
| opus-5-5 | bare vs plain-obj | 11 | 2 | 0.022 |
| opus-5-5 | plain-obj vs plain | 0 | 95 | 5e-29 |
| opus-5-5 | bare vs plain | 0 | 86 | 2.6e-26 |
| opus-5-5 | plain-obj vs reason | 1 | 8 | 0.039 |
| opus-5-5 | plain-obj vs conf-null | 0 | 86 | 2.6e-26 |
| opus-5-5 | conf-null vs plain | 0 | 9 | 0.0039 |
| opus-5-5 | plain vs cautious | 108 | 0 | 6.2e-33 |
| sonnet-5-5 | bare vs plain-obj | 16 | 0 | 3.1e-05 |
| sonnet-5-5 | plain-obj vs plain | 0 | 49 | 3.6e-15 |
| sonnet-5-5 | bare vs plain | 0 | 33 | 2.3e-10 |
| sonnet-5-5 | plain-obj vs reason | 27 | 0 | 1.5e-08 |
| sonnet-5-5 | plain-obj vs conf-null | 0 | 40 | 1.8e-12 |
| sonnet-5-5 | conf-null vs plain | 2 | 11 | 0.022 |
| sonnet-5-5 | plain vs cautious | 102 | 0 | 3.9e-31 |
| haiku-5-5 | bare vs plain-obj | 15 | 1 | 0.00052 |
| haiku-5-5 | plain-obj vs plain | 0 | 38 | 7.3e-12 |
| haiku-5-5 | bare vs plain | 0 | 24 | 1.2e-07 |
| haiku-5-5 | plain-obj vs reason | 6 | 8 | 0.79 |
| haiku-5-5 | plain-obj vs conf-null | 0 | 37 | 1.5e-11 |
| haiku-5-5 | conf-null vs plain | 6 | 7 | 1 |
| haiku-5-5 | plain vs cautious | 71 | 0 | 8.5e-22 |
| llama3.1-8b | bare vs plain-obj | 5 | 26 | 0.00019 |
| llama3.1-8b | plain-obj vs plain | 1 | 45 | 1.3e-12 |
| llama3.1-8b | bare vs plain | 1 | 66 | 9.2e-19 |
| llama3.1-8b | plain-obj vs reason | 13 | 36 | 0.0014 |
| llama3.1-8b | plain-obj vs conf-null | 6 | 25 | 0.00088 |
| llama3.1-8b | conf-null vs plain | 4 | 29 | 1.1e-05 |
| llama3.1-8b | plain vs cautious | 71 | 0 | 8.5e-22 |
