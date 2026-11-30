# Evaluation, cost and latency analysis

**Joyce Huang · Token-Gain Scheduling · November 29, 2026**

We built the evaluation pipeline for the baseline sweep and measured compute cost. The cost results below are final. Identity and prompt-alignment scores require a GPU job on Engaging against Rohan's images. Analysis of those scores is automated and produces the quality tables, the H0 test and the figures.

## What we built

- **Scoring** (`evaluation/score.py`). The scorer follows FastComposer's released evaluator. Identity is FaceNet (VGGFace2) cosine similarity between the largest MTCNN-detected face and the reference face, clipped at zero. It is zero when no face is detected. Prompt alignment is raw cosine similarity between OpenAI CLIP ViT-L/14 embeddings of the image and the prompt without subject markers. For two-subject images, detected faces are greedily matched one-to-one to the references, as in upstream's `greedy_matching`, and the image scores its weaker subject. An image with fewer than two faces therefore scores zero.
- **Analysis** (`evaluation/analyze.py`). Produces per-configuration means with 95% case-bootstrap intervals and face-detection rates. It also computes paired differences on matched cases against original FastComposer and between guided and unguided LCM at equal steps and equal NFE, plus the H0 verdicts, efficiency tables and a quality-versus-NFE figure. The safety checker blacks out flagged images, so they would score as faceless. The primary analysis drops every case flagged in any configuration, keeping all configurations on identical cases. Unfiltered means are still reported.
- **MAC counting** (`evaluation/macs.py`) for every network the pipeline runs, including the unfused LCM-LoRA branches.
- **Stage profiler** (`evaluation/profile.py`). Splits batch-1 latency into encode, denoise, VAE decode and safety checking. It also times LCM with the adapter fused into the U-Net.
- Slurm entry points in `cluster/eval.sbatch`, evaluation models added to setup and prefetch, and unit tests for matching and statistics.

