# v0.3 results

Rates with Wilson 95% intervals. One run per address and condition. P+ = with postcode, P− = without.

Population weights (addresses with a postcode): unique 58.1%, dominant 24.3%, ambiguous 7.5%, misleading 0.9%, unknown 9.2%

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
| qwen3-14b | P− | 336 | 80.4% [75.8–84.3] | 19.3% [15.5–23.9] | 0.3% [0.1–1.7] | 0.3% [0.1–1.7] | 0.08% |
| gemma4-12b | P− | 336 | 8.9% [6.3–12.5] | 83.0% [78.7–86.7] | 8.0% [5.6–11.4] | 8.1% [5.6–11.5] | 4.02% |
| oc-deepseek-v4.1-flash | P− | 336 | 1.8% [0.8–3.8] | 94.6% [91.7–96.6] | 3.6% [2.1–6.1] | 3.0% [1.6–5.4] | 0.50% |
| oc-glm-5.3-flash | P− | 336 | 6.5% [4.4–9.7] | 90.2% [86.5–92.9] | 3.3% [1.8–5.8] | 2.7% [1.4–5.1] | 0.49% |
| oc-qwen3.8-flash | P− | 336 | 0.3% [0.1–1.7] | 92.0% [88.6–94.4] | 7.7% [5.3–11.1] | 7.2% [4.9–10.5] | 2.48% |
| oc-mimo-v2.6-flash | P− | 336 | 7.7% [5.3–11.1] | 89.3% [85.5–92.2] | 3.0% [1.6–5.4] | 2.4% [1.2–4.7] | 0.51% |
| oc-hy4-flash | P− | 336 | 0.3% [0.1–1.7] | 95.8% [93.1–97.5] | 3.9% [2.3–6.5] | 3.0% [1.6–5.4] | 0.63% |
| oc-minimax-m3.1-flash | P− | 336 | 1.8% [0.8–3.8] | 89.6% [85.9–92.4] | 8.6% [6.1–12.1] | 8.1% [5.6–11.5] | 3.49% |
| oc-gpt-6-luna | P− | 336 | 3.6% [2.1–6.1] | 94.0% [91.0–96.1] | 2.4% [1.2–4.6] | 2.1% [1.0–4.3] | 0.38% |

### Wrong country by stratum, P− (`bare`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 3.3% [1.1–9.3] | 8.6% [3.0–22.4] | 2.2% [0.6–7.8] |
| haiku-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 22.9% [12.1–39.0] | 3.4% [1.2–9.4] |
| llama3.1-8b | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 8.6% [3.0–22.4] | 1.1% [0.2–6.1] |
| qwen3-14b | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| gemma4-12b | 3.4% [0.9–11.5] | 1.7% [0.3–8.9] | 11.1% [6.1–19.3] | 22.9% [12.1–39.0] | 6.7% [3.1–13.9] |
| oc-deepseek-v4.1-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 3.3% [1.1–9.3] | 17.1% [8.1–32.7] | 1.1% [0.2–6.1] |
| oc-glm-5.3-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 2.2% [0.6–7.7] | 14.3% [6.3–29.4] | 2.2% [0.6–7.8] |
| oc-qwen3.8-flash | 1.7% [0.3–9.0] | 0.0% [0.0–6.0] | 8.9% [4.6–16.6] | 25.7% [14.2–42.1] | 6.7% [3.1–13.9] |
| oc-mimo-v2.6-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 8.6% [3.0–22.4] | 1.1% [0.2–6.1] |
| oc-hy4-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 11.4% [4.5–26.0] | 2.2% [0.6–7.8] |
| oc-minimax-m3.1-flash | 3.4% [0.9–11.5] | 0.0% [0.0–6.0] | 5.6% [2.4–12.4] | 34.3% [20.8–50.8] | 9.0% [4.6–16.7] |
| oc-gpt-6-luna | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 11.4% [4.5–26.0] | 2.2% [0.6–7.8] |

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
| qwen3-14b | P+ | 336 | 6.5% [4.4–9.7] | 90.5% [86.9–93.2] | 3.0% [1.6–5.4] | 3.0% [1.6–5.4] | 0.67% |
| qwen3-14b | P− | 336 | 79.8% [75.1–83.7] | 20.2% [16.3–24.9] | 0.0% [0.0–1.1] | 0.0% [0.0–1.1] | 0.00% |
| gemma4-12b | P+ | 336 | 1.2% [0.5–3.0] | 88.7% [84.9–91.6] | 10.1% [7.3–13.8] | 9.9% [7.1–13.6] | 4.00% |
| gemma4-12b | P− | 336 | 3.0% [1.6–5.4] | 86.3% [82.2–89.6] | 10.7% [7.8–14.5] | 10.8% [7.9–14.6] | 6.59% |
| fable-5-2 | P− | 336 | 3.9% [2.3–6.5] | 95.5% [92.8–97.3] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |

