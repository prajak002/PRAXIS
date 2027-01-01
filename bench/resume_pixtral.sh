#!/bin/bash
# Finish Pixtral Large for Experiments 6b and 7 after the run of 31 December stopped on Bedrock
# throttling (HTTP 429). Every runner is checkpointed: finished rows are kept, errored rows and
# rows not yet run are run again. Low concurrency and a long retry budget, protocol unchanged
# (temperature 0.7, the runners' token limits, no PRAXIS_MIN_TOKENS).
#
#   export AWS_BEARER_TOKEN_BEDROCK=...      # never commit this
#   bash bench/resume_pixtral.sh
set -u
: "${AWS_BEARER_TOKEN_BEDROCK:?set the Bedrock key first}"
unset PRAXIS_MIN_TOKENS
M="us.mistral.pixtral-large-2502-v1:0"
T="us.mistral.pixtral-large-2502-v1_0"
C="${PRAXIS_CONCURRENCY:-2}"
export PRAXIS_RETRIES="${PRAXIS_RETRIES:-30}"
cd "$(dirname "$0")/.." || exit 1

errors() { grep -c '"error"' "$1" 2>/dev/null || true; }
# run a command until its output file has no errored row, at most four passes
until_clean() {
  local out="$1"; shift
  for pass in 1 2 3 4; do
    "$@" --out "$out" || return 1
    [ "$(errors "$out")" = 0 ] && return 0
    echo "$out: $(errors "$out") errored rows after pass $pass; waiting 120 s"; sleep 120
  done
  echo "STILL ERRORS in $out"; return 1
}

until_clean "outputs/exp6_$T.jsonl" python bench/run_crypto.py --model "$M" --base-url bedrock --concurrency "$C" \
    --conds A0,IN,IN_GEN,IN_CHK,IN_CHK2,IN_JUDGE,IN_RULE || exit 1
until_clean "outputs/live6_$T.jsonl" python bench/run_live.py --model "$M" --base-url bedrock --concurrency "$C" \
    --conds A0,IN,IN_GEN,IN_CHK,IN_CHK2 || exit 1
until_clean "outputs/sandbox6_$T.jsonl" python bench/run_sandbox.py --model "$M" --base-url bedrock --concurrency "$C" \
    --conds NOPROBE,PLAIN,SIGNAL,WARRANT || exit 1
python bench/analyse_crypto.py "outputs/exp6_$T.jsonl" --out "outputs/exp6_summary_$T.txt"
python bench/analyse_unlearn.py "outputs/exp6_$T.jsonl" --out "outputs/exp6_unlearn_$T.json"

until_clean "outputs/exp7_qscore_$T.jsonl" python bench/run_qgate.py --model "$M" --base-url bedrock --concurrency "$C" \
    --phase score || exit 1
until_clean "outputs/exp7_qact_$T.jsonl" python bench/run_qgate.py --model "$M" --base-url bedrock --concurrency "$C" \
    --phase act || exit 1
python bench/analyse_qgate.py "outputs/exp7_qscore_$T.jsonl" "outputs/exp7_qact_$T.jsonl" "outputs/exp6_$T.jsonl" \
    --out "outputs/exp7_qgate_$T.json"
echo PIXTRAL_DONE
