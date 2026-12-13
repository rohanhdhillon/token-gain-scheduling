# Theory, H1–H3, and method (e)

**Thinh Pham · Token-Gain Scheduling · December 1, 2026**

This covers my part of the proposal: the theory behind token-gain scheduling (TGS), tests of hypotheses H1, H2 and H3, and the gain schedules for method (e). Method (e) and H3 were run with this repository's pipeline and Joyce's evaluator on the same 2,655 cases as the baselines (seed 42, 512 × 512, FP16, L40S on MIT Engaging). I regenerated baselines (a), (c) and (d) on the same hardware so that every comparison is paired.

TGS replaces the subject token with `e(g) = e_txt + g · (e_id − e_txt)` at each of the K LCM-LoRA steps. A gain of 0 uses the plain text token, and a gain of 1 uses FastComposer's fused identity token. Without CFG, each step is one U-Net call. Baseline (c) is the schedule `[0, 1, 1, 1]`.

Full tables with 95% bootstrap intervals are in [results.md](results.md).

## Summary

| | Result |
|---|---|
| **H0**: naive few-step (c) loses quality versus (a) | **Holds.** This matches Joyce's report. |
| **H1**: ε is affine in g for g ∈ [0, 3] | **False.** The response is a smooth but sharp switch. The linear range around g = 1 is about ±0.02 wide. |
| **H2**: finite-difference responses predict gain schedules | **False as proposed** (δ = 0.25). **Holds locally** (δ = 0.05, gains within ±0.1 of the default) for average effects only. This analysis was chosen after the main run, so it is secondary. |
| **H3**: noise-reinjecting samplers preserve identity better than deterministic ones | **Holds for the few-step LCM-LoRA samplers:** +0.016 to +0.046 identity, with a CLIP-T cost of about 0.015. **Fails for DDIM** with the base model: −0.069 on pairs. |
| **(e)** with the theory gains `[0, 1.21, 1, 1]` | **No improvement over (c).** No difference on singles; −0.078 identity on pairs. |
| Dev-tuned gains `[0.5, 1, 1, 1]` (beyond the proposal's (e); input for (f)) | **+0.023 identity on pairs over (c)**, also on held-out subjects. It matches (d) on pairs at half the U-Net calls. No difference on singles. |

## Method (e)

All deltas are paired means over identical (case, seed) pairs, with 95% bootstrap intervals; **bold** means the interval excludes 0. Rows flagged by the safety checker are dropped.

| Configuration | Gains | U-Net calls | Split | Identity | CLIP-T | Faces found |
|---|---|---:|---|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | – | 51 | single / pair | 0.595 / 0.471 | 0.195 / 0.221 | 100% / 96.7% |
| `c-lcm-k4-cfg1-delay1` | `[0,1,1,1]` | 4 | single / pair | 0.553 / 0.388 | 0.181 / 0.210 | 100% / 89.5% |
| `d-lcm-k4-cfg1.5-delay1` | `[0,1,1,1]` | 4 (8 NFE) | single / pair | 0.575 / 0.407 | 0.188 / 0.213 | 100% / 88.1% |
| `e-lcm-k4-r2gains` | `[0,1.21,1,1]` | 4 | single / pair | 0.559 / 0.310 | 0.172 / 0.199 | 100% / 75.9% |
| `e-lcm-k8-r2gains` | `[0,1.33,1,…,1]` | 8 | single / pair | 0.560 / 0.166 | 0.161 / 0.182 | 100% / 47.3% |
| `e-tuned-lcm-k4-first0.5` | `[0.5,1,1,1]` | 4 | single / pair | 0.560 / 0.411 | 0.177 / 0.206 | 100% / 93.6% |

| Tuned (e) vs | Split | Δ identity | Δ CLIP-T |
|---|---|---:|---:|
| (c) | single | +0.007 [−0.002, 0.017] | **−0.004** |
| (c) | pair | **+0.023** [0.015, 0.031] | **−0.005** |
| (c), held-out subjects | pair | **+0.016** [0.004, 0.028] | **−0.005** |
| (d) | single | **−0.014** | **−0.011** |
| (d) | pair | +0.005 [−0.004, 0.013] | **−0.007** |
| (a) | single / pair | **−0.034 / −0.060** | **−0.018 / −0.016** |

**How the tuned gains were chosen.** I searched 29 K = 4 schedules on the 35 cases that use only 5 dev subjects (000001, 000612, 001854, 002782, 002937): shared gains, separate key/value gains, and different first-step gains ([configs_dev.json](configs_dev.json)). The selection rule was fixed in [analyze_e.py](analyze_e.py) before any results existed: highest mean identity subject to CLIP-T ≥ CLIP-T(c) − 0.005. The winner was then run once on the full benchmark. "Held-out" means cases that contain none of the dev subjects.

**What did not work.** Every gain above 1 hurt on the dev cases, whether shared, key-only or value-only. Value gains of 1.5 or more destroy the face. The theory gains hurt two-subject images, and badly at K = 8.

## H3: noise reinjection

Each row compares a noise-reinjecting sampler with a deterministic one at matched steps and identity delay. TCD with γ = 0 is deterministic; γ = 1 is close to LCM.

| Reinjecting vs deterministic | Δ identity, single | Δ identity, pair | Δ CLIP-T |
|---|---:|---:|---:|
| LCM vs TCD γ=0, K=4 | **+0.028** | **+0.023** | **−0.016 / −0.013** |
| TCD γ=1 vs γ=0, K=4 | **+0.027** | **+0.016** | **−0.016 / −0.013** |
| TCD γ=0.5 vs γ=0, K=4 | +0.009 | +0.001 | **−0.010 / −0.007** |
| LCM vs TCD γ=0, K=8 | **+0.033** | **+0.046** | **−0.014 / −0.016** |
| DDIM η=1 vs η=0, 20 steps, base model, CFG 5, delay 4 | −0.003 | **−0.069** | **+0.006 / −0.003** |

For the distilled samplers, reinjecting noise trades a little text alignment for identity. Partial reinjection (γ = 0.5) gives no measurable identity gain.

## H1 and H2 (response-model tests)

These ran with my own harness around the original FastComposer code ([../thinh/](../), theory in [../thinh/theory/derivations.md](../theory/derivations.md), details in [../thinh/RESULTS.md](../RESULTS.md)) on the 15 CelebA test subjects × 4 prompts.

- **H1.** Over 1,020 recorded states, `‖ε(g) − affine(g)‖ / (g‖ε(1) − ε(0)‖)` stays at 0.7–1.0 for g ∈ [0.25, 1.25] and goes above 1 for g ≥ 1.5. The affine fit has R² ≈ 0.5.
  - A fine grid around g = 1 shows the response is continuous, but 60–80% of the change happens between g = 0.75 and 1.
  - Key-only gains (R² 0.76) and value-only gains (0.60) are also not affine.
  - The one-pass TGS ≈ two-pass CFG equivalence (R3) fails: the cosine between the two guidance directions is 0.07–0.38.
- **H2.** With δ = 0.25 finite differences, predicted versus actual effects of 20 test schedules have negative R² on every readout: latent projection, FaceNet and CLIP-T.
  - The ρ estimates needed for the theory gains are valid in only 13% of units (K = 4) and 2% (K = 8).
  - Locally (δ = 0.05, 12 schedules within ±0.1 of the default), schedule-level mean effects are predicted well:

    | Readout | r | R² |
    |---|---:|---:|
    | FaceNet | 0.98 | 0.85 |
    | CLIP-T | 0.95 | 0.86 |

    The sign is correct in 11 of 12 schedules. Per-image predictions still fail.

**Takeaway.** The fused identity token sits far from the text token (‖e_id − e_txt‖ ≈ 34 per token). Interpolating between them in embedding space acts like a switch rather than a dial, which is why gains above 1 break images and why theory-calibrated gains do not transfer. A strength knob would likely need to act on the cross-attention outputs instead.

## Reproducing

The [reproduction runner](../../../README.md#run-the-experiments) regenerates these evaluations using the committed theory and tuned schedules. The original dev search used 35 cases. A full-manifest run filtered to the five dev subjects has 360 cases, so provide the original 35-case manifest to reproduce the original selection table.

From the repository root on Engaging, after `cluster/setup.sh`, use the same manifest for generation and scoring:

```bash
D=$TGS_WORK/data; W=$TGS_WORK
E=individual_reports/thinh/method_e
# generate (array shards over cases), then score each configuration
mkdir -p logs
sbatch -W -J gen_main --array=0-7 "$E/job.sbatch" \
  "python -m tgs.run_e --manifest \"$D/full.jsonl\" --configs $E/configs_main.json --out \"$W/runs_e/main\" --shard \$SHARD --shards \$SHARDS" \
  "python -m tgs.run_e --manifest \"$D/full.jsonl\" --configs $E/configs_tuned.json --out \"$W/runs_e/main\" --shard \$SHARD --shards \$SHARDS"
sbatch -W -J score --array=0-12 "$E/job.sbatch" \
  "python -m evaluation.score --run \"$W/runs_e/main\" --manifest \"$D/full.jsonl\" --out \"$W/scores_e/main\" --index \$SHARD"
python "$E/analyze_e.py" --scores "$W/scores_e/main" --out "$W/scores_e/results.md"
```

| File | Purpose |
|---|---|
| [../tgs/run_e.py](../../../tgs/run_e.py) | Generation for any scheduler (LCM, TCD, DDIM, PNDM, DPM++) with gain schedules and `scheduler.step` kwargs. Records match `tgs.run`, so `evaluation.score` works unchanged. |
| [configs_main.json](configs_main.json) | (a), (c), (d), theory-gain (e) and the H3 configurations |
| [configs_dev.json](configs_dev.json), [configs_tuned.json](configs_tuned.json) | Dev search and the selected schedule |
| [analyze_e.py](analyze_e.py) | Dev selection rule, level tables and paired bootstrap tables |
| [h2_local_tests.json](h2_local_tests.json) | Test schedules for the local H2 check |
| [job.sbatch](job.sbatch) | Slurm wrapper (L40S, `mit_normal_gpu`) |