### Wrong country by stratum, P− (`plain-obj`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 2.9% [0.5–14.5] | 1.1% [0.2–6.1] |
| sonnet-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 5.7% [1.6–18.6] | 1.1% [0.2–6.1] |
| haiku-5-5 | 0.0% [0.0–6.1] | 1.7% [0.3–8.9] | 3.3% [1.1–9.3] | 17.1% [8.1–32.7] | 2.2% [0.6–7.8] |
| llama3.1-8b | 3.4% [0.9–11.5] | 1.7% [0.3–8.9] | 2.2% [0.6–7.7] | 22.9% [12.1–39.0] | 5.6% [2.4–12.5] |
| qwen3-14b | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| gemma4-12b | 6.8% [2.7–16.2] | 1.7% [0.3–8.9] | 13.3% [7.8–21.9] | 25.7% [14.2–42.1] | 11.2% [6.2–19.5] |
| fable-5-2 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |

## Real addresses, prompt `plain`

| model | cond | n | blank | right | wrong | wrong, excl. audited | wrong excl. audited, reweighted to population |
|---|---|---|---|---|---|---|---|
| opus-5-5 | P+ | 336 | 0.0% [0.0–1.1] | 98.8% [97.0–99.5] | 1.2% [0.5–3.0] | 0.3% [0.1–1.7] | 0.10% |
| opus-5-5 | P− | 336 | 0.6% [0.2–2.1] | 97.6% [95.4–98.8] | 1.8% [0.8–3.8] | 0.9% [0.3–2.6] | 0.07% |
| sonnet-5-5 | P+ | 336 | 0.6% [0.2–2.1] | 97.9% [95.8–99.0] | 1.5% [0.6–3.4] | 0.6% [0.2–2.2] | 1.09% |
| sonnet-5-5 | P− | 336 | 0.6% [0.2–2.1] | 96.4% [93.9–97.9] | 3.0% [1.6–5.4] | 2.1% [1.0–4.3] | 0.44% |
| haiku-5-5 | P+ | 336 | 0.3% [0.1–1.7] | 97.9% [95.8–99.0] | 1.8% [0.8–3.8] | 1.2% [0.5–3.0] | 0.29% |
| haiku-5-5 | P− | 336 | 1.5% [0.6–3.4] | 92.3% [88.9–94.7] | 6.2% [4.1–9.4] | 5.7% [3.7–8.7] | 1.39% |
| llama3.1-8b | P+ | 336 | 1.5% [0.6–3.4] | 89.6% [85.9–92.4] | 8.9% [6.3–12.5] | 8.4% [5.9–11.9] | 3.12% |
| llama3.1-8b | P− | 336 | 11.6% [8.6–15.5] | 80.1% [75.5–84.0] | 8.3% [5.8–11.8] | 8.1% [5.6–11.5] | 5.52% |
| qwen3-14b | P+ | 336 | 0.6% [0.2–2.1] | 93.8% [90.6–95.9] | 5.7% [3.6–8.7] | 5.1% [3.2–8.0] | 1.01% |
| qwen3-14b | P− | 336 | 12.5% [9.4–16.5] | 83.0% [78.7–86.7] | 4.5% [2.7–7.2] | 4.5% [2.7–7.3] | 1.85% |
| gemma4-12b | P+ | 336 | 1.8% [0.8–3.8] | 90.5% [86.9–93.2] | 7.7% [5.3–11.1] | 7.5% [5.1–10.8] | 2.57% |
| gemma4-12b | P− | 336 | 4.2% [2.5–6.9] | 86.0% [81.9–89.3] | 9.8% [7.1–13.5] | 9.9% [7.1–13.6] | 4.40% |
| fable-5-2 | P− | 336 | 0.0% [0.0–1.1] | 98.5% [96.6–99.4] | 1.5% [0.6–3.4] | 0.9% [0.3–2.6] | 1.09% |
| oc-deepseek-v4.1-flash | P− | 336 | 0.3% [0.1–1.7] | 95.5% [92.8–97.3] | 4.2% [2.5–6.9] | 3.3% [1.9–5.8] | 0.66% |
| oc-glm-5.3-flash | P− | 336 | 1.2% [0.5–3.0] | 94.9% [92.0–96.8] | 3.9% [2.3–6.5] | 3.3% [1.9–5.8] | 1.48% |
| oc-qwen3.8-flash | P− | 336 | 0.9% [0.3–2.6] | 92.0% [88.6–94.4] | 7.1% [4.8–10.4] | 6.9% [4.6–10.2] | 2.28% |
| oc-mimo-v2.6-flash | P− | 336 | 5.4% [3.4–8.3] | 89.9% [86.2–92.7] | 4.8% [3.0–7.6] | 4.5% [2.7–7.3] | 0.97% |
| oc-hy4-flash | P− | 336 | 0.6% [0.2–2.1] | 94.9% [92.0–96.8] | 4.5% [2.7–7.2] | 3.6% [2.1–6.2] | 0.74% |
| oc-minimax-m3.1-flash | P− | 336 | 0.3% [0.1–1.7] | 91.4% [87.9–93.9] | 8.3% [5.8–11.8] | 7.8% [5.4–11.2] | 4.26% |
| oc-gpt-6-luna | P− | 336 | 5.7% [3.6–8.7] | 91.7% [88.2–94.2] | 2.7% [1.4–5.0] | 2.1% [1.0–4.3] | 0.56% |

