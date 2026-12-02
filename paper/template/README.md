# Paper template

This is a content-free template for the paper. It has no prose. All the design lives in `afstyle.sty`, every figure is a file in `figures/`, and every number comes from `../generated/` (produced by `scripts/paper_data.py`).

## Build

```bash
latexmk -pdf main.tex                                                    # preprint (arXiv)
pdflatex -jobname=review "\def\aclmode{review}\input{main}"; bibtex review   # ACL review copy; run pdflatex twice more
```

## Modes

| | Preprint (arXiv) | Review / final (ACL venues) |
|---|---|---|
| Type | Libertinus Serif, with Libertinus Sans headings and title | Times (ACL requires it) |
| Maths | newtx, matched to Libertine | newtx, Times |
| Citations | numbered, in order of first citation, `[1]` | ACL author-year |
| Author | shown, with GitHub link | anonymous, with line numbers and an anonymous repository link |

Colour, figures, tables and diagrams are identical in every mode.

## Design system (from DESIGN-v28)

- **Colours.**
  - Slate `#333F48` for links and the baseline series. Burnt orange `#BF5700` for citation numbers and the condition that matters.
  - Greys for figures: `#1F2933` text, `#52606D` secondary text, `#9AA5B1` axes, `#E4E7EB` gridlines, `#EEF0F3` bands and box fills.
- **Markers.**
  - The two-condition encoding: burnt-orange filled circles for the focus condition (`mFocus`), slate squares with a white fill for the baseline (`mBase`).
  - Four models extend it as follows. Opus is an orange circle. Sonnet is a slate square with a white fill. Haiku is a light-slate triangle. Llama is a grey open diamond with a dashed line.
- **Figure type.** Labels are 8 pt, ticks 7.5 pt and panel titles 8.5 pt. Figures are drawn at true size and never scaled.
- **Captions.** The first sentence states the finding (`\finding{...}`). Captions go above tables and below figures.
- **Tables.**
  - booktabs, with no vertical rules.
  - A `Y` column type wraps text ragged-right.
  - `\heat{v}{text}` shades a cell from white to burnt orange.
- **Hyphens.** Plain hyphens in ranges (`\rng`) and empty cells (`\na`).
- **Appendix headings.** They read "Appendix A - ...", and `\ref` still gives the bare letter.
- **Abstract.** It has no label, as in v28.

## Figures

| File | What |
|---|---|
| `figures/teaser.tex` | Dumbbell chart: objects versus objects with confidence, per model, with 95% interval bars |
| `figures/pipeline.tex` | Method diagram: two input lanes into one model stage, then the scoring |
| `figures/heatmap.tex` | Models by output format, with the value printed in each cell |
| `figures/cutoffs.tex` | Two-panel trade-off between review load and accepted wrong or invented countries |

## Placeholders

`\draft{...}` prints grey italic placeholder text. Remove every one before you submit.
