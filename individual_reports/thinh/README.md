# Thinh: theory (R1–R3), H1, H2, gains for method (e)

See [H1 and H2 results](RESULTS.md) and the [method (e) and H3 report](method_e/README.md).
The code in this folder is a separate harness around the original FastComposer repository and uses PyTorch 2.1.
From the repository root, run `bash individual_reports/thinh/h1/setup_and_run.sh smoke` for the shell setup.
Run summaries and plots are in `results/`.

```
thinh/
  colab_h1_h2.ipynb         <- RUN THIS on Colab (T4): env, weights, tests, H2, H1, results
  theory/
    derivations.md          <- the closed-form analysis (read this first)
    gaussian_model.py       <- every formula, plus discrete samplers on the Gaussian model
    check_theory.py         <- numerical verification + tables  (CPU, ~1 min, needs numpy)
    out/                    <- report.txt, closed_form_schedules.json, theory_figures.png
  h1/
    tgs_fastcomposer.py     <- wrapper around the ORIGINAL FastComposer repo: load, e_null/e_txt/e_id,
                               gain embeddings, FC sampler with state recording, batched LCM sampler with
                               per-step gains (common random numbers), LCM-LoRA merge. Shared by H1 and H2.
    h1_metrics.py           <- affinity metrics
    h1_affinity.py          <- H1 experiment (GPU)
    analyze_h1.py           <- summary.md + plots
    test_h1_offline.py      <- CPU tests (metrics, LoRA merge, LCM sampler == Theorem R2)
    setup_and_run.sh        <- non-Colab alternative (conda env)
  h2/
    h2_response.py          <- H2 experiment (GPU)
    readouts.py             <- FaceNet similarity (FastComposer's protocol) + CLIP-T
    analyze_h2.py           <- estimators, H2 tests, summary.md, plots, gains_e.json for method (e)
    test_h2_offline.py      <- CPU end-to-end test against the Gaussian model
external/fastcomposer/      <- unmodified clone of mit-han-lab/fastcomposer (the notebook clones its own copy)
```

## Status

| Item | Status |
|---|---|
| R1, R1′, R2, R3, Lemma 1 derivations | done, [theory/derivations.md](theory/derivations.md) |
| Numerical check under the SD1.5 schedule | done; all results match |
| H1 code | GPU results and offline checks are summarized in [RESULTS.md](RESULTS.md) |
| H2 code | GPU results are in [RESULTS.md](RESULTS.md). The offline test recovers the Gaussian model at K = 4 and 8 |
| Gains for (e) | produced by `analyze_h2.py` → `gains_e.json` once H2 has run |

## How to run (Colab, T4)

1. Upload `individual_reports/thinh/` to Google Drive as `MyDrive/tinyml_tgs/thinh/`.
2. Open [colab_h1_h2.ipynb](colab_h1_h2.ipynb) in Colab with a T4 runtime, and run the cells top to bottom.
3. Results go to `MyDrive/tinyml_tgs/runs/`. Runs resume after a disconnect.

Run order inside the notebook: env (~3 min) → weights → offline tests → **H2 smoke** → **H2 full** →
**H1 fp32-vs-fp16 smoke** → **H1 full**. H2 goes first because it produces the deliverable (method (e)'s gains).

## What H2 measures (per subject × prompt × seed)

- About 37 K-step LCM-LoRA schedules, all sharing the same noise: `zero`, `ref`, `base` = (0,1,1,1), the finite differences `fd±k`, the pairs `pairk,l`, and ~20 held-out test schedules. The test schedules cover delays, uniform boosts, step-2 boosts, the R2 initialization, the theory's FastComposer-matching gains, and random gains.
- Immediate responses ∂x̂₀⁽ᵏ⁾/∂g_k, giving ρ̂_k and then g₂ = 1/(1−ρ̂₂) for method (e).
- Three readouts: a latent projection, FaceNet similarity (same protocol as FastComposer's evaluation), and CLIP-T. `--fc_reference` adds the original 100-NFE FastComposer image as a target.
- **H2 verdict:** R² of the finite-difference prediction vs the actual result on the test schedules, split into near g0 and far from g0. Also reported: additivity, and the "theory with measured ρ̂" prediction.

## Things the team needs to agree on

1. **Baseline delay.** The FC demo uses `start_merge_step=10` (switch at t=781). FC's own eval script uses `alpha_=0.5` (switch at t=481). The proposal says 11 steps. (Rohan/Joyce)
2. **LCM timesteps** depend on the diffusers version: K=4 is 999/759/499/259 or 999/759/519/279. My code defaults to the first (`--lcm_convention linspace`). Match whatever `pipe.scheduler.timesteps` prints in Rohan's environment. (Rohan)
3. **What should the gains target?** The R2 init recovers the plain identity (g₂≈1.0–1.3). FastComposer's CFG amplifies identity ~5× (theory: gains ≈4–5). H2's `--fc_reference` measures the real gap. (Brian)
4. **ρ₁ cannot be identified from data** (derivations §6). Both ρ estimators assume ρ₁ at t=999. The default is 0; theory gives ≤0.07. `gains_e.json` reports how much this assumption moves g₂.
5. **Interface:** gains are handed over as `gains_e.json` with `{"K", "timesteps", "gains", ...}`. The gain acts on the text-encoder output via `gain_embeds(e_txt, e_id, g)`. Ray's K/V split works inside attention instead.
6. `runwayml/stable-diffusion-v1-5` is gone from the HF hub. The code uses `stable-diffusion-v1-5/stable-diffusion-v1-5`.
