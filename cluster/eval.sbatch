#!/usr/bin/env bash
#SBATCH --job-name=tgs-eval
#SBATCH --partition=mit_normal_gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x-%A_%a.log
# Score Rohan's benchmark images, record every face in them, or profile latency by stage.
#   sbatch --array=0-12 cluster/eval.sbatch score    # one task per configuration (no array: all of them)
#   sbatch --array=0-12 cluster/eval.sbatch faces    # per-face records for evaluation.failures
#   sbatch --gres=gpu:<A6000 type>:1 cluster/eval.sbatch profile
# Inputs are read only. Override TGS_RUN, TGS_DATA or TGS_EVAL to point elsewhere.
set -eo pipefail
module load miniforge/25.11.0-0
source cluster/env.sh
export HF_HUB_OFFLINE=1
rev=105c55d990c88525a6dbded99fb84e8bfc2e1c0a
rohan=/home/rohand29/orcd/scratch/fastcomposer-tgs
run="${TGS_RUN:-$rohan/runs/$rev/all}"
data="${TGS_DATA:-$rohan/data}"
out="${TGS_EVAL:-$TGS_WORK/eval/$rev}"
mode="${1:-score}"
index=${SLURM_ARRAY_TASK_ID:+--index $SLURM_ARRAY_TASK_ID}
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv || echo "nvidia-smi unavailable"
case "$mode" in
  score)
    python -u -m evaluation.score --run "$run" --manifest "$data/full.jsonl" --out "$out/scores" $index ;;
  faces)
    python -u -m evaluation.faces --run "$run" --manifest "$data/full.jsonl" --out "$out/faces" $index ;;
  profile)
    python -u -m evaluation.profile --manifest "$data/full.jsonl" \
      --out "$out/profile/stages-${SLURM_JOB_ID:-local}.jsonl" ;;
  *) echo "Expected score, faces or profile" >&2; exit 2 ;;
esac
