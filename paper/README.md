# Paper

`main.tex` is the paper, in the ACL style. All the design lives in `afstyle.sty`, every figure is a file in `figures/`, and every number, table and figure input comes from `generated/`, written by `scripts/paper_data.py` from the committed results. Never edit `generated/` by hand.

## Build

```bash
python3 -I ../scripts/paper_data.py                                     # regenerate numbers, tables, figure data
latexmk -pdf main.tex                                                    # preprint (arXiv)
pdflatex -jobname=review "\def\aclmode{review}\input{main}"; bibtex review   # ACL review copy; run pdflatex twice more
```

## Compliance

Every mode follows the ACL formatting guide (`formatting.md` in acl-org/acl-style-files) with `acl.sty` unmodified. The modes differ only in what `acl.sty` itself switches:

| Mode | Author | Line numbers | Page numbers |
|---|---|---|---|
| `preprint` (arXiv) | shown | no | yes |
| `review` | anonymous | yes | yes |
| `final` | shown | no | no |

The rules this template keeps:
- **Fonts:** review and final (the ACL submission) are set in Times everywhere, including figure text, using newtx (TeX Gyre Termes); the ACL guide requires Times Roman and accepts Computer Modern only as a fallback. The preprint (arXiv, personal site) has no venue font rule and is set in Linux Libertine, the ACM typeface, with Libertine maths.
- **Sizes:** 15 pt bold title, 12 pt bold section headings, 11 pt body text and 10 pt abstract, all as `acl.sty` sets them.
- **Abstract:** the "Abstract" heading opens column one. `\suppressfloats[t]` makes page-one figures go to the top of column two.
- **Captions:** below figures and tables, in 10 pt roman, in the form "Figure 1: ...". One-line captions are centred.
- **Hyperlinks:** dark blue `#000099`, with no boxes or underlines.
- **Citations:** ACL author-year (`acl_natbib`).
- **Colour:** figures and tables never rely on colour alone. Every series also differs by marker, fill or dash pattern.
- **Back matter:** Limitations is a separate section after the conclusion and does not count toward the page limit.

## Where the design lives

ACL fixes the page, so the design work goes into what ACL leaves open: the figures, diagrams, tables and call-out boxes.

**Models: one registry, one order, one key.** `REG` at the top of `scripts/paper_data.py` is the only place a model is described: id, label, display name, lab, how it was served, vendor tier, fill and edge colour, planned or exploratory, and group. Every table and figure takes its rows from it, so the order, grouping and colours are the same everywhere, and Table 1 (`generated/tab_models.tex`) states them.

- **Group = closed frontier, open-weight or local.** Closed frontier models do not release weights (Claude, Qwen 3.8 Flash, Gemini 3.5 Flash-Lite, Muse Spark 1.3, GPT-6 Luna; Meta publishes Muse Spark Open, which shares 1.3's base model with extra safety post-training). Open-weight models publish weights and were served by a hosted gateway (DeepSeek, MiniMax, Hy4, MiMo, GLM; LongCat once complete). Local models are small open weights run on a laptop at 4-bit (Qwen3 14B, Gemma 4 12B, Llama 3.1 8B). Weight status was checked on Hugging Face on 3 Dec 2026; Alibaba publishes Qwen3.8-Flash-Next, not the Qwen 3.8 Flash API model. Groups appear in that order, as header rows in tables and figures.
- **Serving is a column, not a group.** Table 1 names the API each model was called through (Anthropic API, Gemini API, OpenCode Go, Ollama), since that fixes decoding settings.
- **Order within a group:** Claude first by the vendor's size order (Opus, Sonnet, Haiku), then Fable, then labs in alphabetical order.
- **Colour = lab.** Every table row carries the same colour key (`\msw`) as the figures. Claude models are shades of one hue.
- **Tier = the vendor's own label** (Claude's position in its lineup, parameter count for local weights, the size label otherwise). It is not a capability ranking; we measured none, and the labels are not comparable across labs.
- **Every model, every analysis.** Each appendix table has one row per model that ran the condition and "--" where it did not; a table drops a model only when the condition does not apply (Gemini ran no real addresses; Gemma and Llama put the town under PstCd, so Table 3 omits them and says so). Contrasts are one row per model with the interval in small type (`\ci`).
- **No hand-picked numbers in prose.** Any sentence that names the lowest, highest or only model, or gives a range across models, uses a macro computed in `paper_data.py` (for example `xBareMin`, `oCauLo`, `cfLowNames`, `cutBeatText`, `pcFlatNames`), so adding a model updates the text or makes the claim visibly change.

