#!/bin/bash
# Generic GPU job on MIT ORCD Engaging. Submit from the repository root:
#   sbatch -J NAME individual_reports/thinh/cluster/job.sbatch \
#     "python individual_reports/thinh/h2/h2_response.py ... --out_dir runs/X"
# Each argument is one command, run in order. Commands resume from their output files if resubmitted.
# B200 nodes are excluded on purpose: torch 2.1.2 (pinned by FastComposer) has no sm_100 kernels.
#SBATCH -p mit_normal_gpu
#SBATCH --gres=gpu:h100:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 06:00:00
#SBATCH -o logs/%x-%j.out

set -uo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}" || exit 1
export PATH="$PWD/fcenv/bin:$PATH"
export HF_HOME="${HF_HOME:-$PWD/hf}" TORCH_HOME="${TORCH_HOME:-$PWD/torchhub}"
export HF_HUB_DISABLE_TELEMETRY=1 PYTHONUNBUFFERED=1
echo "host=$(hostname) job=$SLURM_JOB_ID start=$(date '+%F %T')"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
rc=0
for cmd in "$@"; do
  echo "=== $(date '+%F %T') RUN: $cmd"
  eval "$cmd" || { rc=$?; echo "=== FAILED (exit $rc): $cmd"; break; }
done
echo "=== $(date '+%F %T') END rc=$rc"
exit $rc
