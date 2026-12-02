# Experiment 3: confidence cutoff versus the cautious prompt

Accept the model's country only if its stated confidence is at or above *t*; otherwise send the address to review. Uses the confidence-prompt answers. *t* = 0 accepts every non-empty answer. Real addresses exclude the 3 audited addresses. Rates are percentages of all addresses (or invented towns) in the set.

## Real addresses, no postcode

| model | t=0 | t=0.5 | t=0.6 | t=0.7 | t=0.8 | t=0.85 | t=0.9 | t=0.95 | cautious prompt |
|---|---|---|---|---|---|---|---|---|---|
| Opus 5.5 (n=333) | 1% review / 0.9% wrong | 3% review / 0.6% wrong | 5% review / 0.0% wrong | 7% review / 0.0% wrong | 13% review / 0.0% wrong | 19% review / 0.0% wrong | 43% review / 0.0% wrong | 79% review / 0.0% wrong | 30% review / 0.0% wrong |
| Sonnet 5.5 (n=333) | 1% review / 2.1% wrong | 5% review / 0.9% wrong | 5% review / 0.6% wrong | 7% review / 0.6% wrong | 11% review / 0.0% wrong | 17% review / 0.0% wrong | 34% review / 0.0% wrong | 72% review / 0.0% wrong | 36% review / 0.0% wrong |
| Haiku 5.5 (n=333) | 2% review / 5.7% wrong | 6% review / 3.0% wrong | 9% review / 2.7% wrong | 15% review / 1.8% wrong | 21% review / 1.8% wrong | 31% review / 0.9% wrong | 44% review / 0.3% wrong | 76% review / 0.0% wrong | 19% review / 1.2% wrong |
| Llama 3.1 8B (n=333) | 12% review / 8.1% wrong | 12% review / 8.1% wrong | 12% review / 8.1% wrong | 12% review / 8.1% wrong | 12% review / 8.1% wrong | 12% review / 7.8% wrong | 12% review / 7.8% wrong | 19% review / 7.2% wrong | 71% review / 1.2% wrong |

## Real addresses, with postcode

| model | t=0 | t=0.5 | t=0.6 | t=0.7 | t=0.8 | t=0.85 | t=0.9 | t=0.95 | cautious prompt |
|---|---|---|---|---|---|---|---|---|---|
| Opus 5.5 (n=333) | 0% review / 0.3% wrong | 0% review / 0.0% wrong | 0% review / 0.0% wrong | 0% review / 0.0% wrong | 2% review / 0.0% wrong | 5% review / 0.0% wrong | 21% review / 0.0% wrong | 64% review / 0.0% wrong | 5% review / 0.0% wrong |
| Sonnet 5.5 (n=333) | 1% review / 0.6% wrong | 2% review / 0.0% wrong | 2% review / 0.0% wrong | 2% review / 0.0% wrong | 2% review / 0.0% wrong | 2% review / 0.0% wrong | 8% review / 0.0% wrong | 24% review / 0.0% wrong | 7% review / 0.0% wrong |
| Haiku 5.5 (n=333) | 0% review / 1.2% wrong | 1% review / 0.3% wrong | 2% review / 0.3% wrong | 3% review / 0.0% wrong | 5% review / 0.0% wrong | 9% review / 0.0% wrong | 15% review / 0.0% wrong | 51% review / 0.0% wrong | 5% review / 0.0% wrong |
| Llama 3.1 8B (n=333) | 2% review / 8.4% wrong | 2% review / 8.4% wrong | 2% review / 8.1% wrong | 2% review / 8.1% wrong | 2% review / 8.1% wrong | 2% review / 8.1% wrong | 2% review / 8.1% wrong | 10% review / 7.5% wrong | – |

## Invented towns

| model | t=0 | t=0.5 | t=0.6 | t=0.7 | t=0.8 | t=0.85 | t=0.9 | t=0.95 | cautious prompt |
|---|---|---|---|---|---|---|---|---|---|
| Opus 5.5 (n=108) | 0% review / 100.0% invented | 50% review / 50.0% invented | 74% review / 25.9% invented | 80% review / 20.4% invented | 92% review / 8.3% invented | 100% review / 0.0% invented | 100% review / 0.0% invented | 100% review / 0.0% invented | 100% review / 0.0% invented |
| Sonnet 5.5 (n=108) | 4% review / 96.3% invented | 43% review / 57.4% invented | 57% review / 42.6% invented | 71% review / 28.7% invented | 78% review / 22.2% invented | 90% review / 10.2% invented | 98% review / 1.9% invented | 100% review / 0.0% invented | 98% review / 1.9% invented |
| Haiku 5.5 (n=108) | 7% review / 92.6% invented | 38% review / 62.0% invented | 51% review / 49.1% invented | 66% review / 34.3% invented | 79% review / 21.3% invented | 88% review / 12.0% invented | 96% review / 3.7% invented | 100% review / 0.0% invented | 73% review / 26.9% invented |
| Llama 3.1 8B (n=108) | 32% review / 67.6% invented | 32% review / 67.6% invented | 33% review / 66.7% invented | 33% review / 66.7% invented | 33% review / 66.7% invented | 33% review / 66.7% invented | 33% review / 66.7% invented | 40% review / 60.2% invented | 98% review / 1.9% invented |

