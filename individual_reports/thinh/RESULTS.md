# H1 / H2 / H3 and method (e) results (Thinh) — updated 2026-12-01

All numbers are from MIT ORCD Engaging (L40S, fp32 for H1, default precision for H2), outputs in
`results/cl_*`. The same experiments run on a Mac (Apple GPU) give the
same H1 numbers to ~3 decimals and the same H2 conclusions.

Setup: the 15 held-out CelebA subjects of FastComposer, prompts 0/10/20/30 (accessory, style, action,
context), FastComposer = PNDM 50 steps, CFG 5, identity from step 11 (100 U-Net calls).
TGS = LCM-LoRA, K steps, one U-Net call per step, subject token `e(g) = e_txt + g (e_id − e_txt)`.

## Update 2026-12-01: method (e) and H3 on Rohan's pipeline (full benchmark)

Same pipeline and evaluator as Rohan/Joyce (`external/fastcomposer-baselines`, `tgs/run_e.py`,
`evaluation.score`), 2655 cases (single + pair), seed 42, L40S. Baselines a/c/d were regenerated on the same
hardware for paired comparisons. Full tables: `method_e/results.md` (raw scores on Engaging:
`$TGS_WORK/scores_e/`). Δ = paired mean [95% bootstrap CI]; "sig." = CI excludes 0.

**Method (e), K=4 (4 U-Net calls), Δ vs baseline c (same 4 steps):**

| gains | split | Δ identity | Δ CLIP-T | both faces found |
|---|---|---|---|---|
| theory `[0, 1.21, 1, 1]` | single | +0.006 [−0.003, 0.016] | −0.010 (sig.) | 100% |
| theory `[0, 1.21, 1, 1]` | pair | **−0.078** (sig.) | −0.011 (sig.) | 76% (c: 89.5%) |
| dev-tuned `[0.5, 1, 1, 1]` | single | +0.007 [−0.002, 0.017] | −0.004 (sig.) | 100% |
| dev-tuned `[0.5, 1, 1, 1]` | pair | **+0.023** [0.015, 0.031] (sig.) | −0.005 (sig.) | 93.6% |

- The dev-tuned gains were chosen on 5 dev subjects by a rule fixed in advance (max identity with
  CLIP-T ≥ c − 0.005, over 29 schedules). On held-out cases (no dev subject) the pair gain still holds:
  +0.016 [0.004, 0.028].
- Tuned (e) vs d (CFG 1.5, **8** calls): pairs no difference (+0.005), singles −0.014; CLIP-T −0.007 to −0.011.
  So (e) matches d's identity on pairs at half the U-Net calls. It does not reach (a) (−0.034 single, −0.060 pair).
- Theory gains at K=8 are worse (pairs: −0.22 identity, 47% faces found). Any gain > 1 (shared, key or value)
  hurt on dev; value gains ≥ 1.5 destroy faces.

**H3 (identity Δ: noise-reinjecting minus deterministic, matched steps and delay):**

| comparison | single | pair | CLIP-T |
|---|---|---|---|
| LCM vs TCD γ=0, K=4 | **+0.028** | **+0.023** | −0.013 to −0.016 |
| TCD γ=1 vs γ=0, K=4 | **+0.027** | **+0.016** | −0.013 to −0.016 |
| TCD γ=0.5 vs γ=0, K=4 | +0.009 (n.s.) | +0.001 (n.s.) | −0.007 to −0.010 |
| LCM vs TCD γ=0, K=8 | **+0.033** | **+0.046** | −0.014 to −0.016 |
| DDIM η=1 vs η=0, 20 steps (base model, CFG 5) | −0.003 (n.s.) | **−0.069** | +0.006 / −0.003 |

H3 holds for the distilled few-step (LCM-LoRA) samplers, with a small CLIP-T cost, and fails for the
base model with DDIM.

**H2, local version (secondary analysis, `results/cl_h2_local`):** with δ = 0.05 probes and 12 test
schedules within ±0.1 of `[0,1,1,1]`, schedule-level mean effects are predicted well. FaceNet: r = 0.98,
R² = 0.85; CLIP-T: r = 0.95, R² = 0.86; correct sign 11 of 12. Per image it fails, and with the
original δ = 0.25 / far schedules it fails (r = −0.49). This analysis level was chosen after seeing that
run, so report it as secondary.

**Status:** H0 holds · H1 false · H2 holds only locally (±0.1, average effects) · H3 holds for few-step
LCM/TCD, not for DDIM · (e) theory gains: no win; dev-tuned `[0.5,1,1,1]`: small, significant identity
gain on pairs over c (+0.023), = d on pairs at half the calls. This supersedes recommendation 4 below.

## TL;DR (2026-11-30, H1/H2 runs)

1. **TGS works as a fast sampler.** 4 U-Net calls instead of 100 keep ~95% of FastComposer's face
   similarity (0.582 vs 0.612) at a CLIP-T cost (0.193 vs 0.207).
2. **H1 is false.** ε is not affine in g. The response is a smooth but very sharp *switch*: almost
   nothing happens for g ≤ 0.5, most of the change happens between g ≈ 0.75 and 1, and g > 1.25 blows
   up. The linear (Taylor) regime around g = 1 is only about ±0.02 wide.
3. **H2 is false.** A finite-difference / Gaussian response model does not predict what a gain
   schedule does (negative R² on every readout), so theory-calculated gains are not trustworthy.
4. **Method (e) gains:** the pipeline outputs `[0, 1.21, 1, 1]` (K=4) and `[0, 1.33, 1, …, 1]` (K=8),
   but the estimator behind them is valid in only 13% (K=4) / 2% (K=8) of units. In practice they are
   indistinguishable from the default `[0, 1, 1, 1]` (face −0.009, CLIP-T −0.010 vs default).
   **Recommendation: use `[0, 1, 1, 1]` as the TGS default; report (e) as "theory gains ≈ default".**

