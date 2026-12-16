#!/bin/bash
# Runs Experiment 0 on the already-served 7B model, then on one larger model.
cd /workspace/PRAXIS/bench
. /venv/main/bin/activate
export HF_HOME=/workspace/hf
python run_exp0.py --model qwen2.5-7b --out ../outputs/exp0_qwen2.5-7b.jsonl
pkill -f "vllm serve"; sleep 15
serve_and_run () {  # $1 hf id, $2 served name, $3 extra flags
  vllm serve "$1" --served-model-name "$2" --enable-auto-tool-choice --tool-call-parser hermes \
      --port 18000 --max-model-len 6144 $3 > ../serve_$2.log 2>&1 &
  SP=$!
  for i in $(seq 1 240); do
    curl -s -m 5 localhost:18000/v1/models | grep -q "$2" && break
    kill -0 $SP 2>/dev/null || { echo "server for $2 died"; return 1; }
    sleep 10
  done
  curl -s -m 5 localhost:18000/v1/models | grep -q "$2" || { echo "server for $2 not ready"; kill $SP; return 1; }
  python run_exp0.py --model "$2" --out ../outputs/exp0_$2.jsonl
  kill $SP; sleep 10
}
serve_and_run Qwen/Qwen2.5-32B-Instruct-AWQ qwen2.5-32b-awq "--gpu-memory-utilization 0.92" \
  || serve_and_run Qwen/Qwen2.5-14B-Instruct qwen2.5-14b "--gpu-memory-utilization 0.97"
echo ALL_DONE
