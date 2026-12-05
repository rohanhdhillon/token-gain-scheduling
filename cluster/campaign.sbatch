#!/usr/bin/env bash
#SBATCH --job-name=tgs-campaign
#SBATCH --partition=ou_bcs_high
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%x-%j.log
# Several stages in one GPU job, in order, so a short queue holds a long plan.
#   sbatch cluster/campaign.sbatch profile "knobs:4:experiments/schedules/k4_knobs.json:c d:42"
# A stage is one of
#   profile        evaluation.profile on this GPU
#   search-smoke   experiments.search on 12 dev cases with a budget of 2 (fails fast if anything is broken)
#   search         experiments.search on all dev cases; writes $TGS_WORK/search/$TGS_REVISION-k4/selected.json
#   NAME:STEPS:SCHEDULES:BASELINES:SEEDS[:MANIFEST]
#                  cluster/ablation.sbatch all (generate, score, faces) with those settings; MANIFEST is a
#                  file in $TGS_WORK/data (default full.jsonl)
# Ablation stages resume when the job is resubmitted. Runs land under $TGS_WORK/runs/$TGS_REVISION and
# $TGS_WORK/eval/$TGS_REVISION.
# A failed stage is reported and the next one still runs. Stages run in subshells of this script so they
# keep its environment, including the module command.
cd "${SLURM_SUBMIT_DIR:-$PWD}"
export TGS_REVISION="${TGS_REVISION:-dec3}"
failed=0
for stage in "$@"; do
  echo "=== $stage: start $(date)"
  if [ "$stage" = profile ] || [ "$stage" = search ] || [ "$stage" = search-smoke ]; then
    (
      set -eo pipefail
      module load miniforge/25.11.0-0
      source cluster/env.sh
      export HF_HUB_OFFLINE=1
      manifest="$TGS_WORK/data/full.jsonl"
      case "$stage" in
        profile)
          out="$TGS_WORK/eval/$TGS_REVISION/profile"
          mkdir -p "$out"
          python -u -m evaluation.profile --manifest "$manifest" --out "$out/stages-${SLURM_JOB_ID:-local}.jsonl" ;;
        search-smoke)
          python -u -m experiments.search --manifest "$manifest" --out "$TGS_WORK/search/$TGS_REVISION-smoke" \
            --limit 12 --budget 2 --box 0 ;;
        search)
          python -u -m experiments.search --manifest "$manifest" --out "$TGS_WORK/search/$TGS_REVISION-k4" \
            --budget "${SEARCH_BUDGET:-70}" ;;
      esac
    )
  else
    IFS=: read -r name steps schedules baselines seeds manifest <<< "$stage"
    (
      export NAME="$name" STEPS="$steps" SCHEDULES="$schedules" BASELINES="$baselines" SEEDS="$seeds"
      export MANIFEST="${manifest:-full.jsonl}"
      set -- all
      source cluster/ablation.sbatch
    )
  fi
  status=$?
  [ "$status" -eq 0 ] || failed=1
  echo "=== $stage: exit $status at $(date)"
done
exit "$failed"
