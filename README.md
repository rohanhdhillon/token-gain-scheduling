# Token-Gain Scheduling for FastComposer

## Run the experiments

From the repository root on a GPU node, run this one command to set up the Python environment, run both experiments with fresh training, and generate the results.

```bash
./reproduce.sh full --setup --retrain
```

**Assumptions**

- You have a checkout on a Linux machine with Bash and Python 3.12 with `venv` support. Set `TGS_PYTHON` if the interpreter is installed under a different name or path.
- An NVIDIA GPU is visible in your current session, with a driver compatible with the CUDA 12.8 PyTorch build. Check GPU access with `nvidia-smi`. Start the command inside a GPU allocation on Slurm. [PyTorch wheel versions](https://pytorch.org/get-started/previous-versions/#v291)
- The node can reach PyPI, the PyTorch wheel index, GitHub, and Hugging Face for packages, reference images, and model weights. Allow about 100 GB of writable space across the environment, caches, and full benchmark outputs, plus space for the FFHQ training data. Set `TGS_OUT` to use a scratch filesystem for the environment and results.
- For fresh training, export `TGS_TRAIN_DATA` with the path to the extracted `ffhq_wild_files` directory and `TGS_ARCFACE` with the path to `w600k_r50.onnx`. [FFHQ and ArcFace setup](tgs/TRAINING.md#data-and-weights)

The script installs dependencies in an isolated environment under `runs/reproduction/` by default. It prepares the benchmark, downloads model weights as needed, runs the baselines and methods (e) and (f), and writes images, scores, tables, and plots.

## Step-by-step tutorial

Token-Gain Scheduling (TGS) controls how strongly each reference subject conditions each step of image generation. The benchmark compares theory-derived and hand-tuned schedules **(e)** and learned schedules **(f)** with original FastComposer and accelerated baselines. It measures identity preservation with FaceNet, prompt alignment with CLIP, and compute with U-Net evaluations and GPU timing.

### Clone the repository

Clone the [GitHub repository](https://github.com/rohanhdhillon/fastcomposer-baselines) and open a terminal in the checkout.

```bash
git clone https://github.com/rohanhdhillon/fastcomposer-baselines.git
cd fastcomposer-baselines
```

### Set up a GPU environment

On a machine that meets the quickstart assumptions, create and activate a virtual environment. The commands below install the same CUDA PyTorch and FaceNet versions as `--setup`.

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

Installing FaceNet with `--no-deps` preserves the CUDA PyTorch version because FaceNet's package metadata lists an older version. For offline GPU nodes, prepare the environment, references, and model cache from a login node with internet access. [Offline setup](docs/advanced.md#use-a-prepared-python-environment) · [MIT Engaging](docs/advanced.md#run-on-mit-engaging) · [CSAIL vision cluster](docs/advanced.md#run-on-the-csail-vision-cluster)

### Generate and score images

With the environment active, start with the smoke run.

```bash
./reproduce.sh
```

The smoke run uses one single-subject prompt and one two-subject prompt. On the first run it fetches the benchmark references and model weights, then runs both TGS methods and one configuration from each baseline family. Inspect the generated images and reports to check your setup before starting the full benchmark.

| Command | Work performed |
|---|---|
| `./reproduce.sh full` | All 2,655 cases at seed 42, 13 baseline configurations, method (e) and the H3 noise-reinjection ablation, and evaluation of the three released method (f) schedules. |
| `./reproduce.sh full --retrain` | The full benchmark with fresh training of all three method (f) schedules. [Training inputs](tgs/TRAINING.md#data-and-weights) |
| `./reproduce.sh tables` | CPU-only rebuild of the published method (f) tables and plot from the saved scores. Requires NumPy and Matplotlib. |

Add `--setup` to any command to let the script create and populate its own environment. For example, `./reproduce.sh tables --setup` prepares the CPU environment and rebuilds the tables without a GPU.

The full command generates about 77,000 images across the three workflows and profiles baseline latency. It runs sequentially on one GPU and can take many hours. If a GPU run stops, rerun the same command with the same output directory, GPU model, and software versions. Completed images and score records are reused. Use a new output directory when changing hardware, software, or training inputs.

The full method (e) run evaluates the released theory-derived and tuned schedules. Thinh’s report documents the original dev search and the separate H1/H2 probes. [Method (e) report](individual_reports/thinh/method_e/README.md)

### Read your results

Open these files under `runs/reproduction/smoke/` or `runs/reproduction/full/`.

| Output | Contents |
|---|---|
| `baselines/results/results.md` | Baseline quality, latency, memory, and the quality-versus-compute plot |
| `method-e/results.md` | Theory-derived and tuned schedules, paired comparisons, and noise reinjection |
| `method-f/results/ablation.md` | Learned schedules versus matched four-step baselines, with paired tables and an identity-versus-alignment plot |

Each workflow saves PNGs and metadata under `images/` and FaceNet and CLIP score records under `scores/`. A retrained method (f) run writes to `method-f-retrained/`. The smoke sample is intended for a setup check and is too small to estimate benchmark performance.

The CPU-only report and plot appear under `runs/reproduction/tables/method-f/`.

### Run generation, scoring, and analysis separately

Run the underlying tools individually to try a different sampler, step count, or guidance scale. This example generates and scores the four baseline presets on the two smoke cases.

```bash
work=runs/tutorial
python -m benchmark.prepare --out "$work/data"
python -m tgs.run --manifest "$work/data/smoke.jsonl" --method smoke \
  --seed 42 --out "$work/images"
python -m evaluation.score --manifest "$work/data/smoke.jsonl" \
  --run "$work/images" --out "$work/scores"
python -m evaluation.analyze --scores "$work/scores" --out "$work/results"
```

Each image has a `result.json` record alongside it. The scorer reads those records and the manifest to match generated faces to their references and compare images with their prompts. Open `runs/tutorial/results/results.md` for the summary.

To generate just baseline (d) with eight steps and classifier-free guidance at scale 2, use `--method d --steps 8 --cfg 2` in the generation command and set `work` to a fresh directory. Paired comparisons use the same manifest and seed across configurations. [Custom manifests](docs/advanced.md#generate-one-configuration) · [Gain schedules](docs/advanced.md#gain-schedules)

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

The benchmark downloads 15 reference images from a pinned FastComposer revision and verifies their Git blob hashes. The first model run also fetches SD 1.5, FastComposer, LCM-LoRA, CLIP and FaceNet weights from their original hosts. FastComposer code, reference IDs and single-person prompts are adapted from MIT HAN Lab. Pair prompt patterns are adapted from Xiao et al., Appendix C.2. [FastComposer repository](https://github.com/mit-han-lab/fastcomposer/tree/b9304a2e7d09ffe4036ebd8ed5656bb08d6a8ca9) · [Upstream MIT license](LICENSE.fastcomposer) · [FastComposer Paper](https://doi.org/10.1007/s11263-024-02227-z)
