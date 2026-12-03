#!/usr/bin/env bash
# v0.3h (review fixes 2 and 3, 3 Dec 2026): confidence + "empty v allowed", objects + "empty v allowed",
# a neutral numeric side field, and a second base prompt (v2) with and without the confidence field.
# Claude on the Batch API at defaults (as v0.3); local models through Ollama at temperature 0 (as v0.3).
# Usage: scripts/v03h_run.sh pilot | claude-abl MODEL | claude-v2 MODEL | claude MODEL | fable | fable-abl | local | llama-street | gemini
# gemini/llama-street also fill the street control and the v0.3 format ablations (OpenCode Go models: held).
set -uo pipefail
cd "$(dirname "$0")/.."
go build -o bin/run.new ./cmd/run && mv -f bin/run.new bin/run || exit 1  # atomic swap: running phases keep their binary
mkdir -p results/v03 results/v03h-pilot
ABL="conf-empty obj-empty num-len"; V2="v2-obj v2-conf"
crun() { # model cases out prompt
  ./bin/run -system claude -model "$1" -prompt "$4" -batch -cases "data/cases/v03/$2.jsonl" -out "$3" 2>&1 \
    | grep -E 'submitted|usage|predictions|: (parse|batch errored|refusal)|rror'; }
case "${1:?pilot|claude MODEL|fable|local}" in
  pilot)  # 12 invented towns, two prompts per model: token usage for the cost estimate
    for m in claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5 claude-fable-5-2; do
      for p in conf-empty v2-conf; do crun $m pilot-invented-12 "results/v03h-pilot/invented-$m-$p.jsonl" $p & done
    done ;;
  claude) m=${2:?model}  # three runs on invented towns (as the v0.3 Claude format cells), one on real addresses
    for r in 1 2 3; do for p in $ABL $V2; do crun $m invented "results/v03/invented-$m-$p-r$r.jsonl" $p & done; done
    for p in $V2; do crun $m real-pminus "results/v03/pminus-$m-$p.jsonl" $p & done ;;
  claude-abl) m=${2:?model}  # the three ablation prompts, three runs on invented towns
    for r in 1 2 3; do for p in $ABL; do crun $m invented "results/v03/invented-$m-$p-r$r.jsonl" $p & done; done ;;
  claude-v2) m=${2:?model}   # second base prompt: one run on invented towns, one on real addresses
    for p in $V2; do crun $m invented "results/v03/invented-$m-$p-r1.jsonl" $p & crun $m real-pminus "results/v03/pminus-$m-$p.jsonl" $p & done ;;
  fable-abl)  # the three ablation prompts, one run
    for p in $ABL; do crun claude-fable-5-2 invented "results/v03/invented-claude-fable-5-2-$p.jsonl" $p & done ;;
  fable)  # one run, invented towns only (cost)
    for p in $ABL $V2; do crun claude-fable-5-2 invented "results/v03/invented-claude-fable-5-2-$p.jsonl" $p & done ;;
  local)  # free; sequential to keep the laptop responsive
    for mm in qwen3:14b:qwen3-14b gemma4:12b-it-q4_K_M:gemma4-12b llama3.1:8b:llama3.1-8b; do
      M=${mm%:*}; T=${mm##*:}; TH=(); [ $T = llama3.1-8b ] || TH=(-think false)  # as v0.3e / v0.3
      for p in $ABL $V2; do
        ./bin/run -system ollama -model "$M" ${TH[@]+"${TH[@]}"} -prompt $p -concurrency 2 -cases data/cases/v03/invented.jsonl -out "results/v03/invented-$T-$p.jsonl" 2>&1 | tail -1
      done
      for p in $V2; do
        ./bin/run -system ollama -model "$M" ${TH[@]+"${TH[@]}"} -prompt $p -concurrency 2 -cases data/cases/v03/real-pminus.jsonl -out "results/v03/pminus-$T-$p.jsonl" 2>&1 | tail -1
      done
    done ;;
  llama-street)  # street control for Llama 3.1 8B (the other two local models ran it in v0.3g)
    flag() { case "$1" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$1";; esac; }
    for v in nostreet foreignstreet; do for p in bare plain-obj plain cautious; do
      ./bin/run -system ollama -model llama3.1:8b -prompt "$(flag $p)" -concurrency 2 -cases "data/cases/v03/invented-$v.jsonl" \
        -out "results/v03/invented-$v-llama3.1-8b-$p.jsonl" 2>&1 | tail -1
    done; done ;;
  gemini)  # free tier, 7 s spacing, resumable after the daily cap (-skip-done); needs GEMINI_API_KEY
    G=gemini-3.5-flash-lite
    flag() { case "$1" in bare) echo plain-noconf;; cautious) echo grounded;; *) echo "$1";; esac; }
    g() { ./bin/run -system gemini -model $G -prompt "$(flag $2)" -concurrency 1 -interval 7s -skip-done -cases "data/cases/v03/$1.jsonl" -out "$3" 2>&1 | tail -1
          if grep -q 'not run: daily quota' "$3"; then echo "daily cap reached ($3); rerun later"; exit 3; fi; }
    for p in $ABL $V2 reason conf-null conf-alt1 conf-alt2; do g invented $p "results/v03/invented-$G-$p.jsonl"; done
    for v in nostreet foreignstreet; do for p in bare plain-obj plain cautious; do g invented-$v $p "results/v03/invented-$v-$G-$p.jsonl"; done; done ;;
  *) echo "unknown phase"; exit 2 ;;
esac
wait
echo "v0.3h $1 done"
