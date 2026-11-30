# Source after loading the cluster's miniforge module.
TGS_WORK="${TGS_WORK:-$HOME/orcd/scratch/fastcomposer-tgs}"
export TGS_WORK HF_HOME="$TGS_WORK/hf" PIP_CACHE_DIR="$TGS_WORK/pip-cache" TORCH_HOME="$TGS_WORK/torch"
export HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false
source "$TGS_WORK/venv312/bin/activate"
