#!/bin/bash
# Experiment 8 runs and the unfinished Kimi part of Experiment 7b. Rules: research/exp8_design.md,
# written before any of these calls. Every runner is checkpointed, so this script can be stopped
# and started again; finished rows are kept and errored rows are run again.
#
#   export AWS_BEARER_TOKEN_BEDROCK=...      # never commit this
#   bash bench/run_followup.sh               # all steps; or: bash bench/run_followup.sh kimi7b 8c 8d
set -u
: "${AWS_BEARER_TOKEN_BEDROCK:?set the Bedrock key first}"
export PRAXIS_RETRIES="${PRAXIS_RETRIES:-30}"
cd "$(dirname "$0")/.." || exit 1
STEPS="${*:-kimi7b 8c 8d}"
OPUS="global.anthropic.claude-opus-4-6-v1"; KIMI="global.moonshotai.kimi-k3.1"; PIX="us.mistral.pixtral-large-2502-v1:0"

errors() { grep -c '"error"' "$1" 2>/dev/null || true; }
until_clean() {           # until_clean OUT command...   (at most four passes)
  local out="$1"; shift
  for pass in 1 2 3 4; do
    "$@" --out "$out" || return 1
    [ "$(errors "$out")" = 0 ] && return 0
    echo "$out: $(errors "$out") errored rows after pass $pass; waiting 120 s"; sleep 120
  done
  echo "STILL ERRORS in $out"; return 1
}
# same sampling settings per model as in Experiment 6b: Opus and Kimi need the 2000-token floor, Pixtral does not
settings() { case "$1" in "$PIX") unset PRAXIS_MIN_TOKENS; C="${PRAXIS_CONCURRENCY:-2}";; *) export PRAXIS_MIN_TOKENS=2000; C="${PRAXIS_CONCURRENCY:-4}";; esac; }

for S in $STEPS; do case "$S" in
kimi7b)   # Experiment 7b on Kimi: the action calls that stopped at 672 of 1,080, then the analysis
  settings "$KIMI"; T=$(echo "$KIMI" | tr '/:' '__')
  until_clean "outputs/exp7_qact_$T.jsonl" python bench/run_qgate.py --model "$KIMI" --base-url bedrock --concurrency "$C" --phase act &&
  python bench/analyse_qgate.py "outputs/exp7_qscore_$T.jsonl" "outputs/exp7_qact_$T.jsonl" "outputs/exp6_$T.jsonl" --out "outputs/exp7_qgate_$T.json" ;;
8c)       # repaired crypto items (v2), 18 families
  for M in "$PIX" "$KIMI" "$OPUS"; do settings "$M"; T=$(echo "$M" | tr '/:' '__')
    until_clean "outputs/exp8c_$T.jsonl" python bench/run_crypto.py --items v2 --model "$M" --base-url bedrock --concurrency "$C" \
        --conds A0,IN,IN_GEN,IN_CHK,IN_CHK2 &&
    python bench/analyse_crypto.py "outputs/exp8c_$T.jsonl" --out "outputs/exp8c_summary_$T.txt"
  done ;;
8d)       # institutional items (Experiment 1 set, unchanged), 18 more families
  for M in "$PIX" "$KIMI" "$OPUS"; do settings "$M"; T=$(echo "$M" | tr '/:' '__')
    until_clean "outputs/exp8d_$T.jsonl" python bench/run_exp1.py --model "$M" --base-url bedrock --concurrency "$C" \
        --conds A0,IN,IN_GEN,IN_CHK
  done ;;
*) echo "unknown step $S";;
esac; done
echo FOLLOWUP_DONE
