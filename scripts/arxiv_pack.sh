#!/usr/bin/env bash
# Build the arXiv source bundle for paper/main.tex and check that it compiles
# the way arXiv does (pdflatex from the bundle root, using the shipped .bbl).
# Output: paper/arxiv-source.tar.gz (gitignored). Requires TeX Live with latexmk.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# 1. Full build (pdflatex + bibtex) to produce main.bbl.
mkdir "$work/build"
cp -r "$root/paper/main.tex" "$root/paper/refs.bib" "$root/paper/acl.sty" "$root/paper/acl_natbib.bst" "$root/paper/afstyle.sty" "$root/paper/figures" "$root/paper/generated" "$work/build/"
(cd "$work/build" && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex >/dev/null 2>&1)

# 2. Stage only what arXiv needs: source, generated inputs, .bbl (and .bib as fallback).
mkdir "$work/src"
cp -r "$work/build/main.tex" "$work/build/main.bbl" "$work/build/refs.bib" "$work/build/acl.sty" "$work/build/acl_natbib.bst" "$work/build/afstyle.sty" "$work/build/figures" "$work/build/generated" "$work/src/"
tar -C "$work/src" -czf "$root/paper/arxiv-source.tar.gz" .

# 3. Verify: unpack into a clean dir and compile with pdflatex only, as arXiv does with a .bbl present.
mkdir "$work/check"
tar -C "$work/check" -xzf "$root/paper/arxiv-source.tar.gz"
(cd "$work/check" && for _ in 1 2 3; do pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null; done)
if grep -qE 'undefined|Rerun to get' "$work/check/main.log"; then
  grep -E 'undefined|Rerun to get' "$work/check/main.log" >&2
  echo "FAIL: unresolved references in clean build" >&2; exit 1
fi
pages=$(grep -oE 'Output written on main.pdf \(([0-9]+) pages' "$work/check/main.log" | grep -oE '[0-9]+ pages')
echo "OK: paper/arxiv-source.tar.gz ($(du -h "$root/paper/arxiv-source.tar.gz" | cut -f1)), clean build $pages"
tar -tzf "$root/paper/arxiv-source.tar.gz" | sort
