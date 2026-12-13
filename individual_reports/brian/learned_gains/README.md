# K = 4 learned token-gain experiment

This report covers proposal method (f), TGS-K with one shared gain per denoising step. FastComposer and LCM-LoRA remained frozen. We trained all four scalar gains with the real differentiable ArcFace identity and CLIP prompt losses on single-person FFHQ image/caption examples at 512 × 512. We ran 1,000 accepted optimizer updates for each λ in {0.5, 1, 2} on an Engaging L40S GPU. The all-four-gain jobs were 31387834, 31387836, and 31387837, respectively; each took about six minutes of GPU training after startup. [Training and rerun instructions](../../../tgs/TRAINING.md) explain the data, weights, paths, and commands.

We generated and scored all 2,655 evaluation cases for each schedule: 450 single-person and 2,205 two-person prompts using 15 evaluation references. Each schedule uses four U-Net predictions per image. The comparison CFG 1.5 baseline uses the same four denoising steps but two predictions per step (8 NFE). The table below uses 2,588 common unflagged cases across the five methods (427 single, 2,161 pair); 67 cases were flagged by at least one method. Higher scores are better. Identity is FaceNet similarity; prompt alignment is CLIP image–text cosine similarity. These are not percentages.

| Method | NFE | Single identity | Single CLIP | Pair identity | Pair CLIP | Pair faces found |
|---|---:|---:|---:|---:|---:|---:|
| Unguided LCM (c) | 4 | 0.556 | 0.181 | 0.388 | 0.211 | 89.3% |
| CFG 1.5 (d) | 8 | 0.576 | 0.188 | 0.407 | 0.213 | 88.3% |
| Learned, λ = 0.5 | 4 | 0.541 | 0.166 | 0.190 | 0.181 | 53.6% |
| Learned, λ = 1 | 4 | 0.575 | 0.177 | **0.431** | 0.204 | **94.3%** |
| Learned, λ = 2 | 4 | 0.576 | 0.181 | 0.403 | 0.210 | 90.0% |

The λ = 1 schedule improved two-person identity versus CFG 1.5 by **0.023** (paired 95% case-bootstrap CI **0.015 to 0.032**) at half the NFE, while prompt alignment decreased by **0.009** (CI **−0.010 to −0.007**). Single-person identity was effectively the same as CFG (difference −0.002, CI −0.011 to 0.008), but single-person CLIP alignment was lower by 0.011. The λ = 0.5 schedule performed poorly, particularly on pairs. The tested gain schedules therefore show an identity–alignment tradeoff, not a uniform quality improvement.

### What drives the two-person gain

The two-person identity metric assigns zero when either person has no matched face. On the 2,161 common unflagged pair cases, the detector found at least two faces in 94.3% of learned λ = 1 images versus 88.3% of CFG images: a 6.0 percentage-point difference (95% bootstrap CI, resampling the 105 subject pairs, 4.6 to 7.4 points). There were 199 cases with two faces only in the learned image and 70 with two faces only in the CFG image. Among the 1,838 cases where both methods produced at least two faces, the FaceNet identity difference was −0.003 (pair-resampled CI −0.013 to 0.006), providing no evidence that the learned schedule improved likeness conditional on both faces being present. Detecting two faces does not itself prove that they are the correct two identities. This breakdown is exploratory; the original +0.023 paired identity difference also remains positive when resampling by subject pair (CI 0.011 to 0.035).

## Learned schedules

Starting gains were `[0, 1.21, 1, 1]`; all four values were optimized. Exact values are in [`schedules.json`](schedules.json).

| λ | g1 | g2 | g3 | g4 |
|---:|---:|---:|---:|---:|
| 0.5 | −0.409 | 1.420 | 1.168 | 1.025 |
| 1 | 0.531 | 0.975 | 1.041 | 1.108 |
| 2 | −0.055 | 0.970 | 1.088 | 1.076 |

## Files and limits

- [`ablation.md`](ablation.md): full quality tables, 95% bootstrap intervals, and paired differences from baselines c and d.
- [`summary.csv`](summary.csv), [`paired.csv`](paired.csv): machine-readable aggregates.
- [`identity_vs_alignment.png`](identity_vs_alignment.png): identity–alignment plot.
- [`schedules.json`](schedules.json): exact schedules accepted by `tgs.run`.
- [`raw/eval-scores`](raw/eval-scores): all 2,655 per-image FaceNet and CLIP scores for each of the five compared methods.
- [`raw/31387834`](raw/31387834), [`raw/31387836`](raw/31387836), [`raw/31387837`](raw/31387837): 1,000-update training logs, run metadata, exact exported gains, and small optimizer checkpoints for λ = 0.5, 1, and 2.

The 1,000 training examples per λ came from FFHQ, with ArcFace screening against the 15 evaluation faces because the archive has no identity labels. That does not establish strict identity-disjointness. The published FastComposer checkpoint had already been trained on FFHQ by its authors. The λ = 1 result was selected from a sweep evaluated on these same cases; the intervals are descriptive and are not adjusted for selection. Generation hardware differed between the existing baseline images and these learned images, though the evaluation cases, seeds, and scoring protocol matched. Learned K = 2, K = 8, and learned separate key/value (TGS-2K) ablations were not run; other team reports cover nonlearned schedules at those settings.

The raw score files reproduce all 10 rows of `summary.csv` through `python -m experiments.ablation`; this was checked after copying from Engaging. Generated image files and large pretrained model artifacts remain on Engaging scratch or at their linked official sources.
