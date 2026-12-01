#!/usr/bin/env bash
# H1 on a CUDA machine (A6000 or similar). Run from the project root:  bash thinh/h1/setup_and_run.sh [smoke|full|lcm]
# Pins match the ORIGINAL FastComposer repo (diffusers 0.16.1 / transformers 4.25.1).
set -euo pipefail
MODE=${1:-smoke}
ROOT=$(pwd)
FC=external/fastcomposer

# ---- 1. environment (once) -----------------------------------------------------------
if ! python -c "import diffusers, transformers; assert diffusers.__version__=='0.16.1'" 2>/dev/null; then
  echo "Create the env first, e.g.:"
  cat <<'EOF'
  conda create -y -n fastcomposer python=3.10 && conda activate fastcomposer
  pip install torch==2.1.2 torchvision==0.16.2 --index-url https://download.pytorch.org/whl/cu118
  pip install "numpy<2" transformers==4.25.1 diffusers==0.16.1 accelerate==0.20.3 \
              "huggingface_hub<0.26" safetensors matplotlib "setuptools<70"
  # huggingface_hub<0.26 is required: diffusers 0.16 imports `cached_download`, removed in 0.26.
EOF
  exit 1
fi

# ---- 2. code + weights (once) --------------------------------------------------------
[ -d "$FC" ] || git clone --depth 1 https://github.com/mit-han-lab/fastcomposer "$FC"
mkdir -p "$FC/model/fastcomposer"
[ -f "$FC/model/fastcomposer/pytorch_model.bin" ] || \
  wget -O "$FC/model/fastcomposer/pytorch_model.bin" \
    https://huggingface.co/mit-han-lab/fastcomposer/resolve/main/pytorch_model.bin
# SD1.5 + CLIP ViT-L/14 download automatically from the HF hub on first use.

# ---- 3. run --------------------------------------------------------------------------
COMMON=(--fc_repo "$FC" --finetuned_model_path "$FC/model/fastcomposer")
case "$MODE" in
  smoke) python thinh/h1/h1_affinity.py "${COMMON[@]}" --smoke --save_images --out_dir runs/h1_smoke
         python thinh/h1/analyze_h1.py runs/h1_smoke ;;
  full)  python thinh/h1/h1_affinity.py "${COMMON[@]}" --save_images --out_dir runs/h1_full
         python thinh/h1/analyze_h1.py runs/h1_full ;;
  lcm)   python thinh/h1/h1_affinity.py "${COMMON[@]}" --lcm_lora hub --save_images --out_dir runs/h1_lcm
         python thinh/h1/analyze_h1.py runs/h1_lcm ;;
  *) echo "mode must be smoke|full|lcm"; exit 1 ;;
esac
