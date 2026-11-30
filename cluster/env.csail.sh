# Source on the CSAIL vision cluster. The Engaging script (cluster/env.sh) expects
# the site's miniforge module and a venv; CSAIL has neither, so this points at a
# conda prefix built by cluster/setup.csail.sh under the group scratch directory.
TGS_WORK="${TGS_WORK:-/data/vision/billf/scratch/joyce_h/fastcomposer-tgs}"
export TGS_WORK HF_HOME="$TGS_WORK/hf" PIP_CACHE_DIR="$TGS_WORK/pip-cache" TORCH_HOME="$TGS_WORK/torch"
export HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false
export MPLCONFIGDIR="$TGS_WORK/mpl"
mkdir -p "$MPLCONFIGDIR"
# Activate by prefix rather than name: the environment lives on scratch, not in
# the user's conda envs directory.
source /data/vision/billf/scratch/joyce_h/miniforge3/etc/profile.d/conda.sh
conda activate "$TGS_WORK/env312"