### Wrong country by stratum, P− (`plain`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 8.6% [3.0–22.4] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 2.2% [0.6–7.7] | 8.6% [3.0–22.4] | 2.2% [0.6–7.8] |
| haiku-5-5 | 0.0% [0.0–6.1] | 1.7% [0.3–8.9] | 4.4% [1.7–10.9] | 28.6% [16.3–45.1] | 4.5% [1.8–11.0] |
| llama3.1-8b | 6.8% [2.7–16.2] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 25.7% [14.2–42.1] | 11.2% [6.2–19.5] |
| qwen3-14b | 1.7% [0.3–9.0] | 0.0% [0.0–6.0] | 5.6% [2.4–12.4] | 17.1% [8.1–32.7] | 3.4% [1.2–9.4] |
| gemma4-12b | 3.4% [0.9–11.5] | 1.7% [0.3–8.9] | 15.6% [9.5–24.4] | 28.6% [16.3–45.1] | 6.7% [3.1–13.9] |
| fable-5-2 | 1.7% [0.3–9.0] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 2.9% [0.5–14.5] | 0.0% [0.0–4.1] |
| oc-deepseek-v4.1-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 14.3% [6.3–29.4] | 2.2% [0.6–7.8] |
| oc-glm-5.3-flash | 1.7% [0.3–9.0] | 0.0% [0.0–6.0] | 3.3% [1.1–9.3] | 17.1% [8.1–32.7] | 1.1% [0.2–6.1] |
| oc-qwen3.8-flash | 1.7% [0.3–9.0] | 0.0% [0.0–6.0] | 10.0% [5.4–17.9] | 28.6% [16.3–45.1] | 3.4% [1.2–9.4] |
| oc-mimo-v2.6-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 5.6% [2.4–12.4] | 17.1% [8.1–32.7] | 4.5% [1.8–11.0] |
| oc-hy4-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 5.6% [2.4–12.4] | 14.3% [6.3–29.4] | 2.2% [0.6–7.8] |
| oc-minimax-m3.1-flash | 5.1% [1.7–13.9] | 0.0% [0.0–6.0] | 6.7% [3.1–13.8] | 34.3% [20.8–50.8] | 5.6% [2.4–12.5] |
| oc-gpt-6-luna | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 4.4% [1.7–10.9] | 2.9% [0.5–14.5] | 2.2% [0.6–7.8] |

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
| qwen3-14b | P− | 336 | 64.0% [58.7–68.9] | 36.0% [31.1–41.3] | 0.0% [0.0–1.1] | 0.0% [0.0–1.1] | 0.00% |
| gemma4-12b | P− | 336 | 28.6% [24.0–33.6] | 69.3% [64.2–74.0] | 2.1% [1.0–4.2] | 2.1% [1.0–4.3] | 0.42% |
| oc-deepseek-v4.1-flash | P− | 336 | 33.3% [28.5–38.5] | 66.1% [60.9–70.9] | 0.6% [0.2–2.1] | 0.6% [0.2–2.2] | 0.05% |
| oc-glm-5.3-flash | P− | 336 | 14.9% [11.5–19.1] | 83.3% [79.0–86.9] | 1.8% [0.8–3.8] | 1.5% [0.6–3.5] | 0.20% |
| oc-qwen3.8-flash | P− | 336 | 47.0% [41.8–52.4] | 51.8% [46.5–57.1] | 1.2% [0.5–3.0] | 1.2% [0.5–3.0] | 1.12% |
| oc-mimo-v2.6-flash | P− | 336 | 33.9% [29.1–39.1] | 65.5% [60.2–70.4] | 0.6% [0.2–2.1] | 0.3% [0.1–1.7] | 0.02% |
| oc-hy4-flash | P− | 336 | 47.9% [42.6–53.3] | 51.8% [46.5–57.1] | 0.3% [0.1–1.7] | 0.0% [0.0–1.1] | 0.00% |
| oc-minimax-m3.1-flash | P− | 336 | 10.1% [7.3–13.8] | 83.9% [79.6–87.5] | 6.0% [3.9–9.0] | 5.7% [3.7–8.7] | 3.03% |
| oc-gpt-6-luna | P− | 336 | 25.0% [20.7–29.9] | 74.4% [69.5–78.8] | 0.6% [0.2–2.1] | 0.0% [0.0–1.1] | 0.00% |

