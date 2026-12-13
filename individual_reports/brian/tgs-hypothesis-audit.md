# Does TGS improve the baseline?

The proposal's strong success criterion is not met by the completed experiments. No tested TGS schedule matches original FastComposer on both identity and prompt alignment within 8 U-Net evaluations. The narrower claim that token gains can improve the two-person identity score at fixed compute is supported, but usually at a prompt-alignment cost. A small gain over the unguided baseline at K=8 is possible without a detectable CLIP cost; it is still below the guided and original methods.

## Evidence from the full benchmark

The benchmark has 450 one-person and 2,205 two-person cases per configuration at 512×512, with paired seeds and FaceNet/CLIP evaluation. The values below come from [method (f)](learned_gains/README.md) and the [K=8 ablation](../../reports/k8/ablation.md). Quality means omit cases flagged by any method in each comparison, so the K=4 and K=8 rows have slightly different denominators.

| Method | NFE | Single identity / CLIP | Pair identity / CLIP |
|---|---:|---:|---:|
| Original FastComposer (a) | 102 | 0.595 / 0.194 | 0.470 / 0.222 |
| LCM baseline (c), K=4 | 4 | 0.556 / 0.181 | 0.388 / 0.211 |
| LCM + CFG 1.5 (d), K=4 | 8 | 0.576 / 0.188 | 0.407 / 0.213 |
| Learned TGS (f), λ=1, K=4 | 4 | 0.575 / 0.177 | 0.431 / 0.204 |
| LCM baseline (c), K=8 | 8 | 0.532 / 0.187 | 0.384 / 0.211 |
| Hand-set TGS ramp, K=8 | 8 | 0.543 / 0.186 | 0.395 / 0.210 |

The λ=1 learned schedule is 0.023 higher than K=4 CFG on the pair identity metric (paired 95% case-bootstrap interval 0.015–0.032), while pair CLIP is 0.009 lower. On cases where **both** methods generated at least two faces, the pair identity difference is −0.003 (pair-resampled interval −0.013 to 0.006). Its aggregate gain is therefore explained mainly by more images with two detectable faces (94.3% versus 88.3%), not better measured likeness when both faces are present. These are exploratory decompositions; two detected faces do not prove two correct identities. The λ=1 schedule was selected using these same evaluation cases, so the original intervals do not adjust for selection.

At K=8, the hand-set ramp improves identity over K=8 unguided LCM by 0.012 for singles and 0.011 for pairs. The CLIP differences are −0.001 and approximately zero; their intervals include zero. This is a modest equal-compute result, not evidence of equality with original FastComposer or CFG.

The [theory tests](../thinh/method_e/README.md) are more decisive against the proposed mechanism. The real U-Net response to embedding gain is strongly nonlinear over the proposed range; the global affine fit has R² about 0.5. The predicted one-pass TGS direction has cosine only 0.07–0.38 with the two-pass CFG direction. The R2-derived K=4 gains `[0,1.21,1,1]` reduce pair identity by 0.078 versus the LCM baseline. The local approximation can predict average effects for gains close to 1, but it does not justify large extrapolated gains.

## Best next tests

1. **Replicate a preselected schedule on a fresh seed and matched hardware.** Compare K=4 c, d, the hand-tuned `[0.5,1,1,1]` schedule, and the learned λ=1 schedule on all 2,655 cases. Report pair identity, CLIP, the two-face rate, and identity conditional on both methods finding two faces. This tests robustness rather than searching for another favorable schedule. Engaging generation job `31417274` completed all 10,620 images for seed 43; scoring job `31417291` was submitted.
2. **Train on the task being evaluated.** The current four gains were optimized on single-person FFHQ captions, whereas 2,205/2,655 evaluation cases are two-person prompts. Pair-aware training with identity and prompt targets, a held-out subject split, and a prompt-alignment constraint would directly test whether the single-person training mismatch caused the tradeoff. It must then be evaluated on new seeds and subjects without choosing the best λ on the final test set.
3. **If pair-aware training still trades prompt for identity, change the control mechanism.** The original FastComposer paper describes delayed conditioning as a balance between identity and editability; its cross-attention localization targets identity blending. A control on localized cross-attention *outputs* might provide a smoother identity knob than moving the token embedding. FastFace likewise uses attention and guidance changes in distilled personalized diffusion; DICE distills CFG from the full text embedding. These are research leads, not evidence that the current TGS method will meet the proposal's criterion.

Sources: [FastComposer](https://arxiv.org/abs/2305.10431), [FastFace](https://arxiv.org/abs/2505.21144), [DICE](https://arxiv.org/abs/2502.03726).
