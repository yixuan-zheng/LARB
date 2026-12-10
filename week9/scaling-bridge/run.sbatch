#!/bin/bash
#SBATCH --job-name=larb-bridge
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=05:00:00
# Submit with the target GPU profile, for example:
#   sbatch --partition=ice-gpu --gres=gpu:h100:1 \
#     --export=ALL,BRIDGE_ROOT=/path/to/bridge-stage,SLOTS=32 run.sbatch
set -euo pipefail
root=${BRIDGE_ROOT:?}
for ((i=0; i<120; i++)); do
    [[ ! -f "$root/READY" ]] || break
    sleep 10
done
test -f "$root/READY"
cd "$root"
sha256sum -c input.sha256
tmp=$(mktemp -d -t larb-bridge.XXXXXXXX)
trap 'rm -rf "$tmp"' EXIT
cp -r stage/. "$tmp/"
cd "$tmp"
export PILOT_ROOT="$PWD" PYTHONPATH="$PWD:$PWD/repo/week7/scaled-serving/code"
base="${LARB_BASE_ROOT:-$HOME/scratch/CS6222-qwen3-baseline}"
export LARB_MODEL_PATH="${LARB_MODEL_PATH:-$base/hf-cache/hub/models--Qwen--Qwen3-4B/snapshots/1cfa9a7208912126459214e8b04321603b3df60c}"
export LARB_ADAPTER="${LARB_ADAPTER:-$HOME/scratch/larb-serving-replication.g6861sld/coin-final.nXlSufPT/adapter}"
export LARB_PYTHON="${LARB_PYTHON:-$base/vllm-proof-env/bin/python}"
export PILOT_EVIDENCE_DIR="$root/results-$SLOTS-$SLURM_JOB_ID"
export LARB_MAX_NUM_SEQS="$SLOTS" LARB_THRESHOLD="$((SLOTS/4))"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 VLLM_WORKER_MULTIPROC_METHOD=spawn TOKENIZERS_PARALLELISM=false
nvidia-smi
(cd "$LARB_ADAPTER"; sha256sum -c "$root/adapter.sha256")
timeout --signal=TERM --kill-after=30s 265m "$LARB_PYTHON" -u bridge.py