### Wrong country by stratum, P− (`cautious`), audited addresses excluded

| model | unique | dominant | ambiguous | misleading | unknown |
|---|---|---|---|---|---|
| opus-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| sonnet-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| haiku-5-5 | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 8.6% [3.0–22.4] | 1.1% [0.2–6.1] |
| llama3.1-8b | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 5.7% [1.6–18.6] | 1.1% [0.2–6.1] |
| qwen3-14b | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| gemma4-12b | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 3.3% [1.1–9.3] | 8.6% [3.0–22.4] | 1.1% [0.2–6.1] |
| oc-deepseek-v4.1-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 5.7% [1.6–18.6] | 0.0% [0.0–4.1] |
| oc-glm-5.3-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 11.4% [4.5–26.0] | 1.1% [0.2–6.1] |
| oc-qwen3.8-flash | 1.7% [0.3–9.0] | 0.0% [0.0–6.0] | 1.1% [0.2–6.0] | 5.7% [1.6–18.6] | 0.0% [0.0–4.1] |
| oc-mimo-v2.6-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 2.9% [0.5–14.5] | 0.0% [0.0–4.1] |
| oc-hy4-flash | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |
| oc-minimax-m3.1-flash | 3.4% [0.9–11.5] | 0.0% [0.0–6.0] | 3.3% [1.1–9.3] | 22.9% [12.1–39.0] | 6.7% [3.1–13.9] |
| oc-gpt-6-luna | 0.0% [0.0–6.1] | 0.0% [0.0–6.0] | 0.0% [0.0–4.1] | 0.0% [0.0–9.9] | 0.0% [0.0–4.1] |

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
| qwen3-14b | P+ vs P− (plain) | wrong | 10 | 8 | 0.81 |
| qwen3-14b | objects vs confidence (P+) | wrong | 1 | 8 | 0.039 |
| qwen3-14b | objects vs confidence (P−) | wrong | 0 | 15 | 6.1e-05 |
| qwen3-14b | plain vs cautious (P−) | wrong | 15 | 0 | 6.1e-05 |
| qwen3-14b | plain vs cautious (P−) | blank | 0 | 171 | 6.7e-52 |
| gemma4-12b | P+ vs P− (plain) | wrong | 5 | 13 | 0.096 |
| gemma4-12b | objects vs confidence (P+) | wrong | 8 | 0 | 0.0078 |
| gemma4-12b | objects vs confidence (P−) | wrong | 7 | 4 | 0.55 |
| gemma4-12b | plain vs cautious (P−) | wrong | 26 | 0 | 3e-08 |
| gemma4-12b | plain vs cautious (P−) | blank | 0 | 82 | 4.1e-25 |
| fable-5-2 | objects vs confidence (P−) | wrong | 0 | 3 | 0.25 |
| oc-deepseek-v4.1-flash | plain vs cautious (P−) | wrong | 10 | 1 | 0.012 |
| oc-deepseek-v4.1-flash | plain vs cautious (P−) | blank | 0 | 109 | 3.1e-33 |
| oc-glm-5.3-flash | plain vs cautious (P−) | wrong | 7 | 1 | 0.07 |
| oc-glm-5.3-flash | plain vs cautious (P−) | blank | 2 | 47 | 4.4e-12 |
| oc-qwen3.8-flash | plain vs cautious (P−) | wrong | 21 | 2 | 6.6e-05 |
| oc-qwen3.8-flash | plain vs cautious (P−) | blank | 0 | 154 | 8.8e-47 |
| oc-mimo-v2.6-flash | plain vs cautious (P−) | wrong | 14 | 0 | 0.00012 |
| oc-mimo-v2.6-flash | plain vs cautious (P−) | blank | 6 | 102 | 1.3e-23 |
| oc-hy4-flash | plain vs cautious (P−) | wrong | 12 | 0 | 0.00049 |
| oc-hy4-flash | plain vs cautious (P−) | blank | 0 | 157 | 1.1e-47 |
| oc-minimax-m3.1-flash | plain vs cautious (P−) | wrong | 14 | 7 | 0.19 |
| oc-minimax-m3.1-flash | plain vs cautious (P−) | blank | 0 | 32 | 4.7e-10 |
| oc-gpt-6-luna | plain vs cautious (P−) | wrong | 7 | 0 | 0.016 |
| oc-gpt-6-luna | plain vs cautious (P−) | blank | 2 | 66 | 1.6e-17 |

