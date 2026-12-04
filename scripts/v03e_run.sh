#!/usr/bin/env bash
# v0.3e: one stronger Claude model (docs/PLAN-v03.md, v0.3e). Batch API, defaults.
# Usage: scripts/v03e_run.sh pilot|invented|invented-rest|real-both|real-conf [model]
set -uo pipefail
cd "$(dirname "$0")/.."
phase=${1:?pilot|invented|real-both|real-conf}; m=${2:-claude-mythos-5-2}
mkdir -p results/v03 results/v03e-pilot
go build -o bin/run ./cmd/run || exit 1
flag() { case "$1" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$1";; esac; }
run() { # cases-file out-prefix prompt outdir
  ./bin/run -system claude -model "$m" -prompt "$(flag "$3")" -batch -cases "data/cases/v03/$1.jsonl" \
    -out "$4/$2-$m-$3.jsonl" 2>&1 | grep -E 'submitted|usage|predictions|: (parse|batch errored|refusal)|error|Error'; }
case "$phase" in
  pilot)     for p in bare plain; do run pilot-invented-12 invented "$p" results/v03e-pilot & done ;;
  invented)  for p in bare plain-obj plain cautious; do run invented invented "$p" results/v03 & done ;;
  real-both) for p in plain-obj plain; do run real-pminus pminus "$p" results/v03 & done ;;
  real-conf) run real-pminus pminus plain results/v03 ;;
  invented-rest) for p in reason conf-null conf-alt1 conf-alt2; do run invented invented "$p" results/v03 & done ;;
  *) echo "unknown phase $phase"; exit 2 ;;
esac
wait
echo "v0.3e $phase done ($m)"
