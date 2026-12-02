#!/usr/bin/env bash
# v0.3 open-model arm: Llama 3.1 8B through a local Ollama server (temperature 0).
set -uo pipefail
cd "$(dirname "$0")/.."
go build -o bin/run ./cmd/run || exit 1
M=llama3.1:8b; T=llama3.1-8b
promptname() { case "$1" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$1";; esac; }
for p in bare plain cautious; do
  ./bin/run -system ollama -model $M -prompt "$(promptname $p)" -concurrency 2 -cases data/cases/v03/real-pminus.jsonl -out "results/v03/pminus-$T-$p.jsonl" 2>&1 | tail -1
done
for p in bare plain-obj plain cautious; do
  ./bin/run -system ollama -model $M -prompt "$(promptname $p)" -concurrency 2 -cases data/cases/v03/invented.jsonl -out "results/v03/invented-$T-$p.jsonl" 2>&1 | tail -1
done
