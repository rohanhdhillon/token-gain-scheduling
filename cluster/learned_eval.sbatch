#!/usr/bin/env bash
#SBATCH --job-name=tgs-learned-eval
#SBATCH --partition=mit_normal_gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x-%A_%a.log
set -eo pipefail
module load miniforge/25.11.0-0
source cluster/env.sh
export HF_HUB_OFFLINE=1 TGS_REVISION=learned-real-ffhq
run="$TGS_WORK/real-training/eval-images"
scores="$TGS_WORK/real-training/eval-scores"
manifest="$TGS_WORK/data/full.jsonl"
mode="${1:?generate or score}"
case "$mode" in
  generate)
    python -u -m tgs.run --method tgs \
      --schedules "${SCHEDULES:-$TGS_WORK/real-training/learned_schedules.json}" \
      --manifest "$manifest" --out "$run" \
      --shard "$SLURM_ARRAY_TASK_ID" --shards "${SHARDS:-4}" ;;
  score)
    python -u -m evaluation.score --run "$run" --manifest "$manifest" \
      --out "$scores" --index "$SLURM_ARRAY_TASK_ID" ;;
  *) echo "Expected generate or score" >&2; exit 2 ;;
esac
