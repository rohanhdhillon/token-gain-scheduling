#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
module load miniforge/25.11.0-0
TGS_WORK="${TGS_WORK:-$HOME/orcd/scratch/fastcomposer-tgs}"
mkdir -p "$TGS_WORK"
test -x "$TGS_WORK/venv312/bin/python" || python -m venv "$TGS_WORK/venv312"
source cluster/env.sh
python -m pip install --upgrade pip
python -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
python -m pip check
python -m benchmark.prepare --out "$TGS_WORK/data"
python -m unittest discover -s tests -v
# Cache the exact public artifacts needed by the offline GPU jobs.
python -m cluster.prefetch
python -m pip freeze > "$TGS_WORK/environment.txt"
