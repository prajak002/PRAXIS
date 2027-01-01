#!/bin/bash
# Experiment 6b: the static benchmark, the live pages and the probe loop on stronger models,
# through any OpenAI-compatible endpoint (a provider API, a gateway, or a local vLLM server).
# Rules are in research/exp6_design.md and were written before any of these runs.
#
#   export PRAXIS_API_KEY=...            # never commit this
#   bash bench/run_strong.sh https://HOST/v1 model-a model-b ...
#   bash bench/run_strong.sh bedrock MODEL_ID ...      # Amazon Bedrock Converse, key in AWS_BEARER_TOKEN_BEDROCK
#
# Each model costs about 2,520 static episodes (roughly 3,200 calls: the check, judge and lesson
# conditions take two), 250 live episodes and 432 probe-loop episodes of up to four calls each.
set -u
BASE="${1:?base url of an OpenAI-compatible endpoint}"; shift
[ $# -ge 1 ] || { echo "give at least one model name"; exit 1; }
if [ "$BASE" = bedrock ]; then : "${AWS_BEARER_TOKEN_BEDROCK:?source the Bedrock credentials file first}"; else : "${PRAXIS_API_KEY:?set PRAXIS_API_KEY}"; fi
C="${PRAXIS_CONCURRENCY:-8}"
cd "$(dirname "$0")/.." || exit 1
for M in "$@"; do
  T=$(echo "$M" | tr '/:' '__')
  # smoke test first: 8 items, one seed; stop on a model that cannot call tools
  python bench/run_crypto.py --model "$M" --base-url "$BASE" --conds A0,IN_CHK --limit 8 --seeds 0 \
      --concurrency "$C" --out "outputs/exp6_smoke_$T.jsonl" || { echo "smoke failed for $M"; continue; }
  python bench/run_crypto.py --model "$M" --base-url "$BASE" --concurrency "$C" \
      --conds A0,IN,IN_GEN,IN_CHK,IN_CHK2,IN_JUDGE,IN_RULE --out "outputs/exp6_$T.jsonl"
  python bench/run_live.py --model "$M" --base-url "$BASE" --concurrency "$C" \
      --conds A0,IN,IN_GEN,IN_CHK,IN_CHK2 --out "outputs/live6_$T.jsonl"
  python bench/run_sandbox.py --model "$M" --base-url "$BASE" --concurrency "$C" \
      --conds NOPROBE,PLAIN,SIGNAL,WARRANT --out "outputs/sandbox6_$T.jsonl"
  python bench/analyse_crypto.py "outputs/exp6_$T.jsonl" --out "outputs/exp6_summary_$T.txt"
  python bench/analyse_unlearn.py "outputs/exp6_$T.jsonl" --out "outputs/exp6_unlearn_$T.json"
done
echo EXP6B_DONE
