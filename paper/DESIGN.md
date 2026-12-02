# Paper design (main.tex, ACL preprint)

This file describes how the paper looks and why: layout, type, colour, figures, tables, build modes, and checks. It was checked on 2 December 2026 against `main.tex` and the built `main.pdf` (8 pages). The prose is Ashwin's. Typography, figures and tables were redesigned for the ACL template, and the wording was not changed.

## At a glance

| Element | Value |
|---|---|
| Template | Official ACL style, `acl.sty` and `acl_natbib.bst` from acl-org/acl-style-files (commit d5adc82, 29 June 2026), copied unmodified |
| Modes | `preprint` (default; arXiv, with author and page numbers), `review` (anonymous, line numbers), `final` |
| Page | A4, two columns, 11 pt, as ACL requires |
| Text | Times, via `newtxtext` (TeX Gyre Termes metrics), with matching maths from `newtxmath` |
| Mono | Inconsolata at 94% scale, with upright quotes (`varqu`) and a distinct `l` (`varl`) for JSON keys and model IDs |
| Micro-typography | `microtype` with protrusion, font expansion, and 4% tracking on small caps; `\frenchspacing` |
| Accent | `#1D4E89` for links, citations, caption labels, the call-out box and the "+ confidence" series |
| Model colours | Opus `#0072B2`, Sonnet `#D55E00`, Haiku `#009E73` (Okabe-Ito, safe for colour blindness); Llama `#6B7280` grey, dashed |
| Neutrals | ink `#1B2430`, muted `#5B6573`, rules `#C9CED6`, gridlines `#E6E9EE`, tint `#F3F6FA` |

## Why ACL, and what is new in it

- ACL requires Times, so the expressive choices are in colour, figures, tables and micro-typography, not the typeface.
- The paper uses the three-mode `acl.sty`. One source builds the arXiv preprint (`preprint`) and the anonymous submission (`review`).
  - `\providecommand{\aclmode}{preprint}` chooses the mode, so a command line can switch it without editing the file.
  - In review mode, an `\ifanon` switch replaces the GitHub link with the anonymous mirror and empties the PDF author field.
- The paper follows the current ACL rules:
  - The Limitations section is unnumbered and placed after the conclusion. Ethics and Reproducibility are unnumbered back matter.
  - The appendix follows the references.
  - Captions sit above tables and below figures.
- PDF metadata (title, author, keywords, `pdflang=en-GB`, display title) is set through hyperref, so readers and indexers show the real title rather than "main.pdf".

## Title block

- The title, the author, and a GitHub icon link to the repository (`fontawesome5`, set in mono).
- In review mode the author line becomes ACL's "Anonymous ACL submission", and the link disappears from the title block.

## Figures

All figures are drawn in pgfplots inside the document. They therefore use the body fonts at true size, and no figure is scaled. This fixes the earlier design's 78% and 118% scaling, where labels came out at about 6 pt. Labels are set at `\footnotesize` and ticks at `\scriptsize` in muted grey. Axis lines and ticks are light, gridlines are hairlines, and nothing has a frame.

**Figure 1 (page 1, teaser): dumbbell chart.**
- It shows the share of invented towns given a country, for each model, under the objects and confidence formats.
- An open grey ring marks objects and a solid accent dot marks "+ confidence". A thick light bar joins the two and carries the effect.
- Thin 95% bootstrap interval bars sit at each end.
- The data comes from `generated/fig_teaser.dat`.
- The bold first sentence of the caption states the finding.

**Figure 2 (full width): cutoff trade-off.**
- It has two panels with a shared legend underneath.
- Each model has its own colour and marker: circle, square, triangle, and an open diamond for Llama.
- Llama is grey and dashed. It is set apart as the open-model comparison and stays distinct when printed in greyscale.

**Dropped.** The old grouped bar chart of all eight formats had 32 bars with hatching. The teaser and the heat table carry the same data more clearly.

## Tables

All tables use booktabs: no vertical rules, `\cmidrule` under grouped headers, and `@{}` trimmed edges.

**Table 3 (full width): heat table.**
- Rows are the four models and columns are the eight output formats.
- Each cell is shaded on a white-to-accent scale in proportion to its value (`\heat`, with colortbl).
- Text turns white above 62%.
- The range across runs follows in small muted type (`\rng`).
- "--" marks formats that were not run.

**Other changes:**
- Tables 2, 6, 5 and 7 print the model name only on its first row and separate blocks with `\addlinespace`.
- Table 2's headers are shortened to PC / no PC, and the caption defines PC.
- Table 4 (cutoffs) was a grid of "12 / 0.0 / 8" triplets. It now has one column for each quantity, grouped under each cutoff.
- The effect-size table (now Table 5) moved to the appendix because it is reference detail. Its estimate and interval are now separate columns.

All table markup is written by `scripts/paper_data.py`. Re-running it changes no number: `generated/macros.tex` is identical before and after.

## Call-outs and listings

- **Practical guidance** sits in a `takeaways` box: tint background, a 2 pt accent rule on the left, square corners, small type. The box does not break across columns.
- **Prompt texts** in Appendix A sit in `promptbox`es: tint background, a hairline frame, mono type. The JSON value formats are set in mono inline.

## Colour rules

- Colour never carries meaning on its own. Every series also differs by marker shape, line style or position, as the ACL formatting guide asks for greyscale readability.
- There is one accent for everything interactive or emphasised. Model colours appear only in Figure 2.

## Build

```bash
latexmk -pdf paper/main.tex     # preprint (paper/main.pdf)
./scripts/paper_review.sh       # anonymous review PDF, fails if a name or GitHub link leaks
./scripts/arxiv_pack.sh         # arXiv bundle, test-compiled like arXiv
```

**Requirements:** TeX Live with newtx, inconsolata, fontawesome5, tcolorbox, pgfplots and tex-gyre. All of these are in arXiv's TeX Live 2023 and 2025.

**Known quirk:** `newtxmath` defines a symbol called `\nSubset`, which clashes with the paper's count macro. It is cleared just before `generated/macros.tex` is read. The paper never uses the symbol.

**Warnings:** the build ends with none. There are no overfull boxes and no undefined references.

## Open choices

- **Ranges and negative numbers:** these use en dashes and hyphen-minus, as the paper already did. If you want plain hyphens everywhere, as in the v28 course paper, the change is in `paper_data.py`.
- **Affiliation:** none is set. Add one in `\author` if you want it.
