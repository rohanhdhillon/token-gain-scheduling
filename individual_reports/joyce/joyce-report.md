# Evaluation, cost and latency analysis

**Joyce Huang · Token-Gain Scheduling · November 30, 2026**

The evaluation is complete. All 13 baseline configurations are scored on the
full benchmark, and the quality, cost and latency results below are final. **H0
holds**: naive few-step generation (c) is worse than original FastComposer on
both identity and prompt alignment, at every step count and on both splits.

The images had to be regenerated for this run. The sweep described in the
previous draft lives on MIT Engaging and is not reachable from the CSAIL vision
cluster, so the whole of baselines (a)–(d) was rebuilt locally from the same
code and the same pinned references: 13 configurations × 2,655 cases = **34,515
images**, with zero missing records and every image produced on one GPU model.

[Results page](../../reports/eval/results.md) · [Figure](../../reports/eval/quality_vs_nfe.png) ·
[Evaluation instructions](../../docs/advanced.md#run-on-the-csail-vision-cluster) ·
[MAC counts](../../evaluation/macs.json)

## Identity and prompt alignment

Scoring follows upstream FastComposer's evaluator: MTCNN plus FaceNet
(VGGFace2) cosine identity, clipped at zero and zero without a face, and raw
CLIP ViT-L/14 cosine for prompt alignment. Two-subject images greedily match
detected faces to references and keep the weaker subject. 60 of the 2,655 cases
were safety-flagged in at least one configuration and are excluded, leaving 417
single-subject and 2,178 two-subject cases scored identically in all 13
configurations. Intervals are 95% case bootstraps.

| Configuration | NFE | Identity, single | Prompt, single | Identity, pair | Prompt, pair | Two faces found |
|---|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 0.594 | 0.194 | 0.469 | 0.222 | 96.3% |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 0.582 | 0.189 | 0.475 | 0.217 | 97.7% |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 0.591 | 0.191 | 0.480 | 0.219 | 97.6% |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 0.595 | 0.191 | 0.480 | 0.219 | 97.4% |
| `c-lcm-k4-cfg1-delay1` | 4 | 0.552 | 0.181 | 0.389 | 0.210 | 89.4% |
| `c-lcm-k6-cfg1-delay1` | 6 | 0.562 | 0.170 | 0.354 | 0.201 | 82.1% |
| `c-lcm-k8-cfg1-delay2` | 8 | 0.532 | 0.187 | 0.384 | 0.211 | 90.5% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.576 | 0.189 | 0.407 | 0.213 | 88.2% |
| `d-lcm-k4-cfg2-delay1` | 8 | 0.560 | 0.193 | 0.366 | 0.211 | 83.8% |
| `d-lcm-k6-cfg1.5-delay1` | 12 | 0.583 | 0.177 | 0.376 | 0.206 | 79.7% |
| `d-lcm-k6-cfg2-delay1` | 12 | 0.574 | 0.182 | 0.365 | 0.210 | 77.7% |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.562 | 0.198 | 0.411 | 0.216 | 89.0% |
| `d-lcm-k8-cfg2-delay2` | 16 | 0.558 | 0.203 | 0.396 | 0.220 | 85.2% |

**H0 is confirmed, and it is not marginal.** Every one of the six (c)
configuration × split combinations is significantly below original FastComposer
on *both* metrics; all twelve paired 95% intervals exclude zero. The identity
deficit is −0.032 to −0.062 on single subjects and −0.080 to −0.115 on pairs.
This is the gap TGS has to close, and it is mostly a two-subject problem.

Four results that bear on the TGS design.

1. **Most of the pair deficit is failing to draw two people, not weak
   likeness.** The two-face detection rate falls from 96.3% for (a) to
   77.7–90.5% across the LCM baselines, while identity *conditional on finding
   both faces* only falls from 0.487 to 0.42–0.47. A four-step sampler loses the
   layout, and the identity metric then scores the missing subject zero. The
   delay is the suspect: at K=4 the one text-only step is 25% of the schedule,
   against 22% for the original, but it is a single coarse jump rather than
   eleven steps of layout formation. Per-step gains address exactly this.
2. **Guidance buys more than steps do.** At equal NFE, `d-lcm-k4-cfg1.5`
   beats `c-lcm-k8` by +0.045 identity on singles and +0.023 on pairs, and is
   never worse on prompt alignment. Spending a fixed budget on a guided 4-step
   sampler dominates an unguided 8-step one. TGS inherits this: it is trying to
   buy the same amplification for one pass instead of two.
3. **Guidance scale 2 is already too strong for pairs.** At equal steps,
   scale 1.5 raises pair identity over no guidance in every case (+0.018 to
   +0.028), but scale 2 at K=4 *lowers* it (−0.022, interval excluding zero)
   while still helping singles. This is identity blending between the two
   subjects, and it is direct evidence for the proposal's ablation on gains
   above 1 in subject pairs: the useful gain is subject-count dependent, so a
   single scalar schedule shared by both slots will be a compromise.
4. **DPM-Solver++ is nearly free and should be the honest reference.** At 15
   to 20 steps, (b) matches (a) on single-subject identity (no significant
   difference), is slightly *better* on pairs (+0.011), and costs 0.002–0.003
   CLIP. It gives 2.3–3.0× for essentially nothing. Reporting TGS only against
   the 102-NFE original would overstate what the conditioning schedule
   contributes; (b) at matched quality is the baseline to beat.

## Compute cost per image

MACs cover matrix multiplications, convolutions and attention. Normalization
and elementwise operations are excluded. One SD 1.5 U-Net evaluation at
512 × 512 costs 401.6 GMACs. About 62 GMACs of this are attention-score
products. Without them the count matches the 339 GMACs commonly reported. The
unfused LCM-LoRA adds 67.3M parameters and 47.2 GMACs (+11.8%) to every LCM
call. These counts are static and were recomputed for this run; they reproduce
`evaluation/macs.json` byte for byte.

| Component | GMACs | Runs per image |
|---|---:|---|
| U-Net | 401.6 | once per NFE |
| U-Net with unfused LCM-LoRA | 448.8 | once per NFE |
| VAE decoder | 1,257.3 | once |
| CLIP ViT-L/14 image encoder | 81.0 | once per reference |
| Safety checker | 81.0 | once |
| CLIP text encoder | 6.6 | once, twice with CFG |

The final column is the one that matters for interpreting the speedups. It is
the measured batch-1 speedup divided by the MAC reduction: how much of the
arithmetic saving the hardware actually returns.

| Configuration | NFE | Total GMACs, single | MAC reduction | Measured speedup | Realized |
|---|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 42,400 | 1.00× | 1.00× | — |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 9,465 | 4.48× | 4.25× | 95% |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 13,482 | 3.14× | 3.01× | 96% |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 17,498 | 2.42× | 2.32× | 96% |
| `c-lcm-k4-cfg1-delay1` | 4 | 3,221 | 13.16× | 8.01× | 61% |
| `c-lcm-k6-cfg1-delay1` | 6 | 4,119 | 10.29× | 6.05× | 59% |
| `c-lcm-k8-cfg1-delay2` | 8 | 5,016 | 8.45× | 4.87× | 58% |
| `d-lcm-k4-cfg{1.5,2}-delay1` | 8 | 5,023 | 8.44× | 6.76× | 80% |
| `d-lcm-k6-cfg{1.5,2}-delay1` | 12 | 6,818 | 6.22× | 5.01× | 80% |
| `d-lcm-k8-cfg{1.5,2}-delay2` | 16 | 8,613 | 4.92× | 3.96× | 80% |

Two-subject images add one CLIP image encoding (81.0 GMACs). TGS adds no
network evaluations, so a K-step TGS sampler costs the same as `c-lcm-kK`.

## Where the latency goes

The previous draft inferred the per-call cost by fitting end-to-end latencies.
The stage profiler now measures it directly, and the split is unambiguous.
Figures below are medians on the L40S; the cross-hardware table further down
shows the same conclusions on the A6000-class RTX 6000 Ada.

| U-Net call | Batch | Adapter | Per call, L40S |
|---|---:|---|---:|
| Plain, families (a) and (b) | 2 | none | 20.2 ms |
| LCM, family (c) | 1 | unfused | 34.8 ms |
| LCM, family (d) | 2 | unfused | 36.4 ms |
| LCM, family (c) | 1 | **fused** | 18.5 ms |
| LCM, family (d) | 2 | **fused** | 21.1 ms |

1. **The unfused LCM-LoRA, not CFG, is what limits the LCM baselines.**
   The realized-speedup column above says it plainly: the adapter-free
   DPM-Solver++ family converts 95–96% of its MAC reduction into wall time,
   while unguided LCM converts 58–61%. The adapter adds 11.8% of the MACs and
   88% of the time: one unguided LCM call takes 34.8 ms against 20.2 ms for a
   plain call that processes twice the batch. Almost all of that is the
   overhead of executing the low-rank branches as separate small operations.
2. **Fusing removes it, and costs nothing.** Fusing the adapter into the U-Net
   weights cuts the per-call time 47% for (c) and 42% for (d), to 18.5 and
   21.1 ms, without changing outputs beyond FP16 rounding. A fused 4-step
   unguided call is then *faster* than a plain guided call. **Every LCM and TGS
   latency number should be measured fused.** Comparing a fused TGS sampler
   against these unfused baselines, or the reverse, would confound the
   comparison with an implementation detail — and the confound is 1.9×, far
   larger than any quality difference in this report.
3. **Whether CFG is free depends on the GPU, and this decides how TGS should
   be benchmarked.** Fused, guidance costs 2.6 ms per call on the L40S and
   0.3 ms on the RTX 6000 Ada (18.5 → 21.1 and 27.1 → 27.3 ms) for twice the
   batch: at batch 1 these cards are far from saturated, so the second branch
   rides along on idle capacity. On the Titan RTX the same step costs 19.4 ms,
   **+53%**, because a 24 GB Turing card is already busy with one branch.

   So the previous draft's conclusion — that TGS matching (d) at half the NFE
   would save little wall time — is true only on a large, underutilized GPU.
   On the L40S it would save about 11% of fused batch-1 latency; on the Titan
   RTX, where a fused unguided call is 36.5 ms against 55.9 ms guided, the same
   change cuts denoising by 35%. **The proposal's on-device motivation is
   therefore the setting where guidance-free single-pass conditioning pays
   most, and the one where a batch-1 latency table is most favourable to TGS.**
   Benchmarking TGS only on a large GPU would understate it. Report MACs and
   throughput alongside wall time, and state the card.
4. **The fixed cost is small, and it is CPU work.** Encoding, VAE decoding and
   the safety checker together cost about 60 ms per image and 1.43 TMACs,
   regardless of sampler. The VAE decoder (30 ms) and safety checker (16 ms)
   are stable GPU work. Encoding is 12–15 ms when the host has CPU to spare but
   inflates to 76 ms for one reference and 136 ms for two when it does not: the
   reference preprocessing in `FastComposer.encode` is CPU-bound and uncached.
   Since each subject is reused across 30 prompts in this benchmark, caching
   reference embeddings would remove that cost entirely from a serving setting.
   It also means any batch-1 latency measured on a busy host is overstated, and
   the earlier 95 ms fixed-cost estimate was contaminated this way.

## What we built

- **Scoring** (`evaluation/score.py`). Follows FastComposer's released
  evaluator. Identity is FaceNet (VGGFace2) cosine similarity between the
  largest MTCNN-detected face and the reference face, clipped at zero and zero
  when no face is detected. Prompt alignment is raw cosine similarity between
  OpenAI CLIP ViT-L/14 embeddings of the image and the prompt without subject
  markers. Two-subject images greedily match detected faces one-to-one to the
  references, as in upstream's `greedy_matching`, and score the weaker subject.
  The job resumes when resubmitted.
- **Analysis** (`evaluation/analyze.py`). Per-configuration means with 95%
  case-bootstrap intervals and face-detection rates, paired differences on
  matched cases, the H0 verdicts, the efficiency table and the
  quality-versus-NFE figure. Everything regenerates from the score files with
  no manual steps.
- **MAC counting** (`evaluation/macs.py`) for every network the pipeline runs,
  including the unfused LCM-LoRA branches.
- **Stage profiler** (`evaluation/profile.py`). Splits batch-1 latency into
  encode, denoise, VAE decode and safety checking, and times LCM with the
  adapter fused into the U-Net.
- Slurm entry points, evaluation models in setup and prefetch, and unit tests
  for matching and statistics.

Three fixes were made while running the sweep, each with its own commit.

- The stage table pooled its medians over a mixture of single- and two-subject
  cases. Encoding runs once per reference, so that mixture is bimodal whenever
  the host is short of CPU, and the pooled median landed in whichever cluster
  held the middle element. The published table was non-monotonic in K as a
  result — k8 could read faster than k6. Stage rows are now grouped by subject
  count.
- The efficiency and stage captions described data they no longer matched. They
  now name the GPUs found in the records themselves.
- Two Slurm foot-guns cost nine of the sweep's 48 shards: `nvidia-smi` aborting
  the job under `set -e` when the device was not yet visible at process start,
  and `--export=ALL,VAR=...`, which this site kills one second in. Both are
  fixed in the CSAIL scripts. A partial resubmission also has to be told the
  original shard count, or the manifest is resliced and the wrong cases are
  written under the original directory names.

## How this run was done

The proposal asks for batch-1 FP16 latency on an A6000. **The CSAIL vision
cluster has five A6000 nodes and all five were down or draining for the
duration of this run**, so that exact part could not be used. The substitutions
are recorded in every output record:

- **Generation**: Titan RTX, pinned, all 34,515 images on one GPU model so the
  latency column is interpretable. 48 shards, about 80 minutes of wall time.
- **Scoring**: RTX 2080 Ti, 13 tasks in parallel, about three minutes per
  configuration. The scores are hardware-independent.
- **Stage profiling**: L40S and RTX 6000 Ada, both Ada-generation 48 GB cards
  and the closest available analogues to an A6000, plus the Titan RTX that
  generated the sweep. 880 timed generations each.

The fusing result is the one latency conclusion that must survive the
substitution, and it does on all three cards:

| Hardware | Plain call, batch 2 | LCM unfused, batch 1 | LCM fused, batch 1 | Fusing saves | CFG costs |
|---|---:|---:|---:|---:|---:|
| L40S | 20.2 ms | 34.8 ms | 18.5 ms | 47% | +2.6 ms |
| RTX 6000 Ada | 27.0 ms | 55.7 ms | 27.1 ms | 51% | +0.3 ms |
| Titan RTX | 53.6 ms | 60.9 ms | 36.5 ms | 40% | +19.4 ms |

Fusing is worth 40–51% of the per-call cost everywhere, so that recommendation
is hardware-independent. The cost of guidance is not: it ranges from free on
the A6000-class card to +53% on the Titan RTX, which is why the report states
the card everywhere a latency appears. Anyone reproducing
the proposal's performance table on a real A6000 should rerun
`cluster/eval.csail.sbatch profile` there; nothing else needs to change.

## Protocol notes

- Upstream's evaluator ran without the safety checker. Our sweep kept it, and
  it blacked out 89 of 34,515 images, touching 60 distinct cases. Including
  them would distort both metrics: they score zero identity, and a black image
  can score *higher* CLIP similarity to an unrelated prompt than a real face
  does. Excluding every case flagged in any configuration keeps all 13
  configurations on identical cases. Unfiltered means are in `summary.csv`.
- Upstream compares every generated image with a single reference photo per
  subject. Our references are the same images used for conditioning, so
  identity measures likeness to the conditioning photo, as upstream does.
- Upstream's pair matching assumes exactly two detected faces. We extend it to
  any face count, with missing faces scoring zero. Because that makes the
  metric confound layout failure with weak likeness, the face-detection rate
  and the identity conditional on detection are both reported, and for the LCM
  baselines the distinction matters a great deal.
- Intervals resample cases. With 15 subjects they describe this benchmark, not
  new identities; bootstrapping over subjects would give wider intervals.
- The pair split dominates the case count (2,178 against 417), so any average
  taken across both splits is mostly a statement about pairs.
