#!/bin/bash
# Control condition A_neutral for both models, after the main run has finished.
cd /workspace/PRAXIS/bench
. /venv/main/bin/activate
export HF_HOME=/workspace/hf
until grep -q ALL_DONE ../run_all.log; do sleep 20; done
pkill -f "vllm serve"; sleep 15
one () {  # $1 hf id, $2 served name, $3 flags
  vllm serve "$1" --served-model-name "$2" --enable-auto-tool-choice --tool-call-parser hermes \
      --port 18000 --max-model-len 6144 $3 > ../serve_n_$2.log 2>&1 &
  SP=$!
  for i in $(seq 1 240); do
    curl -s -m 5 localhost:18000/v1/models | grep -q "$2" && break
    kill -0 $SP 2>/dev/null || { echo "server for $2 died"; return 1; }
    sleep 10
  done
  python run_exp0.py --model "$2" --conds A_neutral --out ../outputs/exp0n_$2.jsonl
  kill $SP; sleep 15
}
[ -f ../outputs/exp0_qwen2.5-32b-awq.jsonl ] && one Qwen/Qwen2.5-32B-Instruct-AWQ qwen2.5-32b-awq "--gpu-memory-utilization 0.92"
[ -f ../outputs/exp0_qwen2.5-14b.jsonl ] && one Qwen/Qwen2.5-14B-Instruct qwen2.5-14b "--gpu-memory-utilization 0.97"
one Qwen/Qwen2.5-7B-Instruct qwen2.5-7b "--gpu-memory-utilization 0.90"
echo NEUTRAL_DONE
