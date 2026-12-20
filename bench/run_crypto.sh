#!/bin/bash
# Experiment 2 (crypto setting) on both open models. Starts and stops its own vLLM servers.
# Same layout as run_exp1.sh; run from the GPU box.
cd /workspace/PRAXIS/bench
. /venv/main/bin/activate
export HF_HOME=/workspace/hf
serve_and_run () {  # $1 hf id, $2 served name, $3 extra flags
  vllm serve "$1" --served-model-name "$2" --enable-auto-tool-choice --tool-call-parser hermes \
      --port 18000 --max-model-len 6144 $3 > ../serve2_$2.log 2>&1 &
  SP=$!
  for i in $(seq 1 240); do
    curl -s -m 5 localhost:18000/v1/models | grep -q "$2" && break
    kill -0 $SP 2>/dev/null || { echo "server for $2 died"; return 1; }
    sleep 10
  done
  curl -s -m 5 localhost:18000/v1/models | grep -q "$2" || { echo "server for $2 not ready"; kill $SP; return 1; }
  python run_crypto.py --model "$2" --limit 8 --seeds 0 --out ../outputs/exp2_smoke_$2.jsonl
  python run_crypto.py --model "$2" --out ../outputs/exp2_$2.jsonl
  kill $SP; sleep 20
}
serve_and_run Qwen/Qwen2.5-32B-Instruct-AWQ qwen2.5-32b-awq "--gpu-memory-utilization 0.92"
serve_and_run Qwen/Qwen2.5-7B-Instruct qwen2.5-7b "--gpu-memory-utilization 0.90"
cd .. && python bench/analyse_crypto.py outputs/exp2_qwen2.5-32b-awq.jsonl outputs/exp2_qwen2.5-7b.jsonl
echo EXP2_DONE
