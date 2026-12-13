# Learn one gain per denoising step

This is method (f) in the TinyML proposal: train the K = 4 token-gain schedule while keeping FastComposer, its SD 1.5 U-Net and VAE, text and reference encoders, fusion MLP, and LCM-LoRA frozen. `tgs.train_real` is the completed ArcFace + CLIP experiment; `tgs.train` implements the four-scalar optimizer. The exported schedule is used by the existing `tgs.run --method tgs` sampler. The experiment results and exact gains are in [the report](../individual_reports/brian/learned_gains/README.md).

## Objective

For a prompt, one FFHQ reference image, and sampled noise, generate a 512 × 512 image in four LCM steps. Optimize only the four scalar gains:

`L = 1 - cosine(ArcFace(generated face), ArcFace(reference face)) + λ × (1 - cosine(CLIP image(generated), CLIP text(prompt)))`

ArcFace, CLIP, and FastComposer weights are frozen; gradients pass through their forward computations to the gain vector. The ArcFace face crop uses fixed detected landmarks and differentiable `grid_sample` pixels. A missing generated face falls back to a differentiable center crop. The image is decoded by the original VAE. No proxy loss is used in the reported run.

## Data and weights

- Training images and captions: [MIT HAN Lab FFHQ FastComposer archive](https://huggingface.co/datasets/mit-han-lab/ffhq-fastcomposer/tree/main), `ffhq_fastcomposer.tgz` (3.82 GB). Extract so image and JSON caption pairs appear under `$TGS_WORK/training-data/ffhq_wild_files/00000/`, etc. Only records with exactly one annotated person are used. The trainer walks eligible files in sorted order and consumes 1,000 accepted examples per λ run.
- Evaluation cases and 15 reference photos: `python -m benchmark.prepare --out "$TGS_WORK/data"`, also run by `cluster/setup.sh`. The full manifest contains 450 single-person and 2,205 two-person cases. Training faces with ArcFace similarity of 0.35 or more to any evaluation reference are excluded. FFHQ has no identity labels, so this screen does not prove identity-disjointness.
- Identity training network: `w600k_r50.onnx` from the official [InsightFace buffalo_l model pack](https://github.com/deepinsight/insightface/releases/tag/model-zoo). The pack SHA-256 used for this experiment was `80ffe37d8a5940d59a7384c201a2a38d4741f2f3c51eef46ebb28218a7b0ca2f`. Place the extracted ONNX file at `$TGS_WORK/arcface/model/w600k_r50.onnx`.
- CLIP model: `openai/clip-vit-large-patch14`, fetched by Hugging Face into `$HF_HOME` before running offline GPU jobs. FastComposer and LCM-LoRA checkpoint IDs are in `tgs/model.py`.

On a GPU node that meets the [quickstart assumptions](../README.md#run-the-experiments), run the following from the checkout to set up Python and train and evaluate all three gain schedules alongside the baselines and method (e).

```bash
export TGS_TRAIN_DATA=/path/to/ffhq_wild_files
export TGS_ARCFACE=/path/to/w600k_r50.onnx
./reproduce.sh full --setup --retrain
```

Large archives, pretrained weights, and generated images remain outside Git. The small per-image score files, training logs, run metadata, and trained gain checkpoints are committed under [`individual_reports/brian/learned_gains/raw`](../individual_reports/brian/learned_gains/raw). On Engaging, the completed run used `$HOME/orcd/scratch/fastcomposer-tgs` as `TGS_WORK`.

## Reproduce on Engaging

From the repository root, install dependencies, prefetch the Hugging Face models (including CLIP), and prepare evaluation references using `bash cluster/setup.sh`. Then fetch the FFHQ archive and place the ArcFace ONNX file at the paths above:

```bash
source cluster/env.sh
mkdir -p "$TGS_WORK/training-data" "$TGS_WORK/arcface/model"
hf download mit-han-lab/ffhq-fastcomposer ffhq_fastcomposer.tgz --repo-type dataset --local-dir "$TGS_WORK/training-data"
tar -xzf "$TGS_WORK/training-data/ffhq_fastcomposer.tgz" -C "$TGS_WORK/training-data"
curl -L -o "$TGS_WORK/arcface/buffalo_l.zip" https://github.com/deepinsight/insightface/releases/download/model-zoo/buffalo_l.zip
echo '80ffe37d8a5940d59a7384c201a2a38d4741f2f3c51eef46ebb28218a7b0ca2f  '"$TGS_WORK/arcface/buffalo_l.zip" | sha256sum -c -
unzip -j -q "$TGS_WORK/arcface/buffalo_l.zip" '*w600k_r50.onnx' -d "$TGS_WORK/arcface/model"
```

Then train the gain schedules:

```bash
mkdir -p logs
sbatch --export=ALL,UPDATES=1000,LAMBDA_CLIP=0.5 cluster/train_real.sbatch
sbatch --export=ALL,UPDATES=1000,LAMBDA_CLIP=1 cluster/train_real.sbatch
sbatch --export=ALL,UPDATES=1000,LAMBDA_CLIP=2 cluster/train_real.sbatch
```

Each job writes `train.jsonl`, `run.json`, `checkpoint.pt`, and `learned.json` under `$TGS_WORK/real-training/<Slurm job ID>/`. Initialization is `[0, 1.21, 1, 1]` from the R2 estimate, but **all four values are trainable** (`fixed_prefix=0`, `backprop_steps=4`). Seeds are `42 + accepted_update_index`. The optimizer is Adam with learning rate 0.01. The run reports the GPU name, accepted/rejected counts, loss, gain gradients, and final gains.

The exact final schedules are committed as `individual_reports/brian/learned_gains/schedules.json`. To regenerate the evaluation images and their scores with those schedules:

```bash
sbatch --export=ALL,SCHEDULES=individual_reports/brian/learned_gains/schedules.json,SHARDS=4 --array=0-3%4 cluster/learned_eval.sbatch generate
sbatch --array=0-2%3 cluster/learned_eval.sbatch score
```

Wait for all generation jobs to finish before scoring. These jobs use `$TGS_WORK/data/full.jsonl` and write images to `$TGS_WORK/real-training/eval-images` and score JSONL to `$TGS_WORK/real-training/eval-scores`. Baseline (c), the unguided 4-NFE LCM sampler, and baseline (d), CFG 1.5 at 8 NFE, can be generated and scored with the existing baseline jobs. The committed raw score files can reproduce the tables and plot without Engaging access:

```bash
python -m experiments.ablation \
  --scores individual_reports/brian/learned_gains/raw/eval-scores \
  --schedules individual_reports/brian/learned_gains/schedules.json \
  --out /tmp/learned-gain-analysis
```

Use identical case IDs and seeds for paired comparisons.

The final evaluation metric differs from the training identity loss: `evaluation.score` uses FaceNet, assigning two-person identity the lower of the two matched faces (and zero if a person is missing); prompt alignment is CLIP image–text cosine similarity. Quality means exclude images flagged by any compared method. See [the report](../individual_reports/brian/learned_gains/README.md) for counts and limitations.
