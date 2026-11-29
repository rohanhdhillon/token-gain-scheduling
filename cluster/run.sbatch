#!/usr/bin/env bash
#SBATCH --job-name=tgs-baselines
#SBATCH --partition=mit_normal_gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=08:00:00
#SBATCH --output=logs/%x-%A_%a.log
set -eo pipefail
module load miniforge/25.11.0-0
source cluster/env.sh
export HF_HUB_OFFLINE=1
export TGS_REVISION="${TGS_REVISION:-$(git rev-parse HEAD)}"
mode="${1:-smoke}"
case "$mode" in
  smoke) manifest=smoke; shard=0; shards=1 ;;
  all) manifest=full; shard="${SLURM_ARRAY_TASK_ID:?submit as a zero-based array}"; shards="${SLURM_ARRAY_TASK_COUNT:?}" ;;
  *) echo "Expected smoke or all" >&2; exit 2 ;;
esac
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
python -u -m tgs.run --method "$mode" --manifest "$TGS_WORK/data/$manifest.jsonl" \
  --out "$TGS_WORK/runs/$TGS_REVISION/$mode" --shard "$shard" --shards "$shards"
