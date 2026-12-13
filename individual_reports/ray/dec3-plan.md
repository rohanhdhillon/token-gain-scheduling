# Experiment plan, December 3–5

Results so far: [dec3/README.md](../../reports/dec3/README.md).

Everyone's part is now in the repository, including Brian's learned gains (method f). Two of his results set
the direction:

- The best learned schedule, `[0.53, 0.97, 1.04, 1.11]` (λ = 1), learned the same half-strength first step that
  the hand-set and dev-tuned schedules found, plus slightly raised gains in the last two steps.
- With λ = 2, `[−0.06, 0.97, 1.09, 1.08]` keeps the binary delay and only raises the last two steps. It improves
  one-person identity by 0.020 over plain LCM with no prompt cost, matching CFG 1.5's one-person identity at
  half the U-Net passes. Every earlier schedule left one-person images unchanged.

## Questions

1. **Two knobs.** Does the first-step gain control whether both people appear, and the late gain how much each
   looks like themselves? If so, combining them should beat CFG 1.5 on both one- and two-person images at half
   the cost. Which of the key and value gains carries the late effect?
2. **A predictive timing rule.** The rule found so far ("what matters is the timestep at which identity switches
   on") was fitted to existing runs. Predictions for K = 3, 5 and 6 are written down in
   [switch_predictions.md](switch_predictions.md) before those runs.
3. **Tuning on the task.** Brian's gains were trained on one-person photos; 83% of the benchmark is two-person
   prompts. A gradient-free search tunes four gains on five dev subjects with a rule fixed in advance, then is
   tested on cases with none of those subjects.
4. **Pair-aware gains.** The second-named person goes missing more often than the first (252 vs 163 cases with
   plain LCM). Giving each person their own first-step gain may remove that bias.
5. **Robustness.** Do the main differences hold on fresh seeds (43, and 44 for the core schedules)?
6. **Cost on one GPU.** Profile every baseline, LCM-LoRA fused and unfused, on the H100.

## Jobs (ou_bcs_high, one H100 at a time, chained)

| Job | Stages | Est. time |
|---|---|---:|
| 1 | `knobs`: 10 schedules + (c), (d) at K = 4, seed 42 | 3 h |
| 2 | `profile`; `k6`, `k3`, `k5`: the timing predictions | 3 h |
| 3 | `search-smoke`, `search` (70 schedules on dev cases), `search-eval` (full benchmark, seeds 42 and 43) | 2.5 h |
| 4 | `knobs-s43`: 6 schedules + (c), (d), seed 43; `slots`: per-person first-step gains, two-person prompts | 3 h |
| 5 | `core-s44`: core schedules on seed 44 | 1.5 h (done) |
| 6 | `k8-knobs`: the two knobs at K = 8 | 1.5 h |
| 7 | `fresh42`: core schedules, the search's pick and per-person gains with a different noise image per case | 2 h |
| 8 | `mid`: second-step gains 0.7–0.9 | 1 h |
| 9 | `fresh42b`: first-step gains 0.25, 0.75, 1 and per-person + late gains, per-case noise; `fresh43`: core schedules, per-case noise, seed 43 | 2.5 h |
| 10, after 6 ends | original FastComposer with per-case noise, seeds 42 and 43; `preview`: faces in every step's estimate | 3 h |
| 11 | `mid-fresh42`, `mid-fresh43`: the five second-step cells, per-case noise (the follow-up test below) | 2 h |
| 12 | `fresh44`: plain LCM, CFG 1.5 and four schedules, per-case noise, seed 44 | 1.3 h |

Code: [campaign.sbatch](../../cluster/campaign.sbatch) chains stages; [search.py](../../experiments/search.py) is the
search; per-person gains are `"per_subject": true` in a schedule file. Schedules are in
[experiments/schedules](../../experiments/schedules).

## Ideas held for later

- A gain on the cross-attention outputs instead of the token embedding (Thinh's and Brian's suggestion): a
  smoother identity control, and a second chance at replacing CFG with a gain above 1.
- A second identity metric (ArcFace, which Brian already uses for training) to show the results do not depend on
  FaceNet. Needs a weights download, so it waits for approval.
- Intervals that resample subjects or subject pairs instead of prompts, for the headline claims.

## How a new headline schedule would be chosen (written before any Dec 3 result was seen)

Written Thursday, December 3, 2026, 16:02 EST. The Dec 3 jobs had run on the cluster, but none of their
outputs had been fetched or looked at.

The knobs grid is scored on the full benchmark, so picking its best cell there would choose on the test set.
`soft0.5` stays the headline TGS schedule unless a candidate passes all of these:

1. **Chosen without the benchmark.** The candidate is either the search's pick (made on the five dev subjects
   by the rule in [search.py](../../experiments/search.py)) or a knobs cell named here in advance:
   `soft0.5_late1.1` (the smallest late raise on top of TGS).
