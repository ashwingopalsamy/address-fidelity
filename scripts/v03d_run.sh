#!/usr/bin/env bash
# v0.3d: two more runs of the objects and confidence prompts on real addresses
# without postcode (Claude, batch mode), to test the small real-address effect.
set -uo pipefail
cd "$(dirname "$0")/.."
go build -o bin/run ./cmd/run || exit 1
for m in claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5; do
  for p in plain-obj plain; do for r in 2 3; do
    ./bin/run -system claude -model "$m" -prompt "$p" -batch -cases data/cases/v03/real-pminus.jsonl \
      -out "results/v03/pminus-$m-$p-r$r.jsonl" 2>&1 | grep -v in_progress | tail -1 & sleep 3
  done; done
done
wait
echo "v0.3d runs done"
