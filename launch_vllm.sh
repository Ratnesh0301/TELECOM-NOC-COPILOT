#!/bin/bash
# Launch vLLM OpenAI-compatible server for the NOC Copilot
# Requires: pip install vllm
# For Mistral-7B with function calling:

MODEL=${VLLM_MODEL:-"mistralai/Mistral-7B-Instruct-v0.3"}
PORT=${VLLM_PORT:-8000}
GPU_MEM=${GPU_MEM_UTIL:-0.85}

echo "Launching vLLM server..."
echo "  Model : $MODEL"
echo "  Port  : $PORT"

python -m vllm.entrypoints.openai.api_server \
    --model "$MODEL" \
    --port "$PORT" \
    --gpu-memory-utilization "$GPU_MEM" \
    --enable-auto-tool-choice \
    --tool-call-parser mistral \
    --max-model-len 8192 \
    --dtype auto

# For Llama-3.1-8B-Instruct use:
#   --tool-call-parser llama3_json
#   --model meta-llama/Meta-Llama-3.1-8B-Instruct
