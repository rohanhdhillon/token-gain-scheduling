#!/usr/bin/env bash
#SBATCH --job-name=tgs-eval
#SBATCH --partition=vision-shared-rtx2080ti
#SBATCH --gres=gpu:1
#SBATCH --qos=shared-if-available
#SBATCH --account=vision-billf
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=1-00:00:00
#SBATCH --output=logs/%x-%A_%a.log
# CSAIL vision-cluster twin of cluster/eval.sbatch. Reads the image tree
# read-only. Override TGS_RUN, TGS_DATA or TGS_EVAL to point elsewhere.
#
# Scoring (MTCNN, FaceNet and CLIP ViT-L/14 at batch 32) fits in 11 GB, so it
# defaults to the 2080 Ti partition, which is where the idle GPUs are. Its
# numbers are GPU-independent.
#   sbatch --array=0-12 cluster/eval.csail.sbatch score
#
# Profiling is a latency measurement, so it must name its hardware. The site's
# A6000 nodes are all down, so run it on the closest available card, RTX 6000
# Ada, and on the Titan RTX that generated the sweep, so the stage breakdown can
# be compared against the sweep's own end-to-end timings. Every row records the
# GPU name.
#   sbatch --partition=vision-shared-rtx6000ada --gres=gpu:rtx_6000_ada:1 --mem=24G \
#       cluster/eval.csail.sbatch profile
#   sbatch --partition=vision-shared-titanrtx --gres=gpu:titan_rtx:1 \
#       cluster/eval.csail.sbatch profile
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
source cluster/env.csail.sh
export HF_HUB_OFFLINE=1
rev="${TGS_REVISION:-0e6688464c9a4991330bd31ab0c5628b45d5e661}"
run="${TGS_RUN:-$TGS_WORK/runs/$rev/all}"
data="${TGS_DATA:-$TGS_WORK/data}"
out="${TGS_EVAL:-$TGS_WORK/eval/$rev}"
mode="${1:-score}"
# A diagnostic must not be able to kill the job. Under "set -e" this one line
# aborted nine shards of the first full sweep with "No devices were found", on a
# node where Slurm had granted gres/gpu=1 but the device was not yet visible at
# process start. torch is the authoritative check and runs a moment later.
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv \
    || echo "(nvidia-smi reported no devices; deferring to torch)"
case "$mode" in
  score)
    python -u -m evaluation.score --run "$run" --manifest "$data/full.jsonl" \
      --out "$out/scores" --index "${SLURM_ARRAY_TASK_ID:?submit as --array=0-12}" ;;
  profile)
    python -u -m evaluation.profile --manifest "$data/full.jsonl" \
      --out "$out/profile/stages-${SLURM_JOB_ID:-local}.jsonl" ;;
  *) echo "Expected score or profile" >&2; exit 2 ;;
esac