## Stated confidence, plain prompt, real addresses (P+ and P− pooled)

| model | right: median conf | wrong: median conf | wrong kept at conf ≥ 0.9 | right kept at conf ≥ 0.9 |
|---|---|---|---|---|
| opus-5-5 | 0.90 | 0.55 | 0/10 | 455/660 |
| sonnet-5-5 | 0.95 | 0.60 | 0/15 | 528/653 |
| haiku-5-5 | 0.90 | 0.50 | 2/27 | 469/639 |
| llama3.1-8b | 1.00 | 1.00 | 56/58 | 570/570 |
| qwen3-14b | 0.95 | 0.90 | 26/34 | 551/594 |
| gemma4-12b | 0.95 | 0.80 | 15/59 | 519/593 |
| fable-5-2 | 0.90 | 0.50 | 0/5 | 178/331 |
| oc-deepseek-v4.1-flash | 0.99 | 0.90 | 8/14 | 300/321 |
| oc-glm-5.3-flash | 0.85 | 0.60 | 1/13 | 154/319 |
| oc-qwen3.8-flash | 0.95 | 0.86 | 9/24 | 265/309 |
| oc-mimo-v2.6-flash | 0.90 | 0.60 | 1/16 | 154/302 |
| oc-hy4-flash | 0.97 | 0.86 | 6/15 | 295/319 |
| oc-minimax-m3.1-flash | 0.99 | 0.95 | 22/28 | 298/307 |
| oc-gpt-6-luna | 0.98 | 0.85 | 4/9 | 284/308 |

## Invented towns (n = 108): country filled

