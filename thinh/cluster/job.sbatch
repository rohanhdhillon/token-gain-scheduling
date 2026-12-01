#!/bin/bash
# Generic GPU job on MIT ORCD Engaging. Usage (from ~/tinyml):
#   sbatch -J NAME thinh/cluster/job.sbatch "python thinh/h2/h2_response.py ... --out_dir runs/X" ["python thinh/h2/analyze_h2.py runs/X"]
# Each argument is one command, run in order. Commands resume from their output files if resubmitted.
# B200 nodes are excluded on purpose: torch 2.1.2 (pinned by FastComposer) has no sm_100 kernels.
#SBATCH -p mit_normal_gpu
#SBATCH --gres=gpu:h100:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 06:00:00
#SBATCH -o logs/%x-%j.out

set -uo pipefail
cd "$HOME/tinyml"
export PATH="$HOME/tinyml/fcenv/bin:$PATH"
export HF_HOME="$HOME/tinyml/hf" TORCH_HOME="$HOME/tinyml/torchhub" HF_HUB_DISABLE_TELEMETRY=1 PYTHONUNBUFFERED=1
echo "host=$(hostname) job=$SLURM_JOB_ID start=$(date '+%F %T')"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
rc=0
for cmd in "$@"; do
  echo "=== $(date '+%F %T') RUN: $cmd"
  eval "$cmd" || { rc=$?; echo "=== FAILED (exit $rc): $cmd"; break; }
done
echo "=== $(date '+%F %T') END rc=$rc"
exit $rc
