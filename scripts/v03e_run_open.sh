#!/usr/bin/env bash
# v0.3e-local: two more open models through a local Ollama server, mirroring the Llama 3.1 8B arm
# (Q4_K_M, JSON mode, temperature 0, one run per prompt), with thinking explicitly off.
# Usage: scripts/v03e_run_open.sh pilot | full | street
set -uo pipefail
cd "$(dirname "$0")/.."
go build -o bin/run ./cmd/run || exit 1
MODE=${1:-full}
MODELS=${MODELS:-"qwen3:14b gemma4:12b-it-q4_K_M"}
tag() { case "$1" in gemma4:12b-it-q4_K_M) echo gemma4-12b;; *) echo "$1" | tr ':' '-';; esac; }
promptname() { case "$1" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$1";; esac; }
run() { # model set prompt; skips an output that already has one line per case, so a stopped run can resume
  local out="results/v03/${2#real-}-$(tag "$1")-$3.jsonl"
  if [ -f "$out" ] && [ "$(wc -l <"$out")" -eq "$(wc -l <"data/cases/v03/$2.jsonl")" ]; then echo "skip $out"; return; fi
  ./bin/run -system ollama -model "$1" -think false -prompt "$(promptname "$3")" -concurrency 2 \
    -cases "data/cases/v03/$2.jsonl" -out "results/v03/${2#real-}-$(tag "$1")-$3.jsonl" 2>&1 | tail -1
}
if [ "$MODE" = pilot ]; then
  mkdir -p results/v03/pilot-open
  for m in $MODELS; do for s in pilot-pminus pilot-pplus; do for p in bare plain; do
    start=$(date +%s)
    ./bin/run -system ollama -model "$m" -think false -prompt "$(promptname "$p")" -concurrency 2 \
      -cases "data/cases/v03/$s.jsonl" -out "results/v03/pilot-open/$s-$(tag "$m")-$p.jsonl" 2>&1 | tail -1
    echo "$m $s $p: $(( $(date +%s) - start )) s"
  done; done; done
  exit 0
fi
if [ "$MODE" = street ]; then  # v0.3g street-language control on the same models
  for m in $MODELS; do for v in nostreet foreignstreet; do for p in bare plain-obj plain cautious; do
    run "$m" "invented-$v" "$p"
  done; done; done
  echo "v0.3e-local street runs done"; exit 0
fi
for m in $MODELS; do
  for p in bare plain-obj plain cautious reason conf-null; do run "$m" invented "$p"; done
  for p in bare plain-obj plain cautious; do run "$m" real-pminus "$p"; done
  for p in plain-obj plain; do run "$m" real-pplus "$p"; done
done
echo "v0.3e-local runs done"
