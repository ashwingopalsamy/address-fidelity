#!/usr/bin/env bash
# v0.2 run: 3 Claude models x 2 prompts x 3 repeats on the hand-built set.
# Models run in parallel; each model runs its prompts and repeats in sequence.
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p results/v02
go build -o bin/run ./cmd/run || exit 1
for model in claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5; do
  (
    for prompt in grounded plain; do
      for r in 1 2 3; do
        ./bin/run -system claude -model "$model" -prompt "$prompt" -run "$r" -batch \
          -out "results/v02/$model-$prompt-$r.jsonl" 2>&1 | grep -v '[0-9]/[0-9]*$'
      done
    done
  ) &
done
wait
echo "all runs done"
