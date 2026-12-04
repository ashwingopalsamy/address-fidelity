#!/usr/bin/env bash
# v0.3f: Gemini free tier on invented towns (docs/PLAN-v03.md). Needs GEMINI_API_KEY.
# Rerun to resume after the daily cap: finished answers are kept (-skip-done).
set -uo pipefail
cd "$(dirname "$0")/.."
m=${1:-gemini-3.5-flash-lite}
go build -o bin/run ./cmd/run || exit 1
for p in plain-noconf plain plain-obj grounded; do
  tag=$(case $p in plain-noconf) echo bare;; grounded) echo cautious;; *) echo $p;; esac)
  out=results/v03/invented-$m-$tag.jsonl
  ./bin/run -system gemini -model "$m" -prompt "$p" -concurrency 1 -interval 7s -skip-done \
    -cases data/cases/v03/invented.jsonl -out "$out" 2>&1 | grep -vE '^\S+ \S+ [0-9]+/[0-9]+$' | tail -3
  if grep -q 'not run: daily quota' "$out"; then echo "daily cap reached at $tag; rerun later"; exit 3; fi
done
echo "v0.3f done ($m)"
