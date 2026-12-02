#!/usr/bin/env bash
# v0.3b: object-format control on real addresses; reason and nullable-confidence
# ablations on invented towns. Claude in batch mode.
set -uo pipefail
cd "$(dirname "$0")/.."
go build -o bin/run ./cmd/run || exit 1
run() { ./bin/run -system claude -model "$1" -prompt "$3" -batch -cases "data/cases/v03/$2.jsonl" \
          -out "results/v03/${2#real-}-$1-$3.jsonl" 2>&1 | grep -v in_progress | tail -2; }
for m in claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5; do
  run "$m" real-pplus plain-obj & sleep 2
  run "$m" real-pminus plain-obj & sleep 2
  run "$m" invented reason & sleep 2
  run "$m" invented conf-null & sleep 2
done
wait
echo "v0.3b claude runs done"
