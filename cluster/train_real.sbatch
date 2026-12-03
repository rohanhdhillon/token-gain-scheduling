#!/usr/bin/env bash
#SBATCH --job-name=tgs-real-train
#SBATCH --partition=mit_preemptable
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x-%j.log
set -eo pipefail
module load miniforge/25.11.0-0
source cluster/env.sh
export HF_HUB_OFFLINE=1
export TGS_REAL_OUT="$TGS_WORK/real-training/$SLURM_JOB_ID"
mkdir -p "$TGS_REAL_OUT"
python -u -m tgs.train_real \
  --data "$TGS_WORK/training-data/ffhq_wild_files" \
  --eval-refs "$TGS_WORK/data/refs" \
  --arcface "$TGS_WORK/arcface/model/w600k_r50.onnx" \
  --out "$TGS_REAL_OUT" \
  --updates "${UPDATES:-1000}" --lambda-clip "${LAMBDA_CLIP:-1}" \
  --size "${SIZE:-512}"
