#!/usr/bin/env bash
# CSAIL vision-cluster twin of cluster/setup.sh. Run once from a login node.
# The site has no miniforge module, so this builds a conda prefix on the group
# scratch directory rather than a venv under $HOME/orcd/scratch.
set -eo pipefail
cd "$(dirname "$0")/.."
TGS_WORK="${TGS_WORK:-/data/vision/billf/scratch/joyce_h/fastcomposer-tgs}"
mkdir -p "$TGS_WORK"
source /data/vision/billf/scratch/joyce_h/miniforge3/etc/profile.d/conda.sh
# The base install is Python 3.13; the requirements are pinned against 3.12, as
# on Engaging.
test -x "$TGS_WORK/env312/bin/python" || conda create -y -p "$TGS_WORK/env312" python=3.12
source cluster/env.csail.sh
python -m pip install --upgrade pip
python -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
python -m pip check
# facenet-pytorch pins torch<2.3 although it runs on current releases, so it is
# installed without dependencies (it needs only torch, torchvision, numpy, Pillow, requests).
python -m pip install --no-deps facenet-pytorch==2.6.0
python -m benchmark.prepare --out "$TGS_WORK/data"
python -m unittest discover -s tests -v
# Cache the exact public artifacts needed by the offline GPU jobs.
python -m cluster.prefetch
python -m pip freeze > "$TGS_WORK/environment.txt"
