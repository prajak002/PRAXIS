#!/bin/bash
cd /workspace/PRAXIS/bench
. /venv/main/bin/activate
export HF_HOME=/workspace/hf
serve_and_run () {
  vllm serve "$1" --served-model-name "$2" --enable-auto-tool-choice --tool-call-parser hermes \
      --port 18000 --max-model-len 6144 $3 > ../serve1c_$2.log 2>&1 &
  SP=$!
  for i in $(seq 1 240); do
    curl -s -m 5 localhost:18000/v1/models | grep -q "$2" && break
    kill -0 $SP 2>/dev/null || { echo "server for $2 died"; return 1; }
    sleep 10
  done
  python run_exp1.py --model "$2" --conds PR5,PRX --out ../outputs/exp1c_$2.jsonl
  kill $SP; sleep 20
}
serve_and_run Qwen/Qwen2.5-32B-Instruct-AWQ qwen2.5-32b-awq "--gpu-memory-utilization 0.92"
serve_and_run Qwen/Qwen2.5-7B-Instruct qwen2.5-7b "--gpu-memory-utilization 0.90"
echo EXP1C_DONE
