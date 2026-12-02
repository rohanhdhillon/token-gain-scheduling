#!/usr/bin/env bash
#SBATCH --job-name=tgs-kv-grid
#SBATCH --partition=mit_normal_gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --output=logs/%x-%j.log
# Real-model check of separate key and value gains and the key x value gain grid.
#   mkdir -p logs && sbatch cluster/kv_grid.sbatch
# Override -p/--gres on the command line for other hardware; the GPU is recorded.
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
module load miniforge/25.11.0-0
source cluster/env.sh
export HF_HUB_OFFLINE=1
rev=$(git rev-parse HEAD)
[ -z "$(git status --porcelain)" ] || rev="$rev-dirty"
export TGS_REVISION="${TGS_REVISION:-$rev}"
# A diagnostic only: a GPU not yet visible at start must not kill the job.
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv || echo "nvidia-smi unavailable"
python -u -m experiments.kv_grid --manifest "$TGS_WORK/data/full.jsonl" --out "$TGS_WORK/kv-grid/$TGS_REVISION"
