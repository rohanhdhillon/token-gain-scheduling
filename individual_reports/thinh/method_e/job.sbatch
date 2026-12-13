#!/usr/bin/env bash
#SBATCH --partition=mit_normal_gpu
#SBATCH --gres=gpu:l40s:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=06:00:00
#SBATCH --output=logs/%x-%A_%a.log
# Thinh's TGS (e) / H3 runs on Rohan's pipeline. From the repo root:
#   sbatch -J NAME [--array=0-N] individual_reports/thinh/method_e/job.sbatch "cmd" ...
# $SHARD and $SHARDS come from the array.
set -uo pipefail
module load miniforge/25.11.0-0
source cluster/env.sh
export HF_HUB_OFFLINE=1 PYTHONUNBUFFERED=1
export SHARD=${SLURM_ARRAY_TASK_ID:-0} SHARDS=${SLURM_ARRAY_TASK_COUNT:-1}
echo "host=$(hostname) job=${SLURM_JOB_ID} shard=$SHARD/$SHARDS $(nvidia-smi --query-gpu=name --format=csv,noheader)"
for cmd in "$@"; do
  echo "=== $(date '+%F %T') RUN: $cmd"
  eval "$cmd" || { echo "=== FAILED: $cmd"; exit 1; }
done
echo "=== $(date '+%F %T') END"
