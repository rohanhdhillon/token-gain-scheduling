#!/usr/bin/env bash
#SBATCH --job-name=tgs-baselines
#SBATCH --partition=vision-shared-titanrtx
#SBATCH --gres=gpu:titan_rtx:1
#SBATCH --qos=shared-if-available
#SBATCH --account=vision-billf
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=1-00:00:00
#SBATCH --output=logs/%x-%A_%a.log
# CSAIL vision-cluster twin of cluster/run.sbatch. Generates the baseline sweep.
#   sbatch cluster/run.csail.sbatch smoke
#   sbatch --array=0-47%8 cluster/run.csail.sbatch all
#
# Differences from the Engaging script, all of them site constraints:
#   * No miniforge module and no venv. cluster/env.csail.sh activates a conda
#     prefix under the group scratch directory instead.
#   * GPU choice. The proposal asks for an A6000 and the site has five
#     (improbablex005-009), but all five are down or draining. The RTX 6000 Ada
#     nodes are the closest substitute and were saturated on host memory, so the
#     sweep runs on Titan RTX, where eight GPUs were free. The GRES type is
#     pinned rather than left generic for two reasons: every record stores
#     torch.cuda.get_device_name and tgs.run refuses to overwrite a record
#     generated on different hardware, so pinning is what makes a resubmission
#     resumable; and a sweep spread over mixed GPUs would make the latency
#     column in efficiency.csv uninterpretable. The A6000-class per-stage
#     latency comes from cluster/eval.csail.sbatch profile instead.
#   * TGS_REVISION is pinned instead of read from git rev-parse HEAD: this
#     branch gets committed while the array is queued, and a moving HEAD would
#     scatter one sweep over several output directories.
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
source cluster/env.csail.sh
export HF_HUB_OFFLINE=1
export TGS_REVISION="${TGS_REVISION:-0e6688464c9a4991330bd31ab0c5628b45d5e661}"
mode="${1:-smoke}"
case "$mode" in
  smoke) manifest=smoke; shard=0; shards=1 ;;
  all) manifest=full; shard="${SLURM_ARRAY_TASK_ID:?submit as a zero-based array}"; shards="${SLURM_ARRAY_TASK_COUNT:?}" ;;
  *) echo "Expected smoke or all" >&2; exit 2 ;;
esac
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
python -u -m tgs.run --method "$mode" --manifest "$TGS_WORK/data/$manifest.jsonl" \
  --out "$TGS_WORK/runs/$TGS_REVISION/$mode" --shard "$shard" --shards "$shards"
