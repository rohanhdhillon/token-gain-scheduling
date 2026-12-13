# Advanced usage and cluster workflows

For a one-command run on a GPU, see the [quickstart](../README.md#run-the-experiments).

The completed K = 4 learned-gain experiment, its data setup, and rerun instructions are in [Learning TGS gains](../tgs/TRAINING.md). Its schedules, scores, paired comparisons, and figure are in [the learned-gain report](../individual_reports/brian/learned_gains/README.md).

Generate matched, personalized SD 1.5 images for the four baselines in the MIT TGS proposal. All methods use the published FastComposer U-Net, text encoder, CLIP vision encoder and post-fusion MLP. Only the LCM methods attach the pretrained SD 1.5 LCM-LoRA. The decoder is the original SD 1.5 VAE, as in the upstream inference script.

| Method | Scheduler | Requested steps in the sweep | External CFG |
|---|---|---|---|
| a | PNDM | 50 | 5 |
| b | DPM-Solver++ multistep, order 2 | 10, 15, 20 | 5 |
| c | LCM-LoRA | 4, 6, 8 | off (scale 1) |
| d | LCM-LoRA | 4, 6, 8 | 1.5 and 2 |

The original layout phase lasts 11 actual U-Net calls. Accelerated baselines use the closest integer to 11K/50, giving one text-only step at K=4 and two at K=8. Methods c and d use identical delay and noise at a given K. Override the delay with `--delay N`. PNDM's repeated bootstrap timestep counts towards actual calls. Each CFG iteration batches two branches into one invocation. The result records both counts.

## Use a prepared Python environment

For a cluster with offline GPU nodes, run setup on a login node with internet access and a shared filesystem.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
python -m pip check
python -m pip install --no-deps facenet-pytorch==2.6.0
python -m cluster.prefetch
python -m benchmark.prepare --out runs/reproduction/full/data
```

Installing FaceNet with `--no-deps` preserves the CUDA PyTorch version. For a smoke run, prepare the benchmark in `runs/reproduction/smoke/data`. On the GPU node, activate the same environment, use the same cache paths, and run `HF_HUB_OFFLINE=1 ./reproduce.sh full`. If you set `TGS_OUT`, prepare the benchmark under that directory.

## Run on MIT Engaging

From the repository root on a login node, run the following. Setup uses the project's scratch directory for models and the Python environment. GPU jobs use the prefetched files offline.

```bash
bash cluster/setup.sh
mkdir -p logs
sbatch cluster/run.sbatch smoke
```

The smoke job generates a single-subject example and a two-subject example for each method. For the full sweep, submit a zero-based array. This example allows four simultaneous GPUs. Slices are disjoint and a rerun skips completed records with identical metadata.

```bash
sbatch --array=0-47%4 cluster/run.sbatch all
```

The default partition is `mit_normal_gpu`. Supply the site's exact partition and GPU resource with `sbatch --partition=... --gres=gpu:TYPE:1` for a hardware-specific timing run. The measured GPU model is saved per image. Use an A6000 allocation for the proposal's A6000 performance table.

## Run on the CSAIL vision cluster

The `*.csail.*` scripts are twins of the Engaging ones for the CSAIL vision
cluster, which has no miniforge module, no `$HOME/orcd/scratch` and no access to
Rohan's Engaging image tree. The sweep therefore has to be regenerated locally
before it can be scored. Setup builds a conda prefix under the group scratch
directory instead of a venv.

```bash
bash cluster/setup.csail.sh
mkdir -p logs
sbatch cluster/run.csail.sbatch smoke
sbatch --array=0-47%8 cluster/run.csail.sbatch all
```

The site's five A6000 nodes (`improbablex005-009`) are all down or draining, so
the proposal's A6000 table cannot be reproduced on the exact part. Generation is
pinned to Titan RTX, where GPUs were free, and the per-stage latency table comes
from the profile job on the closest available cards. Pin the GRES type on any
rerun: each record stores its GPU name and `tgs.run` refuses to overwrite a
record generated on different hardware, which is what makes a resubmission
resumable. `TGS_REVISION` is pinned in the scripts for the same reason.

```bash
sbatch --array=0-12 cluster/eval.csail.sbatch score
sbatch --partition=vision-shared-l40s --gres=gpu:l40s:1 --mem=24G \
    cluster/eval.csail.sbatch profile
sbatch --partition=vision-shared-titanrtx --gres=gpu:titan_rtx:1 \
    cluster/eval.csail.sbatch profile
```

Then analyze on a login node. `--profile` takes one stage file, so pass the run
whose hardware the table should describe.

```bash
source cluster/env.csail.sh
eval_dir=$TGS_WORK/eval/0e6688464c9a4991330bd31ab0c5628b45d5e661
python -m evaluation.analyze --scores $eval_dir/scores \
    --profile $(ls $eval_dir/profile/stages-*.jsonl | tail -1) --out reports/eval
```

## Generate one configuration

```bash
module load miniforge/25.11.0-0
source cluster/env.sh
python -m tgs.run --manifest "$TGS_WORK/data/smoke.jsonl" --method d \
    --steps 8 --cfg 2 --seed 42 --out "$TGS_WORK/example"
```

Manifests are JSON Lines. Use one marker immediately after the noun for each reference. Paths are relative to the manifest. For example, the two “man” occurrences below bind to different images in the supplied order.

```json
{"id":"duo","subjects":["alice","bob"],"prompt":"a man <|image|> and a man <|image|> reading a book","references":["refs/first.jpg","refs/second.jpg"]}
```

Each configuration/case/seed directory contains `image.png` and `result.json`. For paired analyses, join on the case ID and seed. Use `prompt_text` for CLIP scoring. Latency is warmed, synchronized batch-one wall time from encoding opened references through PIL conversion, including the safety checker. It excludes disk I/O, model loading and scheduler construction. Peak memory is total CUDA allocated bytes. Outputs flagged by the safety checker are explicitly marked. Quality scoring and MAC counts are covered under [Evaluation](#evaluation).

## Evaluation set

`python -m benchmark.prepare` fetches the 15 reference JPEGs at a pinned upstream commit and validates their Git blob hashes. The full manifest contains 450 single cases and 2,205 paired cases. For the requested 30 single prompts, the implementation uses upstream's accessory, style and action categories (10 each). Upstream code also offers 10 context prompts. The 21 pair templates follow Appendix C.2. The full 13-configuration matrix generates 34,515 images at one seed. Use `--manifest-only` to build manifests without fetching images.

## Evaluation

The `evaluation` package scores images, counts MACs, profiles latency by stage and writes the results page. It reads the benchmark tree read-only, so a teammate can score Rohan's sweep from their own account.

| Step | Where | Command |
|---|---|---|
| Identity and prompt scores, one task per configuration | GPU | `sbatch --array=0-12 cluster/eval.sbatch score` |
| Latency by stage, LCM-LoRA unfused and fused | A6000 GPU | `sbatch --gres=gpu:<A6000 type>:1 cluster/eval.sbatch profile` |
| MACs per image (already in `evaluation/macs.json`) | CPU | `python -m evaluation.macs` |
| Tables, paired tests, figures, `results.md` | CPU | `python -m evaluation.analyze --scores <eval>/scores --profile <eval>/profile/stages-<job>.jsonl --out reports/eval` |

Scoring follows upstream FastComposer's evaluator: MTCNN and FaceNet (VGGFace2) identity similarity, clipped at zero and zero without a face, and raw cosine similarity with OpenAI CLIP ViT-L/14 for prompt alignment. Two-subject images greedily match detected faces to references and keep the weaker subject. The analysis drops cases that the safety checker blacked out in any configuration and reports 95% case-bootstrap intervals and paired differences. The `score` job resumes when resubmitted. Set `TGS_RUN`, `TGS_DATA` or `TGS_EVAL` to change its inputs or output.

### Who is in the picture

The identity score keeps one number per image, so a missing person, a merged face, a duplicated subject and a weak likeness look alike. `python -m evaluation.faces` (GPU, same arguments as `evaluation.score`) records every detected face with its box, probability, visible area and FaceNet similarity to all 15 references; face 0 is the face `evaluation.score` uses. `python -m evaluation.failures --faces <eval>/faces` (CPU) then classifies each image: both present, merged, duplicated, one missing (the other unrecognizable or not drawn), neither, no face or safety-flagged, with a recognition threshold calibrated as the equal-error point on single-subject images, or fixed with `--tau` so separate runs classify alike. Flagged images stay a class unless `--drop-flagged` is given, because strong gains trigger the checker systematically. It also reports face area, the share of the image covered by the largest detected face (the two largest for two subjects), which shows when a schedule trades the scene for bigger faces.

## Gain schedules

`--method tgs --schedules FILE` runs named per-step gain schedules from a JSON list, with the same cases, seeds, records and resumption as the baselines. A schedule gives one shared gain per step (TGS-K) or a `[key, value]` pair per step (TGS-2K); it uses the LCM-LoRA, one pass per step and no CFG, and its output folder is `tgs-lcm-k<K>-<name>`.

```json
[{"name": "k1.5", "gains": [[0, 0], [1.5, 1], [1.5, 1], [1.5, 1]]},
 {"name": "g1.25", "gains": [0, 1.25, 1.25, 1.25]}]
```

The binary delay written as gains, `[0, 1, 1, 1]` at K = 4, reproduces baseline (c) bit for bit. `cluster/ablation.sbatch generate` runs the hand-set ablation in `experiments/schedules/handset.json` together with baselines (c) and (d) on the same GPU; `cluster/ablation.sbatch score` scores it (`all` does both in one job), and `python -m experiments.ablation --scores <eval>/scores --schedules <file>` writes tables, paired tests against (c) and (d), and the identity–alignment figure. The variables `STEPS`, `SCHEDULES`, `NAME`, `MANIFEST` and `BASELINES` select another K, schedule file, manifest or baseline set; `experiments/schedules/` also holds K = 4 variants of the first two steps (`k4_delay.json`, `k4_soft.json`), the swapped-order set (`swapped.json`) and K = 2 and K = 8 schedules (`k2.json`, `k8.json`). `cluster/kv_grid.sbatch` runs the real-model exactness checks, the key × value gain grid and the timing in about a minute.

`python -m experiments.swap` writes an order-swapped copy of the two-subject cases (same people, template and seed, the other person named first), and `python -m experiments.order` compares a run with its swapped twin: when a subject goes missing, does it follow its position in the prompt or its identity? `python -m experiments.gallery` draws a seeded random grid of cases across configurations. `python -m experiments.first_step` plots two-subject presence, prompt alignment and face area against the first step's identity gain, from the tables above. `python -m experiments.switch_time` plots who is in two-subject images against the timestep at which identity switches on, across step counts.

## Demo

`pip install -r demo/requirements.txt`, then `python -m demo.app` serves a Gradio page at http://127.0.0.1:7860. Upload one or two face photos and name each person with a word like *man* or *woman*, in photo order; the app inserts the markers, samples in K single-pass steps with adjustable key and value gains, and can run original FastComposer (102 U-Net evaluations) on the same seed for comparison. On Engaging, `sbatch cluster/demo.sbatch serve` runs it on a GPU node and prints the SSH tunnel command; `smoke` instead generates test images headlessly.

## Teammate integration

`FastComposer.encode(prompt, references, cfg=False)` returns the text-only and identity-conditioned tensors, plus the exact subject token positions. `FastComposer.configure(config)` selects the adapter and returns a fresh scheduler. For differentiable sampling, use the Python API outside inference mode.

```python
import torch
from tgs.config import preset
from tgs.model import FastComposer

model = FastComposer()
cfg = preset("c", steps=4)
sched = model.configure(cfg)
cond = model.encode(prompt, reference_images)
g = torch.tensor([0., 2., 1., 1.], device=model.device, requires_grad=True)
latents, trace = model.sample(cond, sched, cfg, seed=42, gains=g)
pixels = model.decode(latents)
```

Pass `on_step(i, t, x, embedding)` to capture a matched latent for affine or finite-difference probes. Supplying gains replaces the baseline's binary delay; gain 0 is the plain word and gain 1 is the fused token exactly. The backbone stays frozen. Schedule training is a downstream extension.

### Separate key and value gains (TGS-2K)

Gains of shape `(K, 2)` give the subject token a key gain and a value gain at each step. The key gain sets where the token attends and the value gain sets what it injects. Equal columns reproduce the shared `(K,)` gain exactly, and the split adds no U-Net evaluations or MACs.

```python
g2 = torch.tensor([[0., 0.], [1., 2.], [1., 1.], [1., 1.]], device=model.device, requires_grad=True)
latents, trace = model.sample(cond, sched, cfg, seed=42, gains=g2)
```

`FastComposer` wraps every attention processor on load (`tgs/attention.py`). Calls without separate gains run the original processors, so the baselines are unchanged. Under separate gains, `on_step` receives a `(keys, values)` pair of embeddings. To call the U-Net directly, pass the value embedding as `cross_attention_kwargs={"value_hidden_states": values}`. Within one cross-attention layer the output is exactly affine in the value gain, while the key gain acts through the softmax. `tests/test_key_value.py` checks this, along with exact reduction to the shared gain, column order, gradients, CFG and LoRA.

## Sources

FastComposer code, reference IDs and single-person prompts are adapted from MIT HAN Lab under the accompanying MIT license. [Upstream repository](https://github.com/mit-han-lab/fastcomposer/tree/b9304a2e7d09ffe4036ebd8ed5656bb08d6a8ca9)

The pair prompt patterns are adapted from Xiao et al., “FastComposer,” Appendix C.2. The code substitutes ordered subject slots for the paper's placeholders. [Paper](https://doi.org/10.1007/s11263-024-02227-z) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

[FastComposer checkpoint](https://huggingface.co/mit-han-lab/fastcomposer) · [LCM-LoRA for SD 1.5](https://huggingface.co/latent-consistency/lcm-lora-sdv1-5) · [MIT ORCD](https://orcd-docs.mit.edu/)
