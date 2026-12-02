#!/usr/bin/env bash
#SBATCH --job-name=tgs-demo
#SBATCH --partition=mit_normal_gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x-%j.log
# The interactive demo on a GPU node (needs: pip install -r demo/requirements.txt).
#   sbatch cluster/demo.sbatch serve   # then run the SSH tunnel line printed in the log
#   sbatch cluster/demo.sbatch smoke   # headless end-to-end check, images under $TGS_WORK/demo-smoke
# "serve" listens on the cluster network without a password for the job's lifetime;
# cancel the job when the session ends.
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
module load miniforge/25.11.0-0
source cluster/env.sh
export HF_HUB_OFFLINE=1 GRADIO_ANALYTICS_ENABLED=False
mode="${1:-serve}"
case "$mode" in
  serve)
    port=$((7860 + ${SLURM_JOB_ID:-0} % 1000))
    echo "On your laptop: ssh -N -L 7860:$(hostname):$port engaging   then open http://localhost:7860"
    python -u -m demo.app --host 0.0.0.0 --port "$port" --examples "$TGS_WORK/data/refs" ;;
  smoke)
    python -u -m demo.app --smoke "$TGS_WORK/demo-smoke/${SLURM_JOB_ID:-local}" --examples "$TGS_WORK/data/refs" ;;
  *) echo "Expected serve or smoke" >&2; exit 2 ;;
esac