2. **Better identity on both splits, on data it was not chosen on.** For `soft0.5_late1.1`, seeds 43 and 44
   pooled (seed 42 is where the grid is first seen); for the search's pick, the cases with none of the dev
   subjects, seeds 42 and 43 pooled. Its identity beats `soft0.5`'s on one-person and two-person images, with
   people-level 95% intervals above zero ([cluster_ci.py](../../experiments/cluster_ci.py)).
3. **No real prompt cost.** Its prompt alignment is within 0.005 of plain LCM's on both splits, the search's
   own tolerance.
4. **No loss of presence.** Both people appear at least as often as with `soft0.5` (interval of the
   difference not below −1 point).

If both pass, the simpler `soft0.5_late1.1` becomes the headline. If neither passes, the results are still reported as
what each knob does, and `soft0.5` stays the headline.

### Outcome (added after seed 44, December 3, 23:30 EST)

The rule above is unchanged. Neither candidate passed, so `soft0.5` stays the headline
([details](../../reports/dec3/README.md#the-headline-schedule)). `soft0.5_late1.1` passed checks 2 and 4 on seeds 43 and 44 and
failed check 3 (one-person prompt alignment −0.008 against plain LCM); `soft0.5` itself is at −0.006 there. The
search's pick failed checks 2 and 4 on its held-out cases.

## Follow-up: a second-step gain (written December 4, 22:17 EST, before any per-case run of it)

The `mid` cells (second-step gains 0.7–0.9, [k4_mid.json](../../experiments/schedules/k4_mid.json)) ran on shared
seed 42 only. There, a second-step gain below 1 raised both prompt alignment and how often both people appear, a
third knob this plan did not anticipate. They were seen on the benchmark, so none can pass check 1 and `soft0.5`
stays the headline whatever happens. The question is only whether the effect survives fresh noise.

- **Pick, on seed 42 (shared noise).** Checks 2–4 above applied to the five `mid` cells on seed 42, people-level
  intervals ([tables](../../reports/dec3/mid/cluster_ci_vs_tgs-lcm-k4-soft0.5.md)). Only `soft0.5_mid0.9_late1.1`
  (`[0.5, 0.9, 1.1, 1.1]`) passes all three: identity above `soft0.5` by +0.010 [+0.000, +0.021] (one person) and
  +0.026 [+0.019, +0.033] (two people); prompt alignment −0.000 and −0.001 against plain LCM; both people present
  +3.6 points [+2.3, +4.9] against `soft0.5`. `soft0.5_mid0.8_late1.1` has the largest two-person gain but fails
  the one-person identity check (+0.004 [−0.010, +0.018]).
- **Test.** Checks 2–4 again on per-case noise, seeds 42 and 43 pooled: a different noise image for every case and
  seed, none used for the pick. The prompts and subjects are the same as in the pick, so this tests the noise,
  not the cases.
- **Reported, not tested.** The other four cells on the same per-case seeds; seed 44 with per-case noise (plain
  LCM, CFG 1.5, `soft0.5`, `soft0.5_late1.1`, `learned_l1` and the candidate) as a third seed; differences from
  CFG 1.5.

## Follow-up: the timing rule with a noise image per case (written December 4, 22:24 EST, before these runs)

Every run behind the [timing rule](ray-report.md#when-identity-switches-on) and its
[predictions](switch_predictions.md) started each case from seed 42's single noise image. With a noise image per
case (seed 42), K = 4 already disagrees with the rule: plain LCM (switch at t = 759) leaves the second person out of
2.6% of pair images and identity from the first step (t = 999) out of 4.9%, where the rule has 9.1% and 2.6%. So
the rule's shape may belong to that noise image. Two-person cases, per-case noise, seed 42:

| Run | Switch at | Seed 42's image |
|---|---:|---:|
| K = 2 (c) / delay1 | 999 / 499 | 1.6% / 5.4% |
| K = 3 delay0 / (c) | 999 / 679 | 1.9% / 4.5% |
| K = 6 (c) / delay2 | 839 / 679 | 15.1% / 4.9% |
| K = 8 delay1 / (c) / delay3 | 879 / 759 / 639 | 20.4% / 7.9% / 2.4% |

- **The peak survives** if K = 8 delay1 (t = 879) and K = 6 (c) (t = 839) both leave the second person out at least
  1.5 times as often as K = 4 (c) does with per-case noise (2.6%), so above 3.9%. On seed 42's image the ratios were
  2.2 and 1.7.
- **Same switch, same rate** survives if K = 8 (c) is within 2 points of K = 4 (c) (both t = 759) and K = 3 (c)
  within 2 points of K = 6 delay2 (both t = 679).
- **Identity from the first step is best** survives if K = 2 (c) and K = 3 delay0 have the lowest rates of their K.
  At K = 4 it already failed.