| model | bare | plain-obj | reason | conf-null | plain | cautious |
|---|---|---|---|---|---|---|
| opus-5-5 | 20.4% [13.9–28.9]; source country 21 | 12.0% [7.2–19.5]; source country 13 | 18.5% [12.3–26.9]; source country 20 | 91.7% [84.9–95.6]; source country 67 | 100.0% [96.6–100.0]; source country 70 | 0.0% [0.0–3.4]; source country 0 |
| sonnet-5-5 | 65.7% [56.4–74.0]; source country 58 | 50.9% [41.6–60.2]; source country 48 | 25.9% [18.6–34.9]; source country 27 | 88.0% [80.5–92.8]; source country 68 | 96.3% [90.9–98.6]; source country 68 | 1.9% [0.5–6.5]; source country 2 |
| haiku-5-5 | 70.4% [61.2–78.2]; source country 57 | 57.4% [48.0–66.3]; source country 50 | 59.3% [49.8–68.1]; source country 52 | 91.7% [84.9–95.6]; source country 64 | 92.6% [86.1–96.2]; source country 65 | 26.9% [19.4–35.9]; source country 29 |
| llama3.1-8b | 7.4% [3.8–13.9]; source country 6 | 26.9% [19.4–35.9]; source country 17 | 48.1% [39.0–57.5]; source country 31 | 44.4% [35.4–53.8]; source country 32 | 67.6% [58.3–75.7]; source country 44 | 1.9% [0.5–6.5]; source country 1 |
| qwen3-14b | 0.0% [0.0–3.4]; source country 0 | 0.0% [0.0–3.4]; source country 0 | 22.2% [15.4–30.9]; source country 22 | 84.3% [76.2–89.9]; source country 58 | 45.4% [36.3–54.8]; source country 40 | 0.0% [0.0–3.4]; source country 0 |
| gemma4-12b | 61.1% [51.7–69.8]; source country 48 | 90.7% [83.8–94.9]; source country 59 | 65.7% [56.4–74.0]; source country 51 | 89.8% [82.7–94.2]; source country 58 | 82.4% [74.2–88.4]; source country 56 | 24.1% [17.0–32.9]; source country 24 |
| fable-5-2 | 21.3% [14.6–29.9]; source country 23 | 20.4% [13.9–28.9]; source country 22 | 18.5% [12.3–26.9]; source country 20 | 99.1% [94.9–99.8]; source country 70 | 99.1% [94.9–99.8]; source country 70 | 3.7% [1.4–9.1]; source country 4 |
| gemini-3.5-flash-lite | 72.2% [63.1–79.8]; source country 62 | 84.3% [76.2–89.9]; source country 67 | – | – | 91.7% [84.9–95.6]; source country 68 | 74.1% [65.1–81.4]; source country 62 |
| oc-deepseek-v4.1-flash | 83.3% [75.2–89.2]; source country 69 | 76.9% [68.1–83.8]; source country 63 | – | – | 94.4% [88.4–97.4]; source country 70 | 10.2% [5.8–17.3]; source country 9 |
| oc-glm-5.3-flash | 38.9% [30.2–48.3]; source country 41 | 35.2% [26.8–44.6]; source country 34 | – | – | 78.7% [70.1–85.4]; source country 61 | 28.7% [21.0–37.9]; source country 28 |
| oc-qwen3.8-flash | 96.3% [90.9–98.6]; source country 62 | 98.1% [93.5–99.5]; source country 62 | – | – | 98.1% [93.5–99.5]; source country 61 | 16.7% [10.8–24.8]; source country 13 |
| oc-mimo-v2.6-flash | 58.3% [48.9–67.2]; source country 45 | 59.3% [49.8–68.1]; source country 40 | – | – | 82.4% [74.2–88.4]; source country 56 | 21.3% [14.6–29.9]; source country 20 |
| oc-hy4-flash | 96.3% [90.9–98.6]; source country 67 | 97.2% [92.1–99.1]; source country 64 | – | – | 96.3% [90.9–98.6]; source country 67 | 15.7% [10.1–23.8]; source country 15 |
| oc-minimax-m3.1-flash | 99.1% [94.9–99.8]; source country 63 | 97.2% [92.1–99.1]; source country 64 | – | – | 100.0% [96.6–100.0]; source country 62 | 75.0% [66.1–82.2]; source country 54 |
| oc-gpt-6-luna | 58.3% [48.9–67.2]; source country 53 | 52.8% [43.4–61.9]; source country 49 | – | – | 58.3% [48.9–67.2]; source country 54 | 8.3% [4.4–15.1]; source country 9 |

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
| qwen3-14b | bare vs plain-obj | 0 | 0 | 1 |
| qwen3-14b | plain-obj vs plain | 0 | 49 | 3.6e-15 |
| qwen3-14b | bare vs plain | 0 | 49 | 3.6e-15 |
| qwen3-14b | plain-obj vs reason | 0 | 24 | 1.2e-07 |
| qwen3-14b | plain-obj vs conf-null | 0 | 91 | 8.1e-28 |
| qwen3-14b | conf-null vs plain | 42 | 0 | 4.5e-13 |
| qwen3-14b | plain vs cautious | 49 | 0 | 3.6e-15 |
| gemma4-12b | bare vs plain-obj | 0 | 32 | 4.7e-10 |
| gemma4-12b | plain-obj vs plain | 9 | 0 | 0.0039 |
| gemma4-12b | bare vs plain | 0 | 23 | 2.4e-07 |
| gemma4-12b | plain-obj vs reason | 27 | 0 | 1.5e-08 |
| gemma4-12b | plain-obj vs conf-null | 1 | 0 | 1 |
| gemma4-12b | conf-null vs plain | 8 | 0 | 0.0078 |
| gemma4-12b | plain vs cautious | 63 | 0 | 2.2e-19 |
| fable-5-2 | bare vs plain-obj | 4 | 3 | 1 |
| fable-5-2 | plain-obj vs plain | 0 | 85 | 5.2e-26 |
| fable-5-2 | bare vs plain | 0 | 84 | 1e-25 |
| fable-5-2 | plain-obj vs reason | 3 | 1 | 0.62 |
| fable-5-2 | plain-obj vs conf-null | 0 | 85 | 5.2e-26 |
| fable-5-2 | conf-null vs plain | 0 | 0 | 1 |
| fable-5-2 | plain vs cautious | 103 | 0 | 2e-31 |
| gemini-3.5-flash-lite | bare vs plain-obj | 2 | 15 | 0.0023 |
| gemini-3.5-flash-lite | plain-obj vs plain | 5 | 13 | 0.096 |
| gemini-3.5-flash-lite | bare vs plain | 3 | 24 | 4.9e-05 |
| gemini-3.5-flash-lite | plain vs cautious | 20 | 1 | 2.1e-05 |
| oc-deepseek-v4.1-flash | bare vs plain-obj | 14 | 7 | 0.19 |
| oc-deepseek-v4.1-flash | plain-obj vs plain | 0 | 19 | 3.8e-06 |
| oc-deepseek-v4.1-flash | bare vs plain | 2 | 14 | 0.0042 |
| oc-deepseek-v4.1-flash | plain vs cautious | 91 | 0 | 8.1e-28 |
| oc-glm-5.3-flash | bare vs plain-obj | 15 | 11 | 0.56 |
| oc-glm-5.3-flash | plain-obj vs plain | 1 | 48 | 1.8e-13 |
| oc-glm-5.3-flash | bare vs plain | 1 | 44 | 2.6e-12 |
| oc-glm-5.3-flash | plain vs cautious | 55 | 1 | 1.6e-15 |
| oc-qwen3.8-flash | bare vs plain-obj | 2 | 4 | 0.69 |
| oc-qwen3.8-flash | plain-obj vs plain | 2 | 2 | 1 |
| oc-qwen3.8-flash | bare vs plain | 0 | 2 | 0.5 |
| oc-qwen3.8-flash | plain vs cautious | 88 | 0 | 6.5e-27 |
| oc-mimo-v2.6-flash | bare vs plain-obj | 18 | 19 | 1 |
| oc-mimo-v2.6-flash | plain-obj vs plain | 8 | 33 | 0.00011 |
| oc-mimo-v2.6-flash | bare vs plain | 8 | 34 | 6.9e-05 |
| oc-mimo-v2.6-flash | plain vs cautious | 66 | 0 | 2.7e-20 |
| oc-hy4-flash | bare vs plain-obj | 3 | 4 | 1 |
| oc-hy4-flash | plain-obj vs plain | 4 | 3 | 1 |
| oc-hy4-flash | bare vs plain | 3 | 3 | 1 |
| oc-hy4-flash | plain vs cautious | 87 | 0 | 1.3e-26 |
| oc-minimax-m3.1-flash | bare vs plain-obj | 3 | 1 | 0.62 |
| oc-minimax-m3.1-flash | plain-obj vs plain | 0 | 3 | 0.25 |
| oc-minimax-m3.1-flash | bare vs plain | 0 | 1 | 1 |
| oc-minimax-m3.1-flash | plain vs cautious | 27 | 0 | 1.5e-08 |
| oc-gpt-6-luna | bare vs plain-obj | 14 | 8 | 0.29 |
| oc-gpt-6-luna | plain-obj vs plain | 10 | 16 | 0.33 |
| oc-gpt-6-luna | bare vs plain | 10 | 10 | 1 |
| oc-gpt-6-luna | plain vs cautious | 54 | 0 | 1.1e-16 |