[Evaluation instructions](../README.md#evaluation) · [MAC counts](../evaluation/macs.json)

## Compute cost per image

MACs cover matrix multiplications, convolutions and attention. Normalization and elementwise operations are excluded. One SD 1.5 U-Net evaluation at 512 × 512 costs 401.6 GMACs. About 62 GMACs of this are attention-score products. Without them the count matches the 339 GMACs commonly reported. The unfused LCM-LoRA adds 67.3M parameters and 47.2 GMACs (+11.8%) to every LCM call.

| Component | GMACs | Runs per image |
|---|---:|---|
| U-Net | 401.6 | once per NFE |
| U-Net with unfused LCM-LoRA | 448.8 | once per NFE |
| VAE decoder | 1,257.3 | once |
| CLIP ViT-L/14 image encoder | 81.0 | once per reference |
| Safety checker | 81.0 | once |
| CLIP text encoder | 6.6 | once, twice with CFG |

| Configuration | NFE | U-Net GMACs | Total GMACs, single | U-Net share | MAC reduction | Matched speedup (Rohan) |
|---|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 40,967 | 42,400 | 96.6% | 1.00× | 1.00× |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 8,033 | 9,465 | 84.9% | 4.48× | 4.26× |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 12,049 | 13,482 | 89.4% | 3.14× | 3.06× |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 16,066 | 17,498 | 91.8% | 2.42× | 2.38× |
| `c-lcm-k4-cfg1-delay1` | 4 | 1,795 | 3,221 | 55.7% | 13.16× | 6.44× |
| `c-lcm-k6-cfg1-delay1` | 6 | 2,693 | 4,119 | 65.4% | 10.29× | 4.78× |
| `c-lcm-k8-cfg1-delay2` | 8 | 3,590 | 5,016 | 71.6% | 8.45× | 3.81× |
| `d-lcm-k4-cfg{1.5,2}-delay1` | 8 | 3,590 | 5,023 | 71.5% | 8.44× | 6.01× |
| `d-lcm-k6-cfg{1.5,2}-delay1` | 12 | 5,386 | 6,818 | 79.0% | 6.22× | 4.46× |
| `d-lcm-k8-cfg{1.5,2}-delay2` | 16 | 7,181 | 8,613 | 83.4% | 4.92× | 3.53× |

Two-subject images add one CLIP image encoding (81.0 GMACs). TGS adds no network evaluations, so a K-step TGS sampler costs the same as `c-lcm-kK`.

## Where the latency goes

We fitted Rohan's median latencies against the number of U-Net calls within each family. Each family is close to linear, with residuals below 1 ms.

| Family | Per U-Net call | Fixed per image |
|---|---:|---:|
| (b) CFG, batch 2, no adapter | 36.2 ms | 94.7 ms |
| (c) no CFG, batch 1, unfused LoRA | 52.0 ms | 93.0 ms |
| (d) CFG, batch 2, unfused LoRA | 56.4 ms | 97.2 ms |

The fitted (b) line also predicts the original configuration within 7 ms (1.941 s predicted, 1.948 s measured).

1. **The fixed cost dominates at few steps.** Encoding, VAE decoding and the safety checker cost about 95 ms and 1.43 TMACs per image regardless of sampler. At four steps this is 44% of MACs and 31% of latency. Cutting NFE from 102 to 4 therefore reduces total compute 13×, not 25×. A 4-step sampler cannot exceed about 20× speedup without a cheaper decoder.
2. **The unfused LCM-LoRA, not CFG, limits the LCM baselines.** Without the adapter, latency tracks MACs: DPM-Solver++ speedups are within 6% of its MAC reductions, at about 21 TMAC/s. The LCM configurations run at 10–16 TMAC/s. One unguided LCM call takes 52 ms, versus 36 ms for a guided call of the plain U-Net, which processes twice the batch. The adapter adds only 12% of MACs, so most of its cost is likely the overhead of executing the extra low-rank branches as separate small operations. The profiling job measures the fused adapter directly.
3. **At batch 1 on an A6000, CFG is almost free.** Guidance adds 4.4 ms to an LCM call because the second batch element uses otherwise idle GPU capacity. TGS's goal of matching (d) at half the NFE removes 36% of total MACs (5.02 to 3.22 TMACs at four steps), but would save only about 7% of batch-1 latency (0.323 s to 0.301 s). We recommend reporting that comparison in MACs and throughput, or in a compute-bound setting such as batched serving or on-device.
4. **The LCM-LoRA should be fused for every LCM and TGS latency measurement.** Fusing removes the 47 GMACs per call and the adapter overhead without changing outputs, beyond FP16 rounding. Comparing TGS against unfused baselines, or the reverse, would confound the comparison.

## Identity and prompt alignment

The scores are pending on Engaging and the analysis runs automatically. The local run of the full scoring pipeline used real reference faces and synthetic images with known answers. All configuration, H0 and efficiency tables generate from the score files without manual steps.

From the repository root on an Engaging login node, run the following. The first command creates the venv in your own scratch directory and caches the models (about 10 GB).

```bash
git pull
bash cluster/setup.sh
mkdir -p logs
ls /home/rohand29/orcd/scratch/fastcomposer-tgs/runs/105c55d990c88525a6dbded99fb84e8bfc2e1c0a/all | wc -l   # expect 13
sbatch --array=0-12 cluster/eval.sbatch score
sbatch --gres=gpu:<A6000 type>:1 cluster/eval.sbatch profile
```

When both jobs finish, run the analysis on the login node. It takes a few seconds on a CPU.

```bash
module load miniforge/25.11.0-0 && source cluster/env.sh
eval_dir=$TGS_WORK/eval/105c55d990c88525a6dbded99fb84e8bfc2e1c0a
python -m evaluation.analyze --scores $eval_dir/scores \
    --profile $(ls $eval_dir/profile/stages-*.jsonl | tail -1) --out reports/eval
```

This writes `reports/eval/results.md`, `quality_vs_nfe.png` and CSV tables. If the `ls` check returns a permission error, Rohan needs to copy the tree into the team's shared directory, then set `TGS_RUN` and `TGS_DATA` before `sbatch`.

## Protocol notes

- Upstream's evaluator ran without the safety checker. Our sweep kept it, which blacked out 83 images. Including them would distort both metrics. They score zero identity, and in our local check a black image scored *higher* CLIP similarity to an unrelated prompt than a real face did (0.163 versus 0.126). Excluding cases flagged in any configuration keeps comparisons paired. The number of excluded cases appears in the results.
- Upstream compares every generated image with a single reference photo per subject. Our references are the same images Rohan used for conditioning, so identity measures likeness to the conditioning photo, as in upstream.
- Upstream's pair matching assumes exactly two detected faces. We extend it to any face count, with missing faces scoring zero. The face-detection rate is reported separately so that failures to draw two people remain distinguishable from weak likeness.
- Intervals resample cases. With 15 subjects, they describe this benchmark, not new identities. Bootstrapping over subjects would give wider intervals.
