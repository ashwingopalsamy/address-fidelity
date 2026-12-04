#!/usr/bin/env bash
# v0.3f exploratory arm: non-Claude, non-Google models through OpenCode Go
# (OpenAI-compatible endpoint, temperature 0). Same items, prompts and parsing as
# the Ollama arm (scripts/v03_run_ollama.sh). Needs OPENCODE_API_KEY.
# usage: scripts/v03f_run_opencode.sh MODEL [CONCURRENCY]
set -uo pipefail
cd "$(dirname "$0")/.."
[ -n "${NOBUILD:-}" ] || go build -o bin/run ./cmd/run || exit 1
M=$1; C=${2:-3}; T=oc-$M
promptname() { case "$1" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$1";; esac; }
for p in bare plain cautious; do
  ./bin/run -system openai -model $M -prompt "$(promptname $p)" -resume -concurrency $C -cases data/cases/v03/real-pminus.jsonl -out "results/v03/pminus-$T-$p.jsonl" 2>&1 | tail -1
done
for p in bare plain-obj plain cautious; do
  ./bin/run -system openai -model $M -prompt "$(promptname $p)" -resume -concurrency $C -cases data/cases/v03/invented.jsonl -out "results/v03/invented-$T-$p.jsonl" 2>&1 | tail -1
done