| Lab | Colour | Models | Source |
|---|---|---|---|
| Anthropic | `#8C3315` Opus, `#D97757` Sonnet, `#F0A97A` Haiku (`#C2602F` edge), `#5A220E` Fable | Claude | Claude brand orange `#D97757`, from the claude.ai favicon SVG and Anthropic's brand guidelines; the others are shades of it |
| Alibaba | `#615CED` | Qwen3 14B, Qwen 3.8 Flash | Qwen violet, third-party sources only |
| DeepSeek | `#4D6BFE` | DeepSeek V4.1 Flash | logo blue, third-party SVG |
| Google | `#4285F4` | Gemma 4 12B, Gemini 3.5 Flash-Lite | Google blue |
| Meituan | `#E0A100` | LongCat 2.5 (pending) | logo yellow, darkened for contrast on white |
| Meta | `#0668E1` | Muse Spark 1.3, Llama 3.1 8B | Meta blue, third-party SVG |
| MiniMax | `#E5245B` | MiniMax M3.1 Flash | logo red-pink, third-party SVG |
| OpenAI | `#0D8A6A` | GPT-6 Luna | ChatGPT green, darkened for contrast |
| Tencent | `#0052D9` | Hy4 Flash | Hunyuan blue |
| Xiaomi | `#FF6900` | MiMo V2.6 Flash | Xiaomi orange |
| Zhipu | `#2D2D8F` | GLM 5.3 Flash | Z.ai deep indigo |

Third-party brand values are listed in `afstyle.sty`; verify them before print. Several labs are blue, so colour is only a key: rows are always labelled, markers carry the prompt in the dot plots, and the cutoff lines (Opus, Sonnet, Haiku, Fable, Llama) also differ by dash pattern and marker.

Neutrals are cool slate greys, which stay neutral against every brand colour:

| Colour | Use |
|---|---|
| `#0F172A` | Text and emphasis |
| `#475569` | Secondary text |
| `#94A3B8` | Axes |
| `#E2E8F0` | Gridlines |
| `#F1F5F9` | Bands and box fills |

Heatmaps use a single-hue ink ramp and plain row labels, so no lab's colour is implied.

**Figure type.** Labels are 8 pt, ticks 7.5 pt and panel titles 8.5 pt, all in Times. Figures are drawn at true size and never scaled. The axes are open, with no frame.

## Figures

| File | What |
|---|---|
| `figures/teaser.tex` | Dumbbell chart: objects versus objects with confidence for every model with invented-town results; rows, groups and colours come from `generated/fig_teaser_rows.tex` |
| `figures/pipeline.tex` | Method diagram: two lanes with straight in-lane arrows that converge on one model box and split again to their own scores; fixed text widths, no hyphenation |
| `figures/heatmap.tex` | Models that ran the format ablations, by output format, with the value printed in each cell; rows and groups from `generated/fig_heat_rows.tex` |
| `figures/providers.tex` | Every model on both lanes: invented towns by prompt, and wrong country on real addresses without postcode. Colour = lab, marker = prompt; rows and groups come from `generated/fig_prov_rows.tex` |
| `figures/street.tex` | Street-language control: three dumbbell panels (own-language street, other-language street, no street); rows from `generated/fig_street_rows.tex` |
| `figures/cutoffs.tex` | Two-panel trade-off between review load and accepted wrong or invented countries |

## Adding a model

Add its result files under `results/v03/` with the usual names (`invented-<id>-<prompt>.jsonl`, `pminus-<id>-<prompt>.jsonl`), add one row to `REG` in `scripts/paper_data.py` (its place in the list is its place in every table and figure), add a lab colour to `afstyle.sty` if the lab is new, and rerun the script. A model appears once its four core invented-town runs are complete; until then it is listed as pending. Prose that names models needs a manual pass.

## Placeholders

`\draft{...}` prints grey italic placeholder text. The paper has none; keep it that way before submitting.
