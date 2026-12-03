# Local open models: Qwen3 14B and Gemma 4 12B (3 December 2026)

Exploratory arm (`docs/PLAN-v03.md`, v0.3e-local), run with the Llama 3.1 8B protocol: Ollama 0.40.19, Q4_K_M (`qwen3:14b`, `gemma4:12b-it-q4_K_M`), JSON mode, temperature 0, thinking explicitly off (`-think false`), one run per prompt, on an Apple M4 Pro with 24 GB. Each model answered the full Llama matrix: 2,664 calls, 0 errors, 0 unparseable answers. Run with `scripts/v03e_run_open.sh full`; the 25-case pilots are in `results/v03/pilot-open/`.

Figures below come from `scripts/paper_data.py` (country-bootstrap intervals).

## Invented towns (108), share given a country

| Model | Bare | Objects | Reason | Conf. or null | Confidence | Cautious | Confidence minus objects |
|---|---|---|---|---|---|---|---|
| Qwen3 14B | 0 | 0 | 22 | 84 | 45 | 0 | +45 [+34, +56] |
| Gemma 4 12B | 61 | 91 | 66 | 90 | 82 | 24 | -8 [-14, -4] |

- **Qwen3 14B reproduces the effect.** It never names a country for an invented town under the bare or objects format, and does so for 45% once a confidence field is requested and 84% when that confidence may be null.
- **Gemma 4 12B does not show it.** It names a country for most invented towns under every format except the cautious prompt, so the confidence field has little room to raise guessing; it is slightly lower than objects.

## Real addresses without postcode (336), first run

| Model | Wrong: bare | Wrong: conf. | Wrong: cautious | Blank: bare | Blank: conf. | Blank: cautious |
|---|---|---|---|---|---|---|
| Qwen3 14B | 0.3 | 4.5 | 0.0 | 80.2 | 12.3 | 63.7 |
| Gemma 4 12B | 8.1 | 9.9 | 2.1 | 8.7 | 3.9 | 28.5 |

Qwen behaves like the cautious Claude models: it mostly leaves the country blank unless a confidence field is requested. Gemma fills almost every country, with wrong countries near Llama's level.

## Caveats

4-bit 12 to 14B models, one run at temperature 0 with thinking off. They test whether the effect appears outside the Claude and Llama families, not how open models rank against the API models. The default `gemma4:12b` Ollama tag is NVFP4; the Q4_K_M tag was used to match Llama.