## Image quality (H2 run, K=4: 180 units = 15 subjects × 4 prompts × 3 seeds; medians)

| sampler | U-Net calls | FaceNet sim ↑ | CLIP-T ↑ |
|---|---|---|---|
| FastComposer (original) | 100 | 0.612 | 0.207 |
| TGS K=4, `[0,1,1,1]` | 4 | 0.582 | 0.193 |
| TGS K=4, `[0,0,1,1]` (identity from step 3) | 4 | ≈0.52 (−0.064) | ≈0.208 (+0.015) |
| TGS K=4, `[0,1.3,1,1]` (theory, w=1) | 4 | ≈0.57 (−0.009) | ≈0.183 (−0.010) |
| TGS K=4, `[0,1.5,1.5,1.5]` | 4 | ≈0.32 (−0.27) | ≈0.14 (−0.05) |
| TGS K=4, `[0,2,2,2]` or higher | 4 | 0 (face destroyed) | — |
| TGS K=8, `[0,1,…,1]` (60 units) | 8 | 0.559 | 0.167 |
| TGS K=4, `[0,0,0,0]` (no identity) | 4 | 0.057 | 0.215 |

Rows with "≈" are base + the median per-unit change. Notes: K=8 is *worse* than K=4 on both metrics
(LCM-LoRA is tuned for few steps). `[0,0,1,1]` is the only schedule that trades identity for text
alignment in a useful direction.

## H1: is ε(x_t, t, e(g)) affine in g?

Metric: `rel_err_line(g) = ||ε(g) − [ε(0) + g(ε(1) − ε(0))]|| / (|g| ||ε(1) − ε(0)||)`; 0 = affine.
1020 states (FastComposer + LCM trajectories), 60 subject×prompt pairs. Medians:

| states | g=0.25 | g=0.5 | g=0.75 | g=1.25 | g=1.5 | g=2 | g=3 |
|---|---|---|---|---|---|---|---|
| FastComposer, t ∈ [600,800) | 0.98 | 0.94 | 0.72 | 0.70 | 1.13 | 1.32 | 1.21 |
| FastComposer, t ∈ [200,400) | 1.00 | 1.01 | 0.98 | 1.09 | 2.25 | 3.23 | 3.41 |
| LCM, t ∈ [400,600) | 1.02 | 1.01 | 0.79 | 0.76 | 1.16 | 1.29 | 1.14 |

- No bucket stays below 0.2 error at any gain. Affine fit R² over g ∈ [0, 1.5] ≈ 0.50.
- Gain on keys only is milder (R² 0.76) but still not affine; gain on values only is similar to both (R² 0.60).
- R3 (one-pass TGS ≡ two-pass CFG) fails: cosine between the two guidance directions is 0.07 (FastComposer states), 0.38 (LCM).
- **Sanity check** (`individual_reports/thinh/h1/diag_fine_grid.py`, `results/cl_h1_diag`): fine grid g ∈ {0.9, 0.95, 0.99,
  0.999, 1, 1.001, 1.01, 1.05, …}. The response is continuous (no bug at g = 1:
  ||ε(0.999) − ε(1)|| = 0.4% of ||D||), but steep: ε covers ~60–80% of the total change between
  g = 0.75 and 1, and its slope at g = 1 is ~4–6× the secant slope. That is a switch, not a dial.

Why (hypothesis): the fused identity token is far from the text token (||e_id − e_txt|| ≈ 34 per token,
the size of a whole CLIP token). Interpolating in embedding space moves the attention logits a lot,
so attention to the subject token turns on over a narrow range of g. The Gaussian model in
`theory/derivations.md` assumes ε is affine in g, which does not hold here.

## H2: does a response model predict gain schedules?

Per unit: run zero / base / ±0.25 single-step perturbations / pairs / 20 test schedules with shared noise.

| readout | additivity R² (pairs) | finite-difference prediction R² (20 test schedules) |
|---|---|---|
| latent projection | −3.3 | −17.8 (near base: −4.8) |
| FaceNet sim | −0.17 | −7.8 (near base: −2.3) |
| CLIP-T | 0.28 | −8.9 (near base: −1.5) |

- ρ estimates (needed for theory gains) are mostly out of [0, 1]: late-anchored valid in 46% of units,
  immediate-response estimator invalid, R2 inversion valid in 13%.
- The theory schedule that "matches FastComposer's identity strength", `[0, 4.22, 4.21, 5.0]`, destroys the face.
- K=8 gives the same conclusions.

## What this means for the report

- Claim TGS as an **empirical** few-step, guidance-free sampler (25× fewer U-Net calls, ~95% of identity),
  not as a theoretically calibrated one.
- Report H1/H2 as negative results with the "switch" explanation above; this is the mechanism that
  explains why large gains fail and why gains cannot be tuned like a CFG scale.
- If the team wants a real strength knob, it has to live in a space where the model is closer to linear,
  e.g. interpolate the cross-attention *outputs* (or attention weights) for the subject token rather than
  its embedding. Not tested.

## Files

- `results/cl_h2_K4`, `cl_h2_K8`: `summary.md`, `gains_e.json`, plots (sample images stay on Engaging).
- `results/cl_h1_full`, `cl_h1_key`, `cl_h1_value`: `summary.md`, plots.
- `results/cl_h1_diag/fine_grid.jsonl`: fine-grid sanity check.
- Cluster job script: `individual_reports/thinh/cluster/job.sbatch` (`sbatch -J NAME --gres=gpu:l40s:1 individual_reports/thinh/cluster/job.sbatch "cmd" ...`).
