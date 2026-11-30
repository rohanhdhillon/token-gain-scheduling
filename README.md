# FastComposer baselines for Token-Gain Scheduling

Generate matched, personalized SD 1.5 images for the four baselines in the MIT TGS proposal. All methods use the published FastComposer U-Net, text encoder, CLIP vision encoder and post-fusion MLP. Only the LCM methods attach the pretrained SD 1.5 LCM-LoRA. The decoder is the original SD 1.5 VAE, as in the upstream inference script.

| Method | Scheduler | Requested steps in the sweep | External CFG |
|---|---|---|---|
| a | PNDM | 50 | 5 |
| b | DPM-Solver++ multistep, order 2 | 10, 15, 20 | 5 |
| c | LCM-LoRA | 4, 6, 8 | off (scale 1) |
| d | LCM-LoRA | 4, 6, 8 | 1.5 and 2 |

The original layout phase lasts 11 actual U-Net calls. Accelerated baselines use the closest integer to 11K/50, giving one text-only step at K=4 and two at K=8. Methods c and d use identical delay and noise at a given K. Override the delay with `--delay N`. PNDM's repeated bootstrap timestep counts towards actual calls. Each CFG iteration batches two branches into one invocation. The result records both counts.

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

Pass `on_step(i, t, x, embedding)` to capture a matched latent for affine or finite-difference probes. Supplying gains replaces the baseline's binary delay. The backbone stays frozen. Schedule training is a downstream extension.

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
