# Token-Gain Scheduling for FastComposer

Token-Gain Scheduling (TGS) controls how strongly each reference subject conditions each step of image generation. This project compares theory-derived and hand-tuned schedules **(e)** and learned schedules **(f)** against original FastComposer and accelerated baselines. We measure identity preservation with FaceNet, prompt alignment with CLIP, and compute with U-Net evaluations and GPU timing.

## Run the experiments

Clone the [GitHub repository](https://github.com/rohanhdhillon/fastcomposer-baselines) and open a terminal in the checkout.

```bash
git clone https://github.com/rohanhdhillon/fastcomposer-baselines.git
cd fastcomposer-baselines
```

### Set up a GPU environment

Use a Linux machine or a cloud or university GPU node with Python 3.12, a CUDA-capable NVIDIA GPU, and internet access for the first run. The commands below use the CUDA 12.8 build of PyTorch. Check that `nvidia-smi` works and that the installed NVIDIA driver supports that build. An RTX A6000, L40S, or H100 is a good starting point. Reserve around 30 GB of disk space for the environment and model cache, and 100 GB total for the full run. These are planning estimates. [PyTorch installation guide](https://pytorch.org/get-started/locally/)

```bash
nvidia-smi
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
python -m pip check
python -m pip install --no-deps facenet-pytorch==2.6.0
```

The last command keeps the FaceNet scoring package from replacing the PyTorch version above with the older version listed in its package metadata. On Slurm, run the experiment script from a GPU allocation. For offline GPU nodes, prefetch the weights on a login node with `python -m cluster.prefetch` and run `python -m benchmark.prepare --out runs/reproduction/smoke/data` (use `runs/reproduction/full/data` for the full run). Use the same checkout and cache paths on both nodes and set `HF_HUB_OFFLINE=1` on the GPU node. [MIT cluster instructions](docs/advanced.md)

### Generate and score images

```bash
./reproduce.sh
```

The default smoke run uses one single-subject prompt and one two-subject prompt. It downloads the benchmark references and model weights on first use, runs representative configurations from the four baseline families and both TGS methods, and writes images, per-image scores, and reports. Use the smoke run to check your setup before starting the full benchmark.

| Command | Work performed |
|---|---|
| `./reproduce.sh` | Two-case smoke run, with both TGS methods and four baseline configurations |
| `./reproduce.sh full` | All 2,655 cases at seed 42, 13 baseline configurations, method (e) and the H3 noise-reinjection ablation, and evaluation of the three released method (f) schedules |
| `./reproduce.sh full --retrain` | Full benchmark plus fresh training of all three method (f) schedules before scoring. [FFHQ and ArcFace setup](tgs/TRAINING.md#data-and-weights) |
| `./reproduce.sh tables` | CPU-only rebuild of the published method (f) tables and plot from the committed per-image scores |

The full command generates about 77,000 images across the three workflows and profiles baseline latency. It runs sequentially on one GPU and can take many hours. Set `TGS_OUT=/path/to/scratch` to put generated files on a larger filesystem. If a GPU run stops, rerun the same command with the same output directory, GPU model, and software versions. Completed images and score records are reused. Use a new output directory when changing hardware, software, or training inputs.

For fresh training, set `TGS_TRAIN_DATA` to the extracted FFHQ directory and `TGS_ARCFACE` to the `w600k_r50.onnx` file before adding `--retrain`. The full method (e) run evaluates the released theory-derived and tuned schedules. Thinh’s report documents the original dev search and the separate H1/H2 probes. The smoke and full timings reflect the GPU you use. [Method (e) report](individual_reports/thinh/method_e/README.md)

### Read your results

Open these files under `runs/reproduction/smoke/` or `runs/reproduction/full/`.

| Output | Contents |
|---|---|
| `baselines/results/results.md` | Baseline quality, latency, memory, and the quality-versus-compute plot |
| `method-e/results.md` | Theory-derived and tuned schedules, paired comparisons, and noise reinjection |
| `method-f/results/ablation.md` | Learned schedules versus matched four-step baselines, with paired tables and an identity-versus-alignment plot |

Each workflow saves PNGs and metadata under `images/` and FaceNet and CLIP score records under `scores/`. A retrained method (f) run writes to `method-f-retrained/`. The smoke sample is intended for a setup check and is too small to estimate benchmark performance.

For the CPU-only route, install NumPy and Matplotlib in a Python environment and run the same script in `tables` mode.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy matplotlib
./reproduce.sh tables
```

The report and plot appear under `runs/reproduction/tables/method-f/`.

## Find the code and reports

| Directory | Contents |
|---|---|
| [individual_reports/](individual_reports/README.md) | Rohan, Joyce, Thinh, Ray, and Brian’s contributions |
| [reports/](reports/README.md) | Archived team benchmark results, plots, and schedule ablations |
| [tgs/](tgs/) | FastComposer model loading, samplers, token gains, and training |
| [benchmark/](benchmark/) and [evaluation/](evaluation/) | Benchmark preparation, quality scoring, compute counts, and profiling |
| [experiments/](experiments/) | Gain schedules, analysis, and follow-up experiments |
| [cluster/](cluster/) | Slurm job scripts for MIT Engaging and the CSAIL vision cluster |
| [demo/](demo/) and [poster/](poster/) | Interactive demo and poster figures |
| [tests/](tests/) | CPU unit tests, runnable with `python -m unittest discover -s tests` |

[Advanced usage and cluster workflows](docs/advanced.md) · [Project proposal](tinymlproposal.pdf) · [GitHub release instructions for maintainers](docs/release.md)

## Sources

The benchmark downloads 15 reference images from a pinned FastComposer revision and verifies their Git blob hashes. The first model run also fetches SD 1.5, FastComposer, LCM-LoRA, CLIP and FaceNet weights from their original hosts. FastComposer code, reference IDs and single-person prompts are adapted from MIT HAN Lab. Pair prompt patterns are adapted from Xiao et al., Appendix C.2. [FastComposer repository](https://github.com/mit-han-lab/fastcomposer/tree/b9304a2e7d09ffe4036ebd8ed5656bb08d6a8ca9) · [Upstream MIT license](LICENSE.fastcomposer) · [Paper](https://doi.org/10.1007/s11263-024-02227-z)
