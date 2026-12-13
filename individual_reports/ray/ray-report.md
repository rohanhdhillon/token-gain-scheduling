# Separate key and value gains, a schedule ablation, and who is in the picture

**Ray Zhang · Token-Gain Scheduling · December 2, 2026**

TGS-2K works end to end: every subject token can carry its own key gain and value gain at each step, with no extra U-Net evaluations. On the released FastComposer weights it reproduces the existing samplers bit for bit. The two gains do different jobs, as the attention algebra predicts. The key gain routes identity; the value gain sets how much of it is injected and breaks images quickly above 1.

A 10-schedule ablation on the full benchmark (2,655 cases each, exactly paired with baselines (c) and (d)) gives a clear negative result at K = 4. No constant or front-loaded gain *after* the text-only step beats the binary delay on two-subject identity. A per-face evaluation shows why: amplifying the keys makes whichever subject is named first take over the second person's face (a rerun with every pair's order swapped confirms it is position, not identity), and amplifying the values leaves the second person out. Lowering the value gain is the one knob that improves prompt alignment, at a steep identity cost.

The text-only step itself is where a graded schedule wins. Its identity gain is a dial. Raising it from 0 to 1 lifts the share of pair images with both people present from 80% to 91%, at a prompt-alignment cost that accelerates above 0.5, where the faces start to grow and crowd out the scene. Half the gain (`[0.5, 1, 1, 1]`) beats the binary delay without changing the composition: +0.023 two-subject identity, and both people present in 84.9% of pair images instead of 80.1%. That ties CFG 1.5's identity at half the NFE. At 0.75 the second person is drawn as often as in original FastComposer, with 4 NFE instead of 102.

Runs at two and eight steps show that what matters is the timestep at which identity switches on, not the number of steps. A full switch just after a text-only first step, at t = 879 (K = 8) or t = 839 (K = 6), leaves the second person out of 15–20% of pair images. At t = 759 that is 8–9% at both K = 4 and K = 8, and at t = 639 only 2.4%, though more faces are then unrecognizable. Softening the switch removes most of this: at K = 8, half the gain in the first two steps keeps both people in 2.7 points more pair images than CFG 1.5, with the same identity at half the NFE. The demo runs in a browser and is about 5× faster than original FastComposer per image.

[Key/value processor](../../tgs/attention.py) · [Ablation tables](../../reports/ablation/ablation.md) · [Softer first step](../../reports/delay/ablation.md) · [Eight steps](../../reports/k8/ablation.md) · [Switch timing](../../reports/switch_time.png) · [Failure-mode tables](../../reports/failures/failures.md) · [Gain grids](../../reports/kv/) · [Schedules](../../experiments/schedules/) · [Demo](../../demo/app.py)

## What I built

- **Separate key and value gains** (`tgs/attention.py`). A cross-attention processor reads keys from the subject token at its key gain and values from the token at its value gain. FastComposer wraps every attention processor on load; any call without separate gains runs the original diffusers processor unchanged, so baselines (a)–(d) are untouched. In the sampler, gains of shape `(K,)` are one shared gain per step (TGS-K) and `(K, 2)` are key/value pairs (TGS-2K). Gradients reach both columns, so Brian's training loop can learn them directly.
- **Exact gain endpoints** (`Conditioning.at_gain`). The old interpolation `text + g·(identity − text)` reproduced the fused token exactly for only about 65% of entries at g = 1 in fp16. `torch.lerp` in float32 is exact at both ends, so the binary delay written as gains `[0, 1, 1, 1]` now *is* baseline (c), bit for bit.
- **Gain schedules in `tgs.run`.** `--method tgs --schedules FILE` runs any list of named schedules from JSON, shared or key/value, with the same matched cases, seeds, records and resumption as the baselines. Thinh's estimated gains (e) and Brian's learned gains (f) drop in as JSON files.
- **Per-face scoring** (`evaluation/faces.py`). Same MTCNN and FaceNet as `evaluation.score`, but it keeps every detected face with its box, probability, visible area and similarity to all 15 references. On 24 real images it reproduces `evaluation.score`'s identity to within 0.00005 and its face counts exactly.
- **Failure modes** (`evaluation/failures.py`). Classifies each image by who is actually in it, with a recognition threshold calibrated on single-subject images rather than chosen by hand, or fixed with `--tau` so separate runs classify alike. It also reports how much of the image the faces cover, which shows when a schedule trades the scene for bigger faces.
- **Experiments.** `experiments/kv_grid.py` (real-model checks, grid, timing), `experiments/ablation.py` (tables, paired tests, identity–alignment figure, any K), `experiments/gallery.py` (seeded random image grids), `experiments/swap.py` and `experiments/order.py` (order-swapped pairs, and whether a lost subject follows its prompt position or its identity), `experiments/first_step.py` (the first-step gain figure), `experiments/switch_time.py` (failure modes against the timestep at which identity switches on), with `cluster/kv_grid.sbatch`, `cluster/ablation.sbatch` (any K, schedule file or manifest; generate and score in one job) and a `faces` mode in `cluster/eval.sbatch`.
- **Demo** (`demo/app.py`). A Gradio page: upload one or two photos, name each person, and sample in K single-pass steps with live key and value gains. It can also run original FastComposer on the same seed for comparison. Checked headlessly and in a browser on an H100.
- **Tests.** 45 unit tests, up from 10. They include deliberate-mutation checks that would catch a swapped key/value column or a misrouted unconditional branch.

## Why separate the keys from the values

FastComposer changes one token per subject, and cross-attention reads it twice: through the keys, which decide *where* each image position attends, and through the values, which decide *what* is injected. For one query position with attention weights *a* over the prompt tokens and a subject token *s*,

> output = Σⱼ aⱼ(g_k) · v_text,ⱼ + g_v · a_s(g_k) · Δv_s,

