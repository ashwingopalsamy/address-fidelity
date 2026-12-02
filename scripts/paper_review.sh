#!/usr/bin/env bash
# Build the anonymised review version (ACL "review" mode: no author, line numbers,
# anonymous repository link, empty PDF author field). Output: paper/review.pdf (gitignored).
set -euo pipefail
cd "$(dirname "$0")/../paper"
job=review
run() { pdflatex -interaction=nonstopmode -halt-on-error -jobname=$job "\def\aclmode{review}\input{main}" >/dev/null; }
run; bibtex $job >/dev/null; run; run
rm -f $job.{aux,bbl,blg,log,out}
if pdftotext $job.pdf - | grep -qiE 'gopalsamy|github\.com'; then echo "FAIL: identifying text in review.pdf" >&2; exit 1; fi
echo "OK: paper/review.pdf ($(pdfinfo $job.pdf | awk '/^Pages/{print $2}') pages), no identifying text found"
