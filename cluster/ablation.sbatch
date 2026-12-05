#!/usr/bin/env bash
#SBATCH --job-name=tgs-ablation
#SBATCH --partition=mit_normal_gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x-%j.log
# Gain-schedule ablation on the full benchmark, with baselines (c) and (d) regenerated
# at the same K on the same GPU so every comparison is exactly paired.
#   sbatch cluster/ablation.sbatch generate   # images under $TGS_WORK/runs/$TGS_REVISION/$NAME
#   sbatch cluster/ablation.sbatch score      # evaluation.score and evaluation.faces per configuration
#   sbatch cluster/ablation.sbatch all        # both, in one job
# Defaults: STEPS=4, SCHEDULES=experiments/schedules/handset.json, NAME=handset, MANIFEST=full.jsonl,
# BASELINES="c d" (CFG 1.5 for d; empty for none), SEEDS=42 (space-separated for several), NOISE=shared
# (or per-case: each case starts from its own noise instead of one latent shared by all cases). For example
#   sbatch --export=ALL,STEPS=8,SCHEDULES=experiments/schedules/k8.json,NAME=k8 cluster/ablation.sbatch generate
# Both steps resume: resubmitting skips finished images and scores.
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
module load miniforge/25.11.0-0
source cluster/env.sh
export HF_HUB_OFFLINE=1
rev=$(git rev-parse --short HEAD)
[ -z "$(git status --porcelain)" ] || rev="$rev-dirty"
export TGS_REVISION="${TGS_REVISION:-$rev}"
steps="${STEPS:-4}"
schedules="${SCHEDULES:-experiments/schedules/handset.json}"
name="${NAME:-handset}"
run="$TGS_WORK/runs/$TGS_REVISION/$name"
data="$TGS_WORK/data"
manifest="$data/${MANIFEST:-full.jsonl}"
baselines="${BASELINES-c d}"
seeds="${SEEDS:-42}"
noise="${NOISE:-shared}"
mode="${1:-generate}"
# A diagnostic only: a GPU not yet visible at start must not kill the job.
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv || echo "nvidia-smi unavailable"
generate() {
  mkdir -p "$run"
  # The code may be uncommitted, so keep the exact source next to the images, once per job
  # (several jobs may add configurations to the same run).
  tag="${SLURM_JOB_ID:-local}"
  git status --porcelain > "$run/code-$tag.status"
  tar czf "$run/code-$tag.tgz" --exclude=__pycache__ tgs evaluation experiments cluster benchmark
  for method in $baselines; do
    python -u -m tgs.run --method "$method" --steps "$steps" $([ "$method" = d ] && echo --cfg 1.5) \
      --manifest "$manifest" --out "$run" --seed $seeds --noise "$noise"
  done
  python -u -m tgs.run --method tgs --schedules "$schedules" --manifest "$manifest" --out "$run" --seed $seeds \
    --noise "$noise"
}
score() {
  eval="$TGS_WORK/eval/$TGS_REVISION/$name"
  python -u -m evaluation.score --run "$run" --manifest "$manifest" --out "$eval/scores"
  python -u -m evaluation.faces --run "$run" --manifest "$manifest" --out "$eval/faces"
}
case "$mode" in
  generate) generate ;;
  score) score ;;
  all) generate; score ;;
  *) echo "Expected generate, score or all" >&2; exit 2 ;;
esac