where Δv_s is the value difference between the fused identity token and the plain word. Within one layer the output is **exactly affine in the value gain**, so its effect grows without bound. The key gain only moves the subject's attention weight along a logistic curve, which stays between 0 and 1. A shared gain moves both at once. A unit test checks the affinity in g_v (curvature below 1e-12) and the non-affinity in g_k.

## Real-model validation

One NVIDIA H100 on Engaging (`ou_bcs_high`), fp16, released FastComposer weights, 4-step LCM, seed 42, one single-subject case (`000001-p00`) and one two-subject case (`000001-000612-p08`).

| Check (both cases) | Result |
|---|---|
| Baseline (c) run twice | identical |
| Binary delay written as shared gains `[0, 1, 1, 1]` vs baseline (c) | identical |
| Same delay as key/value pairs vs baseline (c) | identical |
| Non-trivial shared schedule `[0, 2, 1.5, 1]`, run twice | identical |
| Same schedule as equal key/value columns | identical |

Cost per batch-1 image, median (fastest) of 10 interleaved runs, including encoding, VAE decoding and the safety checker:

| Sampler | LoRA unfused | LoRA fused |
|---|---:|---:|
| Baseline (c), binary delay | 170.0 (166.5) ms | 117.0 (111.2) ms |
| TGS-K, shared gains | 172.1 (166.4) ms | 118.0 (111.0) ms |
| TGS-2K, equal columns (TGS-K's exact image) | 175.5 (171.9) ms | 122.4 (115.6) ms |
| TGS-2K, separate gains | 175.9 (172.7) ms | 121.9 (117.8) ms |

A shared gain schedule costs nothing over the binary delay. Separate gains add no MACs but about 4–5 ms per image (≈4%) of host-side overhead in this implementation; at batch 1 on an H100 that is the price of routing a second context through 32 attention layers in Python. Fusing the LCM-LoRA is worth 31% here, consistent with Joyce's measurements.

## What the key × value grid shows

![Two-subject grid](../../reports/kv/grid-000001-000612-p08.png)

Gains apply after the one text-only step; the tile at key 1, value 1 is baseline (c). The single-subject grid is [here](../../reports/kv/grid-000001-p00.png).

1. **Identity needs the key.** With key gain 0, the fused token's values change almost nothing: value gains 0, 0.5 and 1 give the same generic people. Identity transfer is gated by attention routing, not by the injected content.
2. **The value gain is fragile.** At value gain 1.5 the subjects turn into children in both cases; at 2 the image is destroyed (and often blacked out by the safety checker). Value gain 0.5 trades likeness for prompt adherence: the single subject gets the red hat the prompt asks for, where baseline (c) gives red hair.
3. **The key gain strengthens likeness but duplicates.** Key gain 2–3 with value 1 gives a stronger likeness but adds extra copies of the subject and copies text from the reference photo's background. In the pair, the man is duplicated and the woman is lost.

## Gain-schedule ablation at K = 4

Ten hand-set 4-step schedules, each starting with the same text-only step as baseline (c), ran on the full benchmark (450 single-subject and 2,205 two-subject cases, seed 42). Baselines (c) and (d, CFG 1.5) were regenerated on the same H100, so every comparison is exactly paired. Quality means drop the 185 cases flagged by the safety checker in any configuration, leaving 391 single and 2,079 pair cases. Identity for pairs is the weaker subject's FaceNet similarity, zero when that face is missing. "Both recognized" counts all 2,205 pair images, with flagged ones as failures.

| Schedule | Gains after the text-only step | NFE | Identity, 1 subject | Prompt, 1 subject | Identity, 2 subjects | Prompt, 2 subjects | Both recognized |
|---|---|---:|---:|---:|---:|---:|---:|
| (c) binary delay | 1 | 4 | 0.559 | 0.182 | 0.393 | 0.211 | 80.1% |
| (d) CFG 1.5 | 1 | 8 | **0.577** | 0.189 | **0.410** | 0.213 | 80.8% |
| v0.5 | key 1, value 0.5 | 4 | 0.221 | 0.207 | 0.111 | 0.231 | 10.8% |
| v0.75 | key 1, value 0.75 | 4 | 0.414 | 0.193 | 0.282 | 0.222 | 59.5% |
| v1.25 | key 1, value 1.25 | 4 | 0.515 | 0.172 | 0.302 | 0.192 | 61.7% |
| k1.5 | key 1.5, value 1 | 4 | 0.568 | 0.161 | 0.310 | 0.191 | 61.5% |
| k2 | key 2, value 1 | 4 | 0.548 | 0.145 | 0.209 | 0.169 | 39.5% |
| k1.5_v0.75 | key 1.5, value 0.75 | 4 | 0.424 | 0.172 | 0.253 | 0.205 | 52.1% |
| k2_first | key 2 at step 2, then 1 | 4 | 0.539 | 0.157 | 0.298 | 0.193 | 59.5% |
| g0.75 | shared 0.75 | 4 | 0.385 | **0.211** | 0.186 | **0.239** | 33.5% |
| g1.25 | shared 1.25 | 4 | 0.507 | 0.157 | 0.262 | 0.179 | 52.4% |
| g1.5_first | shared 1.5 at step 2, then 1 | 4 | 0.530 | 0.170 | 0.174 | 0.194 | 33.8% |

Every difference from (c) here is significant in a paired 95% case bootstrap except k2's single-subject identity (−0.011 [−0.022, 0.000]). The intervals and the paired tests against (d) are in [ablation/ablation.md](../../reports/ablation/ablation.md).

![Identity against prompt alignment](../../reports/ablation/identity_vs_alignment.png)

1. **The binary delay is a strong local optimum.** Every schedule lowers two-subject identity, by 0.08 to 0.28, and lowers the rate at which both people are recognized, by 18 to 69 points. CFG 1.5 is the only change that helps, at twice the NFE (+0.017 identity in both splits).
2. **Key amplification helps one subject but not two.** Key gain 1.5 raises single-subject identity by +0.009 [+0.001, +0.018] over (c). That matches (d) (−0.009 [−0.020, +0.001]) at half the NFE, but costs 0.021 in prompt alignment and draws the subject twice in 5% of images. In pairs, the same schedule loses 0.083 identity.
3. **The value gain below 1 is the prompt-alignment dial.** The schedules that lower the value gain, alone or with a shared gain (v0.5, v0.75, g0.75), are the only ones that raise prompt alignment in both splits, by 0.011 to 0.029. Each 0.25 they remove costs about 0.11–0.17 identity. Raising the value gain (v1.25) loses on both axes and trips the safety checker four times as often in single-subject images (4.4% vs 1.3%).
4. **A shared gain inherits both failure modes.** g1.25 is worse than k1.5 and v1.25 on three of the four quality columns. That is the case for TGS-2K: separate gains let a schedule push one knob without paying for the other.

Front-loading the boost into step 2 is milder than holding it (k2_first vs k2), but still below (c). So TGS-K's promised advantage has to come from what this grid did not vary: the length and softness of the text-only phase, and time-varying or per-subject gains. The first of those runs, [below](#a-softer-first-step), finds a schedule that beats the binary delay.

A seeded random sample of pair cases (not selected) shows the failure modes side by side: [gallery](../../reports/ablation/gallery-pairs-k4.jpg).

## Who is in the picture

A single identity score cannot say *why* a person is missing, so `evaluation.failures` sorts every two-subject image into one class:

- **both present**
- **merged**: one face resembles both subjects
- **duplicated**: one subject drawn twice and the other nowhere
- **one missing**: the other subject drawn unrecognizably, or not drawn at all
- **neither recognized**, **no face**, or **safety-flagged**

A face shows a subject when its FaceNet similarity reaches τ = 0.260. That is the equal-error point between genuine and impostor similarities on the 444 single-subject images from (c) with a face (EER 3.4%). Safety-flagged images stay a class, because strong gains trigger the checker systematically and dropping them would flatter TGS.

![Failure modes](../../reports/failures/failures.png)

| Two subjects, K = 4 | Both present | Duplicated | Merged | Other unrecognizable | Other not drawn | Neither, no face or flagged | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| (c) binary delay | 80.1% | 0.9% | 1.7% | 7.1% | 9.1% | 1.0% | 0.022 | 163 / 252 |
| (d) CFG 1.5 | 80.8% | 1.2% | 1.7% | 5.4% | 10.2% | 0.7% | 0.017 | 165 / 243 |
| v0.75 | 59.5% | 2.9% | 2.4% | **27.2%** | 3.7% | 4.2% | 0.013 | 316 / 483 |
| v1.25 | 61.7% | 1.8% | 1.9% | 10.7% | **19.4%** | 4.5% | 0.026 | 325 / 419 |
| k1.5 | 61.5% | **11.3%** | 2.2% | 9.2% | 14.1% | 1.9% | 0.031 | 137 / 672 |
| k2 | 39.5% | **29.7%** | 2.9% | 10.0% | 14.4% | 3.6% | **0.079** | 120 / 1,136 |
| g1.25 | 52.4% | 3.6% | 2.4% | 12.7% | **23.8%** | 5.1% | 0.029 | 263 / 674 |

Leakage is a recognized face's mean similarity to the *other* subject, over images where both are present. All twelve configurations, with intervals and paired differences, are in [failures/failures.md](../../reports/failures/failures.md).

1. **The baselines lose people, not likenesses.** In 16% of (c)'s pair images one subject is missing: half drawn unrecognizably and half not drawn at all. Merging is rare (1.7%). CFG 1.5 changes none of this significantly except 1.7 points fewer unrecognizable faces. So guidance does not fix the two-subject problem at K = 4.
2. **Each gain fails in its own way.**
   - *Keys above 1 duplicate:* +10.4 points at key 1.5 and +28.8 at key 2. Leakage between the two faces also rises 3.6-fold at key 2.
   - *Values above 1 drop the second person:* +10.2 points "not drawn" at value 1.25.
   - *Values below 1 keep both people in the picture but make them unrecognizable:* +20.1 points at value 0.75.
   - *A shared gain mixes these:* at 1.25 mostly not drawn, plus duplication and safety flags.

   Identity blending in pairs shows up as whole-face takeover, not as blended faces: "merged" stays at or below 4.4% everywhere.
3. **The first-named subject takes over, by position rather than identity.** The second-named subject is the one that goes missing: 252 vs 163 cases in (c), and 1,136 vs 120 at key gain 2. To separate position from identity, every pair case was generated again with the other person named first: same people, template and seed ([order/order.md](../../reports/order/order.md)).
   - *Key amplification creates a position bias.* Under key gain 2 the second-named subject is lost in 51.5% of images as listed and 46.8% swapped; the first-named in 5–6% either way. Among cases that lose someone in both orders, 76% [73, 80] lose the same prompt slot rather than the same person.
   - *The baseline mostly loses particular people.* In (c), 68% [61, 74] of these double losses are the same person both times: some subjects are simply hard to draw at K = 4.
   - *The bias is strongest when a man is named first.* Pooled over both orders, key gain 2 loses the second person in 61–75% of images that name a man first and 32–38% of those that name a woman first.

## Original FastComposer against the few-step samplers

Rohan's baseline sweep (13 configurations × 2,655 cases, RTX A6000 on Engaging) was scored with the same per-face classes and threshold: [baselines/failures.md](../../reports/baselines/failures.md).

| Two subjects | NFE | Both present | Other not drawn | Other unrecognizable | Identity switches on at |
|---|---:|---:|---:|---:|---:|
| (a) original, PNDM K = 50, CFG 5 | 102 | 93.3% | 3.1% | 2.3% | |
| (b) DPM++ K = 20, CFG 5 | 40 | **94.6%** | **2.4%** | **2.0%** | |
| (c) LCM K = 4 | 4 | 80.0% | 9.1% | 7.1% | t = 759 |
| (c) LCM K = 6 | 6 | 73.0% | 15.1% | 7.8% | t = 839 |
| (c) LCM K = 8 | 8 | 79.2% | 7.7% | 8.0% | t = 759 |
| (d) LCM K = 4, CFG 1.5 | 8 | 80.8% | 10.3% | 5.2% | t = 759 |
| (d) LCM K = 6, CFG 1.5 | 12 | 75.0% | 15.7% | 3.4% | t = 839 |
| (d) LCM K = 8, CFG 1.5 | 16 | 82.5% | 7.6% | 4.9% | t = 759 |

![Failure modes of the baselines](../../reports/baselines/failures.png)

1. **Few-step sampling loses people, not likenesses.** The original keeps both people in 93.3% of pair images and DPM++ in 94.6–94.7%; LCM keeps them in 73–83% at every K and guidance scale. The deficit is mostly the second person not being drawn (3.1% → 7.6–17.1%), partly drawn unrecognizably. Duplication and merging stay at or below 3% everywhere, and single subjects are recognized in 94–98% of LCM images against 98.2% for the original.
2. **Guidance fixes recognizability, not presence.** At every K, CFG 1.5 lowers "unrecognizable" (7.1 → 5.2, 7.8 → 3.4, 8.0 → 4.9%) but leaves "not drawn" where it was (9.1 → 10.3, 15.1 → 15.7, 7.7 → 7.6%). CFG 2 raises "not drawn" further (11.7–17.1%).
3. **The second person is dropped most where the switch to identity comes earliest.** The binary delay switches from text to full identity at t = 759 at K = 4 and 8 but at t = 839 at K = 6. There "not drawn" doubles to 15–17%, with or without guidance, and both-present falls to 73–75%. More steps do not help; when and how identity enters does. The next section changes exactly that, and finds that softening the switch, or removing it, draws the second person far more reliably. Eight-step runs that move the switch earlier and later confirm that its timestep is the cause ([below](#when-identity-switches-on)).

The same conclusions hold with τ calibrated on (a)'s own single-subject images (0.292 instead of 0.260): both present in 91.6% of (a)'s pair images and 70–80% of LCM's.

Two independent generations of the baselines agree: this A6000 run, scored here, matches Joyce's Titan RTX run on all 26 quality means to within 0.0031 identity and 0.0006 prompt alignment (57 and 60 cases flagged respectively). Its records also give the A6000 latency the proposal asks for, which Joyce could not measure at CSAIL: median 1.95 s per image for (a), 0.30 s for (c) at K = 4 (6.4×) and 0.32 s for (d) (6.0×), batch 1, FP16 ([baselines/a6000/results.md](../../reports/baselines/a6000/results.md)).

## A softer first step

The ablation above changed the gains *after* the text-only step. Nine more schedules change the first two steps:

- the first step's identity gain at 0.25, 0.5, 0.75 and 1, between the binary delay (0) and no delay at all (1);
- half the key gain or half the value gain in the first step, with the other at 1;
- three longer text phases: a second text-only step (delay2), half the gain in step 2 (ramp), and half the value gain in step 2 (ramp_v).

They ran on the same H100 and pair exactly with (c) and (d). Quality means drop the 63 cases flagged in any of these eleven configurations (427 single-subject and 2,165 pair cases remain), so the (c) and (d) rows differ slightly from the table above; presence classes count all images. Face area is the share of the image covered by the two largest detected faces in unflagged pair images.

| Schedule | Gains per step | Identity, 1 subject | Prompt, 1 subject | Identity, 2 subjects | Prompt, 2 subjects | Both present | Other not drawn | Other unrecognizable | Face area |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| (c) binary delay | 0, 1, 1, 1 | 0.558 | 0.182 | 0.389 | 0.210 | 80.1% | 9.1% | 7.1% | 17.6% |
| (d) CFG 1.5, 8 NFE | 0, 1, 1, 1 | **0.577** | 0.189 | 0.407 | 0.213 | 80.8% | 10.2% | 5.4% | 16.8% |
| soft0.25 | 0.25, 1, 1, 1 | 0.560 | 0.179 | 0.403 | 0.210 | 81.6% | 7.1% | 7.5% | 17.6% |
| soft0.5 | 0.5, 1, 1, 1 | 0.564 | 0.178 | 0.412 | 0.206 | 84.9% | 4.9% | 6.6% | 17.8% |
| soft0.75 | 0.75, 1, 1, 1 | 0.575 | 0.166 | 0.436 | 0.197 | 88.9% | 3.4% | 5.4% | 19.2% |
| nodelay | 1, 1, 1, 1 | 0.572 | 0.154 | **0.440** | 0.186 | **91.0%** | **2.6%** | **5.1%** | 25.6% |
| soft_k0.5 | (key 0.5, value 1), 1, 1, 1 | 0.573 | 0.173 | 0.396 | 0.198 | 80.6% | 11.0% | 5.2% | 19.9% |
| soft_v0.5 | (key 1, value 0.5), 1, 1, 1 | 0.559 | 0.164 | 0.406 | 0.198 | 84.1% | 5.9% | 7.0% | 18.0% |
| ramp_v | 0, (key 1, value 0.5), 1, 1 | 0.525 | 0.195 | 0.391 | 0.221 | 80.5% | 3.4% | 10.8% | 16.2% |
| ramp | 0, 0.5, 1, 1 | 0.491 | 0.214 | 0.367 | 0.234 | 76.5% | 3.3% | 14.0% | 16.3% |
| delay2 | 0, 0, 1, 1 | 0.486 | **0.216** | 0.340 | **0.235** | 71.5% | 4.6% | 15.9% | 16.2% |

![The first step's identity gain](../../reports/delay/first_step.png)

Tables with intervals and paired tests: [delay/ablation.md](../../reports/delay/ablation.md), [delay/failures.md](../../reports/delay/failures.md). Two galleries use the same random pair cases as the one above: [the first-step gain](../../reports/delay/gallery-pairs-k4-first-step.jpg) and [the longer text phases](../../reports/delay/gallery-pairs-k4.jpg).

1. **The first step's gain is a dial between the people and the prompt.** From 0 to 1, the share of pair images with both people present rises at every step: 80.1, 81.6, 84.9, 88.9, 91.0%. Two-subject identity rises by up to +0.051 [+0.042, +0.060]. Nearly all of the gain is the second person being drawn at all ("not drawn" falls from 9.1% to 2.6%). The price is prompt alignment, and it accelerates: −0.001, −0.004, −0.013 and −0.025 on two subjects, about the same on one.
2. **Face size explains the price.** Up to 0.5 the composition stays put: the two faces cover 17.6–17.8% of the image. So soft0.5's +4.7 points [+2.8, +6.6] of both-present do not come from bigger faces. Above 0.5 the faces grow, to 19.2% at 0.75 and 25.6% at 1, more than original FastComposer's 21.1%, and the scene recedes. In the gallery, the watercolor, the city and the snow fade as the gain approaches 1. Single-subject images show the same trade: identity +0.017 at 0.75 for −0.016 prompt alignment. That is the trade FastComposer's delay exists to avoid; TGS turns it from a switch into a setting.
3. **Against the references.**
   - *CFG 1.5:* soft0.5 keeps both people in 4.1 points [+2.1, +5.9] more pair images than (d) at half the NFE, with the same two-subject identity (+0.005 [−0.004, +0.013]) and −0.007 prompt alignment. soft0.75 adds 8.1 points [+6.3, +10.0] and +0.030 identity for −0.016 alignment.
   - *Original FastComposer:* paired on the same cases and seeds with Rohan's A6000 run ([delay/vs-original](../../reports/delay/vs-original/failures.md)), soft0.75 draws the second person as often as the original (3.4% vs 3.1% "not drawn", no significant difference) with 4 NFE instead of 102. What remains of the gap, −4.4 points [−6.0, −2.9] of both-present, is mostly unrecognizable faces. The binary delay trails the original by 13.2 points [11.5, 15.0].
   - *Subject order:* soft0.5's gain survives swapping the subject order (83.9% both present against 78.2% for (c)) and shrinks the position bias: in pairs of two women, the second-named one is lost in 5.4% of images instead of 10.2% (both orders pooled).
4. **In the first step, the key and value gains should move together.** Splitting the half gain loses to the shared gain at equal prompt cost. On the two-subject frontier both split schedules sit 0.03–0.04 identity below the shared-gain curve. This qualifies the case for TGS-2K made above: separate gains beat a shared gain when amplifying after the text-only step, where keys and values fail differently, but not in the first step.
   - *Key 0.5, value 1* costs 0.013 two-subject prompt alignment, three times soft0.5's cost, yet keeps both people no more often than (c) (80.6%). Its faces are bigger (+2.3 points), and it reverses the position bias: the *first*-named subject goes missing more often than the second (260 vs 147 cases; (c): 163 vs 252).
   - *Key 1, value 0.5* matches soft0.5's presence (84.1%) but costs the same 0.013 alignment as key 0.5, value 1.
5. **A longer text phase moves the other way.** Every schedule in this section except key 0.5/value 1 gets the second person drawn more often than (c). The ones that *remove* identity early (delay2, ramp) make 7–9 points more faces unrecognizable, shrink the faces (16.2–16.3% of the image) and gain +0.024 to +0.034 prompt alignment. ramp_v keeps two-subject identity (+0.002 [−0.006, +0.010]) and gains +0.010 alignment, but costs 0.033 single-subject identity.

## Two and eight steps

### Two steps

At K = 2 the delay formula gives no text-only step, so baseline (c) is already the no-delay schedule `[1, 1]`. Three schedules take identity out of the first step again: all of it (delay1), half of it (soft0.5), or half of the value only (soft_v). They ran with (c) and (d) on the same H100. Quality means drop the 212 cases flagged in any configuration (366 single-subject and 2,077 pair cases remain): at two steps the safety checker fires more often, most of all under CFG.

| Schedule | Gains per step | Identity, 1 subject | Prompt, 1 subject | Identity, 2 subjects | Prompt, 2 subjects | Both present | Other not drawn | Other unrecognizable | Face area |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| (c) no delay | 1, 1 | **0.535** | 0.157 | **0.409** | 0.185 | **85.8%** | **1.6%** | **10.7%** | 25.7% |
| (d) CFG 1.5, 4 NFE | 1, 1 | **0.536** | 0.164 | 0.380 | 0.180 | 80.9% | 4.5% | 11.7% | 25.4% |
| soft0.5 | 0.5, 1 | 0.456 | 0.200 | 0.317 | 0.227 | 65.5% | 3.3% | 21.5% | 16.7% |
| soft_v | (key 1, value 0.5), 1 | 0.493 | 0.177 | 0.318 | 0.213 | 63.7% | 3.2% | 23.5% | 17.1% |
| delay1 | 0, 1 | 0.410 | **0.217** | 0.285 | **0.236** | 57.8% | 5.4% | 23.7% | 16.5% |

Tables with intervals and paired tests: [k2/ablation.md](../../reports/k2/ablation.md), [k2/failures.md](../../reports/k2/failures.md); [gallery](../../reports/k2/gallery-pairs-k2.jpg) of the same random cases as above.

1. **The first-step dial holds, from its other end.** Taking identity out of the first step lowers presence and identity and raises prompt alignment, in order: gain 1, 0.5, 0 keeps both people in 85.8%, 65.5% and 57.8% of pair images, at prompt alignment 0.185, 0.227 and 0.236. The faces shrink from 25.7% to 16.5–16.7% of the image, and the scene comes back. In the gallery, the snow, the city, the jungle and the watercolor reappear at gain 0.5 and 0, but the faces blur.
2. **With one step left, late identity cannot be recognized.** When most of the identity arrives at t = 499, the second person is still drawn (3–5% "not drawn"), but one face is unrecognizable in 21–24% of pair images, and single-subject recognition falls from 93.6% to 74.4% at gain 0. At K = 2, unlike K = 4, no schedule beats the default on identity.
3. **The shared first-step gain again beats the split.** Key 1 with value 0.5 gives the same two-subject identity as the shared 0.5 (0.318 vs 0.317) at 0.014 lower prompt alignment, as at K = 4.
4. **CFG 1.5 hurts at two steps.** It costs 0.029 two-subject identity and 4.9 points [3.2, 6.5] of both-present, and the safety checker blacks out 8.4% of its single-subject images (0.9% without CFG).

Across step counts, four steps with the first-step gain at 0.75 beat the two-step default on two-subject identity (0.436 vs 0.409), prompt alignment (0.197 vs 0.185) and presence (88.9% vs 85.8%), for two more U-Net evaluations. Both runs used the same cases, seeds and GPU type; the quality means are over each run's own unflagged cases.

### Eight steps

At K = 8 the delay formula gives two text-only steps, so baseline (c) switches to identity at t = 759, as at K = 4. Five schedules ran with (c) and (d) on the same H100:

- the switch one step earlier (delay1, t = 879) or one step later (delay3, t = 639);
- half the gain in the second step (ramp), or in the first two (soft0.5);
- key gain 1.5 after the switch (k1.5).

Quality means drop the 30 cases flagged in any configuration (439 single-subject and 2,186 pair cases remain).

| Schedule | Gains per step | Identity, 1 subject | Prompt, 1 subject | Identity, 2 subjects | Prompt, 2 subjects | Both present | Other not drawn | Other unrecognizable | Face area |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| (c) binary delay | 0, 0, then 1 | 0.532 | 0.187 | 0.384 | 0.211 | 78.8% | 7.9% | 8.4% | 16.8% |
| (d) CFG 1.5, 16 NFE | 0, 0, then 1 | **0.561** | 0.199 | **0.412** | 0.216 | 82.3% | 7.9% | **4.8%** | 16.2% |
| delay1 | 0, then 1 | 0.559 | 0.164 | 0.322 | 0.196 | 66.6% | 20.4% | 7.6% | 18.3% |
| delay3 | 0, 0, 0, then 1 | 0.516 | **0.207** | 0.389 | **0.220** | 81.5% | **2.4%** | 11.5% | 15.7% |
| ramp | 0, 0.5, then 1 | 0.543 | 0.186 | 0.395 | 0.210 | 81.8% | 6.7% | 8.7% | 16.9% |
| soft0.5 | 0.5, 0.5, then 1 | 0.544 | 0.180 | 0.409 | 0.205 | **85.0%** | 4.2% | 7.1% | 16.6% |
| k1.5 | 0, 0, then key 1.5, value 1 | 0.542 | 0.164 | 0.324 | 0.189 | 65.5% | 12.3% | 8.8% | 16.8% |

Tables with intervals and paired tests: [k8/ablation.md](../../reports/k8/ablation.md), [k8/failures.md](../../reports/k8/failures.md); [gallery](../../reports/k8/gallery-pairs-k8.jpg) of the same random cases as above.

1. **At t = 879, how much identity arrives decides who is drawn.**
   - *A full switch there (delay1)* leaves the second person out of 20.4% of pair images, +12.5 points [+10.7, +14.3] over (c), more than any other schedule in this report with gains at or below 1. Two-subject identity falls by 0.063. In the gallery its faces are bigger, and in the city scene the second person is pushed out of the frame.
   - *Half the gain there (ramp)* does the opposite: +2.9 points [+1.4, +4.5] of both-present and +0.011 [+0.005, +0.017] two-subject identity. Prompt alignment and every failure class are unchanged or better. It is the only schedule in this report that improves on its binary delay with no significant cost on any measure.
2. **A later switch trades absence for unrecognizable faces.** delay3 (t = 639) leaves the second person out of only 2.4% of pair images (−5.6 points [−6.7, −4.4]) but draws 3.0 points [+1.5, +4.6] more of them unrecognizably. Net, it gains 2.7 points [+0.9, +4.6] of both-present and +0.010 two-subject prompt alignment, with two-subject identity unchanged (+0.005 [−0.003, +0.013]). With one identity step fewer, single subjects lose 0.016 identity [0.004, 0.028] for +0.019 prompt alignment.
3. **Softening the first steps beats CFG 1.5 on presence at half the NFE.** soft0.5 keeps both people in 85.0% of pair images: +6.2 points [+4.3, +8.2] over (c) and +2.7 [+1.0, +4.7] over (d). Its two-subject identity matches (d)'s (−0.003 [−0.011, +0.005]), for 0.011 less prompt alignment. On single subjects, (d) keeps 0.017 more identity.
4. **Key gain above 1 duplicates at eight steps too.** k1.5 draws one subject twice in 9.0% of pair images (+7.8 points [+6.5, +9.0]) and keeps both people in only 65.5%, as at K = 4 (11.3% and 61.5%).
5. **Guidance again fixes recognizability, not presence.** (d) draws 3.6 points [2.2, 4.9] fewer unrecognizable faces and leaves "not drawn" at 7.9%.

Once the first step is softened, eight steps add nothing over four. K = 8's soft0.5 and K = 4's both reach full identity at t = 759 after half the gain. They match on two-subject identity (0.409 vs 0.412), prompt alignment (0.205 vs 0.206) and both-present (85.0% vs 84.9%), at twice the NFE. The binary delays, which also both switch at t = 759, match too (0.384 vs 0.389, 0.211 vs 0.210, 78.8% vs 80.1%). Same cases, seeds and GPU type; quality means are over each run's own unflagged cases.

## When identity switches on

FastComposer delays identity by a share of the steps, so where the switch lands in the noise schedule depends on K. Here is every binary schedule in this report (text only, then full identity; shared gains; no guidance), by the timestep at which identity switches on:

| Switch at | Schedule | Text-only steps | Both present | Other not drawn | Other unrecognizable | Face area |
|---|---|---:|---:|---:|---:|---:|
| t = 999 | K = 2, (c) | 0 | 85.8% | 1.6% | 10.7% | 25.7% |
| t = 999 | K = 4, nodelay | 0 | 91.0% | 2.6% | 5.1% | 25.6% |
| t = 879 | K = 8, delay1 | 1 | 66.6% | 20.4% | 7.6% | 18.3% |
| t = 839 | K = 6, (c), A6000 run | 1 | 73.0% | 15.1% | 7.8% | 18.1% |
| t = 759 | K = 4, (c) | 1 | 80.1% | 9.1% | 7.1% | 17.6% |
| t = 759 | K = 8, (c) | 2 | 78.8% | 7.9% | 8.4% | 16.8% |
| t = 639 | K = 8, delay3 | 3 | 81.5% | 2.4% | 11.5% | 15.7% |
| t = 499 | K = 4, delay2 | 2 | 71.5% | 4.6% | 15.9% | 16.2% |
| t = 499 | K = 2, delay1 | 1 | 57.8% | 5.4% | 23.7% | 16.5% |

![When identity switches on](../../reports/switch_time.png)

1. **The timestep of the switch, not the step count, sets how often the second person is left out.** One text-only step leaves the second person out of 20.4% of pair images at K = 8, 15.1% at K = 6, 9.1% at K = 4 and 5.4% at K = 2, because it ends at t = 879, 839, 759 and 499. Two text-only steps at K = 8 also end at t = 759, and land where one does at K = 4 (7.9% vs 9.1%). Rohan's A6000 run reproduces both t = 759 rates to within 0.2 points.
2. **The worst time to switch is just after a text-only first step.** "Not drawn" peaks for a switch at t = 879 or 839 and falls as the switch moves later, to 2.4% at t = 639. With identity from the first step there is no switch, and only 1.6–2.6% are left out.
   - *One reading:* the text-only step sketches a layout for two generic people, and a full-strength switch while that sketch is still faint re-plans it around the identities. The faces come out bigger (18.3% of the image at t = 879 against 15.7% at t = 639), and nearly all of the extra losses are the second-named subject (482 cases against (c)'s 251; the first-named 202 against 181). The runs show the pattern, not this mechanism.
   - *Few large steps seem to be what makes it a hazard.* Original FastComposer switches in the same range (t = 781, after 11 of its 51 PNDM iterations, with CFG 5), but leaves the second person out of only 3.1% of images. Guidance did not lower "not drawn" for LCM at any K, so its many small steps are the likelier difference.
3. **Later switches trade absence for unrecognizable faces.** From t = 639 on, too few identity steps remain: "unrecognizable" rises to 11.5% at t = 639 and to 15.9–23.7% at t = 499, where K = 2 has a single identity step left.
4. **Softening the switch removes most of the hazard.** At t = 879, half the gain instead of full turns −12.2 points of both-present into +2.9 (K = 8 ramp against delay1, both relative to (c)). Half the gain before t = 759 adds 4.7 points of both-present at K = 4 and 6.2 at K = 8 (soft0.5).

So a schedule, learned or hand-set, should be written over timesteps rather than step indices. It should not jump from text to full identity between about t = 880 and t = 760: either start with partial identity, or switch at or below t ≈ 640 and accept more unrecognizable faces. This also explains why K = 6 is the weakest LCM baseline: its one-step delay switches at t = 839. A two-step delay at K = 6 would switch at t = 679; that is untested.

## Demo

`python -m demo.app` serves the page; `sbatch cluster/demo.sbatch serve` runs it on an Engaging GPU node and prints the SSH tunnel command.

The page was checked end to end in a browser through such a tunnel, on the two-subject chess example. After a startup warmup, TGS took 0.17 s for 4 U-Net evaluations. Original FastComposer took 0.86 s for 102 evaluations on the same seed, 5.0× slower. Both timings include encoding, decoding and the safety checker, on one H100.

The headless smoke test (`sbatch cluster/demo.sbatch smoke`) covers one and two subjects, K = 4 and 8, and non-default gains.

## Notes for the team

- **Brian:** start learning from a softened first step, not from the binary delay. soft0.5 (`[0.5, 1, 1, 1]`) beats (c) on two subjects without changing the composition, and raising the first step's gain is the only change found so far that keeps both people in more pair images at 4 NFE. Keep that step's key and value gains tied, or at least start them equal: splitting them did worse than the shared gain at the same prompt cost. Put two-subject presence and prompt alignment in the objective, and watch face area: past 0.5 the first-step gain buys presence by growing the faces. After the first step, key gains above 1 duplicate subjects in pairs, and value gains above about 1.25 leave the image manifold within a step or two. Write the schedule over timesteps, not step indices: the same jump from text to full identity leaves the second person out of 20% of pair images at t = 879 and 2.4% at t = 639, and half the gain at t = 879 helps instead of hurting.
- **Thinh:** test H1 separately for the two gains: each layer is exactly affine in the value gain but not in the key gain, so the whole U-Net's affinity will differ between them. The first-step sweep gives five matched points (gain 0 to 1, K = 4) to check estimated gains against. Its end-to-end effects are not linear: face area is flat up to 0.5 and then rises steeply.
- **Joyce:** report flags as failures, not only as dropped cases: value amplification raises the single-subject flag rate from 1.3% to 4.4%. TGS-2K adds no MACs and about 4 ms per image of host overhead on an H100. Rohan's A6000 run reproduces your Titan RTX scores within 0.0031 and gives the A6000 latencies ([baselines/a6000/results.md](../../reports/baselines/a6000/results.md)).
- **Rohan:** the failure modes of (a)–(d) are in [baselines/failures.md](../../reports/baselines/failures.md). Copy runs from pool to scratch before scoring: pool reads cost about 0.15 s per file, enough to time out a scoring job, while a 48-way parallel rsync copied all 16 GB in 2 minutes. The K = 6 baselines lose more people because the delay formula puts their switch at t = 839 ([When identity switches on](#when-identity-switches-on)); a two-step delay at K = 6 (switch at t = 679) is worth one run.
- **Poster:** [the first-step dial](../../reports/delay/first_step.png), [the switch timing](../../reports/switch_time.png), [the failure modes](../../reports/failures/failures.png) and [the first-step gallery](../../reports/delay/gallery-pairs-k4-first-step.jpg) carry the main results.

## Reproduce on Engaging

```bash
bash cluster/setup.sh
mkdir -p logs
sbatch cluster/kv_grid.sbatch                # checks, grids and timing (about a minute on an H100)
sbatch cluster/ablation.sbatch generate      # 12 configurations x 2,655 cases (2 h 13 min on one H100)
sbatch --dependency=afterok:<job> cluster/ablation.sbatch score    # scores and per-face records (23 min)
```

The follow-up runs share the job name, so `--dependency=singleton` runs them one at a time; each generates and scores in one job and resumes if resubmitted. The first two K = 4 sets join the hand-set run, whose baselines are already there.

```bash
J="--dependency=singleton"
sbatch $J --export=ALL,SCHEDULES=experiments/schedules/k4_delay.json,BASELINES= cluster/ablation.sbatch all
sbatch $J --export=ALL,SCHEDULES=experiments/schedules/k4_soft.json,BASELINES= cluster/ablation.sbatch all
python -m experiments.swap --manifest $TGS_WORK/data/full.jsonl --out $TGS_WORK/data/swapped.jsonl
sbatch $J --export=ALL,NAME=swapped,MANIFEST=swapped.jsonl,SCHEDULES=experiments/schedules/swapped.json,BASELINES=c \
    cluster/ablation.sbatch all
sbatch $J --export=ALL,STEPS=2,NAME=k2,SCHEDULES=experiments/schedules/k2.json cluster/ablation.sbatch all
sbatch $J --export=ALL,STEPS=8,NAME=k8,SCHEDULES=experiments/schedules/k8.json cluster/ablation.sbatch all
```

Then, anywhere with the score and face files (`<eval>` is `$TGS_WORK/eval/<revision>`; the hand-set run now holds both K = 4 sets, so each analysis names its configurations):

```bash
C="c-lcm-k4-cfg1-delay1 d-lcm-k4-cfg1.5-delay1"
H="$C $(for n in v0.5 v0.75 v1.25 k1.5 k2 k1.5_v0.75 k2_first g0.75 g1.25 g1.5_first; do printf 'tgs-lcm-k4-%s ' $n; done)"
F="$C $(for n in delay2 ramp ramp_v soft0.25 soft0.5 soft0.75 nodelay soft_k0.5 soft_v0.5; do printf 'tgs-lcm-k4-%s ' $n; done)"
python -m experiments.ablation --scores <eval>/handset/scores --configs $H --out reports/ablation
python -m evaluation.failures --faces <eval>/handset/faces --configs $H --out reports/failures \
    --reference c-lcm-k4-cfg1-delay1 --calibrate-on c-lcm-k4-cfg1-delay1      # sets tau = 0.260
python -m experiments.ablation --scores <eval>/handset/scores --configs $F --out reports/delay \
    --schedules experiments/schedules/k4_delay.json experiments/schedules/k4_soft.json
python -m evaluation.failures --faces <eval>/handset/faces --configs $F --tau 0.260 \
    --reference c-lcm-k4-cfg1-delay1 --out reports/delay
python -m experiments.order --original <eval>/handset/faces --swapped <eval>/swapped/faces --tau 0.260 --out reports/order
python -m experiments.ablation --scores <eval>/k2/scores --schedules experiments/schedules/k2.json --out reports/k2
python -m evaluation.failures --faces <eval>/k2/faces --tau 0.260 --reference c-lcm-k2-cfg1-delay0 --out reports/k2
python -m experiments.ablation --scores <eval>/k8/scores --schedules experiments/schedules/k8.json --out reports/k8
python -m evaluation.failures --faces <eval>/k8/faces --tau 0.260 --reference c-lcm-k8-cfg1-delay2 --out reports/k8
```

Rohan's baselines (`<baseline eval>` scored from his run) and the comparison with original FastComposer, which links his (a) records into a folder with the first-step schedules (same cases, seeds and references):

```bash
python -m evaluation.analyze --scores <baseline eval>/scores --out reports/baselines/a6000
python -m evaluation.failures --faces <baseline eval>/faces --tau 0.260 --reference a-pndm-k50-cfg5-delay11 --out reports/baselines
mkdir -p vs-a && cp <eval>/handset/faces/references.json vs-a/
ln -s <baseline eval>/faces/a-pndm-k50-cfg5-delay11.jsonl vs-a/
for c in c-lcm-k4-cfg1-delay1 tgs-lcm-k4-soft0.5 tgs-lcm-k4-soft0.75 tgs-lcm-k4-nodelay; do
    ln -s <eval>/handset/faces/$c.jsonl vs-a/; done
python -m evaluation.failures --faces vs-a --tau 0.260 --reference a-pndm-k50-cfg5-delay11 \
    --out reports/delay/vs-original --no-figures
python -m experiments.first_step      # reports/delay/first_step.png from the tables above
python -m experiments.switch_time     # reports/switch_time.png from the k2, delay, baselines and k8 failure tables
```
