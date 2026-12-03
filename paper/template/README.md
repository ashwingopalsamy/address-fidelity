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

**Figure palette.** This is free to change in `afstyle.sty`.
- Data colours: indigo `#3B5BDB`, coral `#E4572E` (the condition that matters), teal `#0F9D8A`, and grey for Llama, which also has a dashed line.
- Neutrals:

| Colour | Use |
|---|---|
| `#111827` | Text |
| `#4B5563` | Secondary text |
| `#9CA3AF` | Axes |
| `#E5E7EB` | Gridlines |
| `#F3F4F6` | Bands |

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
