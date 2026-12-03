# Paper template

This is a content-free template for the paper. It has no prose. All the design lives in `afstyle.sty`, every figure is a file in `figures/`, and every number comes from `../generated/` (produced by `scripts/paper_data.py`).

## Build

```bash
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
- **Fonts:** Times everywhere, including figure text, using newtx (TeX Gyre Termes).
- **Sizes:** 15 pt bold title, 12 pt bold section headings, 11 pt body text and 10 pt abstract, all as `acl.sty` sets them.
- **Abstract:** the "Abstract" heading opens column one. `\suppressfloats[t]` makes page-one figures go to the top of column two.
- **Captions:** below figures and tables, in 10 pt roman, in the form "Figure 1: ...". One-line captions are centred.
- **Hyperlinks:** dark blue `#000099`, with no boxes or underlines.
- **Citations:** ACL author-year (`acl_natbib`).
- **Colour:** figures and tables never rely on colour alone. Every series also differs by marker, fill or dash pattern.
- **Back matter:** Limitations is a separate section after the conclusion and does not count toward the page limit.

## Where the design lives

ACL fixes the page, so the design work goes into what ACL leaves open: the figures, diagrams, tables and call-out boxes.

**Figure palette.** Each model family wears its own brand colour. Within a family, models differ by shade and marker. Every series also differs by marker, fill or dash pattern, so nothing relies on colour alone.

| Series | Colour | Line and marker | Source |
|---|---|---|---|
| Claude Opus 5.5 | `#8C3315` (deep) | solid 1.9 pt, filled circle | Claude brand orange `#D97757`, read from the official claude.ai favicon SVG and Anthropic's published brand guidelines |
| Claude Sonnet 5.5 | `#D97757` (brand) | long dash 1.5 pt, filled square | as above |
| Claude Haiku 5.5 | `#F0A97A` (light, `#C2602F` edge) | dotted 1.5 pt, filled triangle | as above |
| Llama | `#0082FB` | dashed, open diamond | Meta logo blue. Meta publishes no hex value, so this is taken from a third-party SVG. Check it before print. |
| Qwen (reserved) | `#615CED` | dotted, open pentagon | Qwen violet. Only third-party sources exist and they conflict. Check it before use. |
| Gemma (reserved) | `#446EFF` | dash-dot, star | middle stop of the Gemma logo gradient, from a third-party SVG. Check it before use. |

Neutrals are cool slate greys, which stay neutral against every brand colour:

| Colour | Use |
|---|---|
| `#0F172A` | Text and emphasis |
| `#475569` | Secondary text |
| `#94A3B8` | Axes |
| `#E2E8F0` | Gridlines |
| `#F1F5F9` | Bands and box fills |

**Heatmaps and shaded table cells** use "mako" (seaborn), a perceptually uniform ramp built the same way as viridis: soft mint `#F2FAF4` → `#A6E0C1` → teal `#40B7AD` → blue `#357BA2` → deep indigo `#3E356B`. Its lightness rises steadily, so the order of values survives greyscale printing and the common forms of colour blindness. It also stays clear of every model family's brand colour.

**Diagram lanes** get one soft cool tint per data source:
- real data: soft blue `#EEF4FF`, label `#3451B2`;
- constructed data: soft violet `#F4F0FF`, label `#6447C2`.

Llama, Qwen and Gemma are all blue or violet, so they are told apart mainly by dash pattern and marker. They never depend on hue alone.

**Figure type.** Labels are 8 pt, ticks 7.5 pt and panel titles 8.5 pt, all in Times. Figures are drawn at true size and never scaled. The axes are open, with no frame.

## Figures

| File | What |
|---|---|
| `figures/teaser.tex` | Dumbbell chart: objects versus objects with confidence, per model, with 95% interval bars |
| `figures/pipeline.tex` | Method diagram: two input lanes into one model stage, then the scoring |
| `figures/heatmap.tex` | Models by output format, with the value printed in each cell |
| `figures/cutoffs.tex` | Two-panel trade-off between review load and accepted wrong or invented countries |

## Placeholders

`\draft{...}` prints grey italic placeholder text. Remove every one before you submit.
