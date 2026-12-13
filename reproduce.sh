#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: ./reproduce.sh [smoke|full|tables] [--setup] [--retrain]

  smoke      Generate and score two cases for the baselines and methods (e) and (f).
  full       Run the full baseline sweep, method (e) and H3, and method (f).
  tables     Rebuild the published method (f) tables and plot from saved scores on CPU.
  --setup    Create a virtual environment and install the dependencies before running.
  --retrain  With full, train all three method (f) schedules before evaluating them.
             Set TGS_TRAIN_DATA to the extracted FFHQ folder and TGS_ARCFACE to the ONNX file.

Set TGS_OUT to change the output base directory (default: runs/reproduction).
Set TGS_PYTHON to choose a Python executable (default: python without --setup,
python3.12 for GPU setup, or python3 for CPU setup).
EOF
}

mode=smoke
case "${1:-}" in
  smoke|full|tables) mode="$1"; shift ;;
esac
setup=
retrain=
for option in "$@"; do
  case "$option" in
    --setup) setup=1 ;;
    --retrain) retrain=1 ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
done
if [[ $retrain && $mode != full ]]; then
  echo "--retrain requires full mode." >&2
  exit 2
fi

cd "$(dirname "${BASH_SOURCE[0]}")"
python_bin="${TGS_PYTHON:-python}"
run() { "$python_bin" -u "$@"; }

workspace="${TGS_OUT:-runs/reproduction}"
out="$workspace/$mode"
method_e=individual_reports/thinh/method_e
learned=individual_reports/brian/learned_gains
schedules="$learned/schedules.json"

if [[ $retrain && (! -d ${TGS_TRAIN_DATA:-} || ! -f ${TGS_ARCFACE:-}) ]]; then
  echo "Set TGS_TRAIN_DATA and TGS_ARCFACE to the inputs described in tgs/TRAINING.md." >&2
  exit 2
fi

if [[ $setup ]]; then
  if [[ $mode == tables ]]; then
    env_dir="$workspace/.venv-cpu"
    bootstrap_python="${TGS_PYTHON:-python3}"
  else
    env_dir="$workspace/.venv-cuda"
    bootstrap_python="${TGS_PYTHON:-python3.12}"
  fi
  if [[ ! -x "$env_dir/bin/python" ]] || ! "$env_dir/bin/python" -m pip --version >/dev/null 2>&1; then
    if ! command -v "$bootstrap_python" >/dev/null; then
      printf 'Install %s with venv support, or set TGS_PYTHON to its path.\n' "$bootstrap_python" >&2
      exit 2
    fi
    "$bootstrap_python" -m venv "$env_dir"
  fi
  python_bin="$env_dir/bin/python"
  echo "Installing dependencies in $env_dir"
  if [[ $mode == tables ]]; then
    run -m pip install numpy matplotlib
  else
    run -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cu128
    run -m pip install -r requirements.txt
    # FaceNet's package metadata pins an older PyTorch than the scorer needs.
    run -m pip install --no-deps facenet-pytorch==2.6.0
  fi
fi

if [[ $mode == tables ]]; then
  run -m experiments.ablation --scores "$learned/raw/eval-scores" \
    --schedules "$schedules" --out "$out/method-f"
  exit 0
fi

run - <<'PY'
import torch

if not torch.cuda.is_available():
    raise SystemExit("A CUDA GPU is required. See the README for setup, or run ./reproduce.sh tables.")
from facenet_pytorch import MTCNN  # Check the optional scorer dependency before generating images.
print(f"Using {torch.cuda.get_device_name(0)} with PyTorch {torch.__version__}")
PY

export TGS_REVISION="${TGS_REVISION:-$(git rev-parse HEAD 2>/dev/null || printf 'local')}"
export HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false
data="$out/data"
baseline="$out/baselines"
estimated="$out/method-e"
trained="$out/method-f"
manifest="$data/$mode.jsonl"
baseline_method=smoke
if [[ $mode == full ]]; then
  baseline_method=all
fi

run -m benchmark.prepare --out "$data"

echo "Generating and scoring baselines"
run -m tgs.run --manifest "$manifest" --method "$baseline_method" --out "$baseline/images"
run -m evaluation.score --manifest "$manifest" --run "$baseline/images" --out "$baseline/scores" --batch 8
if [[ $mode == full ]]; then
  profile="$baseline/profile.jsonl"
  if [[ ! -s $profile ]]; then
    run -m evaluation.profile --manifest "$manifest" --out "$profile.partial"
    mv "$profile.partial" "$profile"
  fi
  run -m evaluation.analyze --scores "$baseline/scores" --profile "$profile" --out "$baseline/results"
else
  run -m evaluation.analyze --scores "$baseline/scores" --out "$baseline/results"
fi

echo "Generating and scoring method (e) and the noise-reinjection ablation"
for config in main tuned; do
  run -m tgs.run_e --manifest "$manifest" --configs "$method_e/configs_$config.json" --out "$estimated/images"
done
run -m evaluation.score --manifest "$manifest" --run "$estimated/images" --out "$estimated/scores" --batch 8
run "$method_e/analyze_e.py" --scores "$estimated/scores" --out "$estimated/results.md"

if [[ $retrain ]]; then
  trained="$out/method-f-retrained"
  schedules="$trained/schedules.json"
  if [[ ! -s $schedules ]]; then
    echo "Training method (f) on FFHQ"
    for weight in 0.5 1 2; do
      run -m tgs.train_real --data "$TGS_TRAIN_DATA" --arcface "$TGS_ARCFACE" --eval-refs "$data/refs" \
        --updates 1000 --lambda-clip "$weight" --out "$trained/training/$weight"
    done
    run - "$schedules" "$trained"/training/{0.5,1,2}/learned.json <<'PY'
import json
from pathlib import Path
import sys

destination, *inputs = map(Path, sys.argv[1:])
schedules = [schedule for path in inputs for schedule in json.loads(path.read_text())]
temp = destination.with_suffix(".partial")
temp.write_text(json.dumps(schedules, indent=2) + "\n")
temp.replace(destination)
PY
  fi
fi

echo "Generating and scoring method (f)"
run -m tgs.run --manifest "$manifest" --method tgs --schedules "$schedules" --out "$trained/images"
run -m evaluation.score --manifest "$manifest" --run "$trained/images" --out "$trained/scores" --batch 8
for config in c-lcm-k4-cfg1-delay1 d-lcm-k4-cfg1.5-delay1; do
  cp "$baseline/scores/$config.jsonl" "$trained/scores/"
done
run -m experiments.ablation --scores "$trained/scores" --schedules "$schedules" --out "$trained/results"

printf 'Results\n'
printf '  %s\n' "$baseline/results/results.md" "$estimated/results.md" "$trained/results/ablation.md"
