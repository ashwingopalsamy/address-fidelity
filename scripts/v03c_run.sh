#!/usr/bin/env bash
# v0.3c robustness on the 108 invented towns: two more repeats of every format,
# and three runs of two rewordings of the confidence request. Claude, batch mode.
set -uo pipefail
cd "$(dirname "$0")/.."
go build -o bin/run ./cmd/run || exit 1
promptname() { case "$1" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$1";; esac; }
run() { ./bin/run -system claude -model "$1" -prompt "$(promptname "$2")" -batch -cases data/cases/v03/invented.jsonl \
          -out "results/v03/invented-$1-$2-r$3.jsonl" 2>&1 | grep -v in_progress | tail -1; }
for m in claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5; do
  for p in bare plain-obj reason conf-null plain cautious; do for r in 2 3; do run "$m" "$p" "$r" & sleep 3; done; done
  for p in conf-alt1 conf-alt2; do for r in 1 2 3; do run "$m" "$p" "$r" & sleep 3; done; done
done
wait
echo "v0.3c runs done"
