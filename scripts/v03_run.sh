#!/usr/bin/env bash
# v0.3 main run (docs/PLAN-v03.md): one run per address and condition, batch mode.
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p results/v03
go build -o bin/run ./cmd/run || exit 1
run() { ./bin/run -system claude -model "$1" -prompt "$(case "$3" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$3";; esac)" -batch -cases "data/cases/v03/$2.jsonl" \
          -out "results/v03/${2#real-}-$1-$3.jsonl" 2>&1 | grep -E 'usage|predictions|: (parse|batch errored|refusal)'; }
for m in claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5; do
  for p in bare plain cautious; do run "$m" real-pplus "$p" & run "$m" real-pminus "$p" & done
  for p in bare plain-obj plain cautious; do run "$m" invented "$p" & done
done
wait
echo "all v0.3 runs done"
