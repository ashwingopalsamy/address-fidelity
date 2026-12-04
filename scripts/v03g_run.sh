#!/usr/bin/env bash
# v0.3g street-language control (docs/PLAN-v03.md). Batch API, defaults, one run.
# Usage: scripts/v03g_run.sh [model ...]   (default: the three 5.5 models and Fable 5.2)
set -uo pipefail
cd "$(dirname "$0")/.."
go build -o bin/run ./cmd/run || exit 1
models=("$@"); [ ${#models[@]} -eq 0 ] && models=(claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5 claude-fable-5-2)
flag() { case "$1" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$1";; esac; }
for m in "${models[@]}"; do
  for v in nostreet foreignstreet; do
    for p in bare plain-obj plain cautious; do
      ./bin/run -system claude -model "$m" -prompt "$(flag "$p")" -batch -cases "data/cases/v03/invented-$v.jsonl" \
        -out "results/v03/invented-$v-$m-$p.jsonl" 2>&1 | grep -E 'submitted|usage|predictions|: (parse|batch errored|refusal)|rror' &
    done
  done
done
wait
echo "v0.3g done"
