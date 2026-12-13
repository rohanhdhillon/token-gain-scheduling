# December 3 experiments

**Ray Zhang · Token-Gain Scheduling · December 3–4, 2026 (draft; per-case noise, eight steps and second-step
gains are in, four more runs are running or queued)**

Questions from the [plan](../../individual_reports/ray/dec3-plan.md), answered on the full benchmark (2,655 cases per configuration, one
H100, exactly paired with the baselines). Intervals are 95% bootstraps; "people-level" intervals resample the 15
subjects (one-person images) or the 105 subject pairs (two-person images) instead of single prompts, so they hold
for new people, not just new prompts ([cluster_ci.py](../../experiments/cluster_ci.py)).

- **Shared noise inflated TGS's main effect.** Until now every case of a seed started from the same noise image,
  and seed 42's image was unusually bad at drawing two people. With a different noise image for every case (section
  5), plain LCM already gets both people into 89% of pair images. TGS (`soft0.5`) then adds 1.8 points of presence
  and +0.007 two-person identity, not 3.5 points and +0.019.
- **The late gain holds, and with it TGS matches CFG at half the passes.** A gain of 1.1 in the last two steps adds
  about +0.018 one-person and +0.016 two-person identity under either kind of noise. With the half-strength first
  step it matches CFG 1.5's identity and presence with half the U-Net passes. It does not match CFG's prompt
  alignment: CFG raises it, TGS lowers it (−0.013 one-person, −0.007 two-person against CFG).
- **Drawing the noise again when a face is missing is a strong, simple baseline.** Which pair images lose a person
  depends mostly on the noise. In a simulation from two per-case seeds, plain LCM that samples once more when it
  finds fewer than two faces (3.3% of pair images) ties CFG 1.5 on presence and identity at 4.13 U-Net passes on
  average, without TGS's prompt cost. With TGS's two knobs it beats CFG on both (section 9).
- **Brian's learned schedule is the two knobs, found by training.** λ = 1 learned a half-strength first step and a
  late raise. With a noise image per case it beats `soft0.5` by +0.016 one-person and +0.017 two-person identity,
  at most 0.001 lower in prompt alignment (the same as over three shared-noise seeds).
- **The headline stays `soft0.5`, by the rule set in advance.** `soft0.5_late1.1` passed the identity and presence
  checks on fresh seeds but failed the prompt-cost check (−0.008 one-person, 0.005 allowed), a check `soft0.5`
  itself would fail on the same seeds (−0.006).
- **A third knob: the second step.** On seed 42, lowering the second step's gain to 0.9 (with the other two knobs)
  raises two-person identity by +0.049 and presence by 8.2 points over plain LCM, with prompt alignment within
  0.001 of plain LCM's. These cells were seen on the benchmark, so a test on fresh noise was written down before it
  was queued.
- **The timing rule predicted new runs, but may describe one noise image.** Written down before K = 3, 5 and 6 were
  run, 10 of 11 predicted ranges for "second person not drawn" held. Those runs, like the ones the rule was fitted
  on, all started from seed 42's noise image. With a noise image per case, K = 4 reverses the rule: identity from
  the first step leaves the second person out more often than one text-only step (4.9% against 2.6%; the rule has
  2.6% against 9.1%). A test at K = 2, 3, 6 and 8, written down first, is queued.
- **The second-named person needs a stronger first step.** Per-person first-step gains of (0.5, 0.75) narrow the
  gap in who goes missing and add 2.5 points of presence over plain LCM with a noise image per case. A stronger
  (0.5, 1) looked better on seed 42 but is worse than plain LCM with a noise image per case.
- **The knobs carry over to eight steps** (seed 42): two-person identity +0.045, both present 85.9% against 78.8%
  for plain LCM.
- **On one H100 at batch size 1, CFG costs almost no extra time.** Its doubled batch runs in parallel, so TGS's
  advantage over LCM + CFG is half the U-Net compute, not latency. Against original FastComposer, few-step LCM is
  7.4× faster with the LoRA fused into the weights.

## 1. The timing rule, tested before the runs

*Caveat, added December 4:* every run in this section, those the rule was fitted on and those that tested it,
started each case from seed 42's single noise image. With a noise image per case, K = 4 does not follow the rule
(section 5); a per-case test of the rule is queued.

The rule from the [K = 2, 4, 8 runs](../../individual_reports/ray/ray-report.md#when-identity-switches-on): in two-person images, how often
the second person is not drawn at all depends on the timestep at which identity switches on fully, not on the
number of steps. [The predictions](../../individual_reports/ray/switch_predictions.md) for K = 3, 5 and 6 were committed to a file before
any of those runs was submitted.

![Predictions against the runs](switch_check.png)

| Prediction | Observed | |
|---|---|---|
| 11 ranges for "not drawn" (above) | 10 inside | [table](switch_check.md) |
| K = 3 (c) and K = 6 delay2 both switch at t = 679, so agree within 2 points | 4.5% and 4.9% | held |
| K = 5 delay2 (t = 599) draws the other person unrecognizably in more than 10% of images | 10.6% [9.3, 11.9] | held, narrowly (the interval includes 10%) |

K = 6 with the default delay, rerun on the H100, gives 15.1% "not drawn", the same as Rohan's A6000 run. The new
binary runs sit on the curve fitted to the old ones (hollow points):

![When identity switches on, with the new runs](../switch_time.png)

**The miss.** `[0.5, 1, 1, 1, 1, 1]` at K = 6 was predicted at 5–10% and came in at 12.4%. A single half-strength
first step cuts "not drawn" by 46% at K = 4, but by 25% at K = 5 and 18% at K = 6 (40% at K = 3). That step is
shorter at larger K (it ends at t = 759, 799, 839), so the layout it sets is less settled when identity turns
fully on. Two half-strength steps bring "not drawn" to 1.4% (K = 5) and 1.8% (K = 6). At K = 6 they also raise
two-person identity by +0.066 and prompt alignment by +0.012 over plain LCM, at a one-person identity cost of
−0.021 ([K = 5](k5/ablation.md), [K = 6](k6/ablation.md), [K = 3](k3/ablation.md)).

## 2. Two knobs

Ten K = 4 schedules on seed 42 ([tables](knobs/ablation.md), [who is in the picture](knobs/failures.md)), six of
them repeated on seed 43 ([tables](knobs-s43/ablation.md)) and five on seed 44 ([tables](core-s44/ablation.md),
[who is in the picture](core-s44/failures.md)). Figure: seed 42, with 95% case intervals.

![The two knobs](../../poster/fig4_two_knobs.png)

- **The first step decides who is present.** A first-step gain of 0.5 instead of 0 puts both people in 84.9%
  instead of 80.1% of pair images on seed 42 (91.5% against 89.1% on seed 43, 90.9% against 87.2% on seed 44,
  90.7% against 89.0% with a noise image per case) and leaves one-person identity unchanged. The late gain does
  not move presence (−0.1 points over three seeds).
- **The last two steps decide likeness.** A late gain of 1.1 raises identity on both splits. No hand-set
  schedule before it helped one-person images; Brian's learned λ = 2 found the same late raise first.
- **Narrow range.** At 1.2 the late gain stops helping, and at 1.3 it breaks faces (one-person identity 0.059
  below plain LCM's).
- **The value gain seems to carry the late effect** (seed 42 only; small differences). With the key gain alone at
  1.2 in the last two steps, one-person identity does not move (0.561 against 0.561 for `soft0.5`). With the
  value gain alone it rises about as much as with both (0.568 against 0.569).
- **The knobs add.** Over three seeds, two-person identity is +0.019 for the first step alone, +0.015 for the late
  gain alone, and +0.034 for both; both people are present +3.5, −0.1 and +3.7 points more often. With a noise
  image per case: +0.007, +0.016 and +0.023 identity; +1.8, +0.5 and +2.0 points.

Seeds 42, 43 and 44 pooled (about 1,320 one-person and 6,590 two-person cases per schedule; circles), and the
two seeds run with a noise image per case (section 5; about 870 and 4,400 cases; diamonds), people-level
intervals:

![Each schedule against plain LCM, under both kinds of noise](../../poster/fig5_effects.png)

One noise image per seed, seeds 42–44:

| Against | Schedule | One person: identity | prompt | Two people: identity | prompt | Both present (points) |
|---|---|---:|---:|---:|---:|---:|
| plain LCM (4 passes) | CFG 1.5 (8 passes) | +0.014 [+0.003, +0.025] | +0.007 | +0.016 [+0.011, +0.021] | +0.003 | +1.6 [+0.5, +2.8] |
| | `late1.1` `[0, 1, 1.1, 1.1]` | +0.018 [+0.011, +0.025] | −0.002 | +0.015 [+0.011, +0.019] | −0.003 | −0.1 [−0.8, +0.7] |
| | `soft0.5` `[0.5, 1, 1, 1]` (TGS) | +0.002 [−0.004, +0.007] | −0.005 | +0.019 [+0.016, +0.023] | −0.002 | +3.5 [+2.7, +4.4] |
| | `soft0.5_late1.1` `[0.5, 1, 1.1, 1.1]` | +0.017 [+0.009, +0.026] | −0.007 | +0.034 [+0.029, +0.040] | −0.005 | +3.7 [+2.8, +4.6] |
| | learned λ = 1 `[0.53, 0.97, 1.04, 1.11]` | +0.018 [+0.010, +0.027] | −0.006 | +0.035 [+0.030, +0.041] | −0.003 | +4.4 [+3.4, +5.4] |
| | learned λ = 2 `[−0.06, 0.97, 1.09, 1.08]` | +0.020 [+0.016, +0.025] | +0.000 | +0.013 [+0.009, +0.016] | −0.001 | +0.3 [−0.4, +1.1] |
| CFG 1.5 | `soft0.5` | −0.013 [−0.025, −0.002] | −0.012 | +0.004 [−0.003, +0.010] | −0.006 | +2.0 [+0.6, +3.3] |
| | `soft0.5_late1.1` | +0.003 [−0.011, +0.017] | −0.014 | +0.018 [+0.010, +0.027] | −0.008 | +2.1 [+0.5, +3.5] |
| | learned λ = 1 | +0.004 [−0.011, +0.018] | −0.012 | +0.020 [+0.011, +0.028] | −0.007 | +2.8 [+1.3, +4.2] |
| `soft0.5` | `soft0.5_late1.1` | +0.016 [+0.010, +0.022] | −0.002 | +0.015 [+0.011, +0.019] | −0.003 | +0.1 [−0.4, +0.7] |
| | learned λ = 1 | +0.017 [+0.012, +0.023] | −0.000 | +0.016 [+0.012, +0.020] | −0.001 | +0.9 [+0.2, +1.5] |

Prompt-alignment differences are CLIP scores; all of them exclude zero except learned λ = 2's one-person score
against plain LCM and learned λ = 1's one-person score against `soft0.5`. "Both present" is the share of
two-person images in which both people are recognized (τ = 0.260), in percentage points. On these seeds, with
half the U-Net passes, learned λ = 1 and TGS with both knobs match CFG 1.5 on one-person identity and beat it on two-person
identity and on presence, but CFG raises prompt alignment slightly and they lower it by 0.003–0.007. Learned
λ = 2 costs at most 0.001 of prompt alignment and matches CFG's identity on both splits, but not its presence.
Full tables:
[against plain LCM](core-pooled/cluster_ci_vs_c-lcm-k4-cfg1-delay1.md),
[against CFG 1.5](core-pooled/cluster_ci_vs_d-lcm-k4-cfg1.5-delay1.md),
[against `soft0.5`](core-pooled/cluster_ci_vs_tgs-lcm-k4-soft0.5.md).

A noise image per case, seeds 42 and 43:

| Against | Schedule | One person: identity | prompt | Two people: identity | prompt | Both present (points) |
|---|---|---:|---:|---:|---:|---:|
| plain LCM (4 passes) | CFG 1.5 (8 passes) | +0.016 [+0.006, +0.027] | +0.006 | +0.017 [+0.011, +0.022] | +0.002 | +1.8 [+0.8, +2.9] |
| | `late1.1` | +0.018 [+0.010, +0.026] | −0.003 | +0.016 [+0.012, +0.020] | −0.003 | +0.5 [−0.2, +1.2] |
| | `soft0.5` (TGS) | +0.004 [−0.004, +0.012] | −0.005 | +0.007 [+0.004, +0.011] | −0.002 | +1.8 [+0.9, +2.7] |
| | `soft0.5_late1.1` | +0.024 [+0.014, +0.035] | −0.007 | +0.023 [+0.018, +0.029] | −0.005 | +2.0 [+1.0, +3.1] |
| | learned λ = 1 | +0.020 [+0.011, +0.029] | −0.007 | +0.024 [+0.019, +0.029] | −0.003 | +2.7 [+1.5, +3.8] |
| | learned λ = 2 | +0.016 [+0.009, +0.023] | +0.000 | +0.014 [+0.010, +0.018] | −0.001 | +0.5 [−0.3, +1.3] |
| CFG 1.5 | `soft0.5` | −0.013 [−0.024, −0.002] | −0.011 | −0.010 [−0.015, −0.004] | −0.005 | −0.1 [−1.2, +1.0] |
| | `soft0.5_late1.1` | +0.007 [−0.007, +0.021] | −0.013 | +0.007 [−0.001, +0.015] | −0.007 | +0.2 [−1.3, +1.5] |
| | learned λ = 1 | +0.003 [−0.010, +0.016] | −0.012 | +0.007 [−0.001, +0.015] | −0.005 | +0.8 [−0.5, +2.1] |
| `soft0.5` | `soft0.5_late1.1` | +0.019 [+0.014, +0.025] | −0.002 | +0.016 [+0.012, +0.021] | −0.002 | +0.2 [−0.5, +0.9] |
| | learned λ = 1 | +0.016 [+0.010, +0.022] | −0.001 | +0.017 [+0.012, +0.021] | −0.001 | +0.8 [−0.0, +1.7] |

The first step's effect shrinks, because there are fewer lost people for it to bring back (section 5); the late
gain's does not. So TGS alone now trails CFG 1.5 on identity, and TGS with both knobs and learned λ = 1 match
CFG's identity and presence instead of beating them, still 0.012–0.013 (one person) and 0.005–0.007 (two people)
below it in prompt alignment. Full tables:
[against plain LCM](fresh-pooled/cluster_ci_vs_c-lcm-k4-cfg1-delay1.md),
[against CFG 1.5](fresh-pooled/cluster_ci_vs_d-lcm-k4-cfg1.5-delay1.md),
[against `soft0.5`](fresh-pooled/cluster_ci_vs_tgs-lcm-k4-soft0.5.md).

## 3. A search on five subjects, tested on the other ten

[search.py](../../experiments/search.py) tuned four gains on the cases of five dev subjects (150 one-person,
210 two-person), maximizing mean identity with prompt alignment held within 0.005 of plain LCM's, in 69
evaluations. It picked `[0.56, 0.82, 1.12, 1.11]`: the two knobs plus a *lowered* second step.

On the dev cases it looked like a large win (one-person identity 0.615 against 0.559 for plain LCM). Below are
the 300 one-person and 945 two-person cases with none of the dev subjects, on seeds 42 and 43
([tables](search-holdout/ablation.md), [who is in the picture](search-holdout/failures.md),
[against `soft0.5`](search-holdout/cluster_ci_vs_soft0.5.md)):

| Against plain LCM | One person: identity | prompt | Two people: identity | prompt | Both present |
|---|---:|---:|---:|---:|---:|
| searched | +0.006 [−0.002, +0.015] | −0.001 | +0.027 [+0.020, +0.035] | +0.001 | 85.3% |
| `soft0.5` | +0.006 [−0.002, +0.014] | −0.005 | +0.016 [+0.009, +0.024] | −0.004 | 87.0% |
| learned λ = 1 | +0.019 [+0.011, +0.027] | −0.006 | +0.035 [+0.028, +0.043] | −0.005 | 87.8% |
| plain LCM | | | | | 84.1% |

The one-person gain on the dev cases was overfit, but the lowered second step did something real. It removes
TGS's prompt cost on both splits and keeps most of the two-person identity gain. It has the fewest pair images
with a person not drawn at all (1.5%), but more with an unrecognizable second face (8.4% against 7.1% for
`soft0.5`).

**With a noise image per case** (seed 42 only, the same held-out cases; people-level
[against plain LCM](fresh42-holdout/cluster_ci_vs_c-lcm-k4-cfg1-delay1.md),
[against `soft0.5`](fresh42-holdout/cluster_ci_vs_tgs-lcm-k4-soft0.5.md)) the pick does much better on one-person
images: +0.030 [+0.012, +0.045] identity over plain LCM instead of +0.006, and +0.018 [+0.006, +0.030] on two-person
images, with prompt alignment within 0.001 of plain LCM's on both. Against `soft0.5` that is +0.020 and +0.015
identity and +0.004 and +0.003 prompt alignment; both people appear 1.4 points less often, with a wide interval
([−4.7, +1.6]; one seed, 945 pair cases). This is a second look, not the pre-registered test, which the pick
failed. It shows how much the noise can move a result: on the same held-out cases the one-person gain is
+0.006 [−0.002, +0.015] with two shared noise images and +0.030 [+0.012, +0.045] with a noise image per case, and
neither interval allows for the noise image (section 5). Section 8 tests the lowered second step on its own.

## 4. Per-person first-step gains

Two-person prompts only, seed 42 ([who is in the picture](slots/failures.md); identity against `soft0.5` with
people-level intervals in [cluster_ci_vs_soft0.5.md](slots/cluster_ci_vs_soft0.5.md)). Gains are (first-named,
second-named) at the first step, then 1 for both.

| First step | Both present | Not drawn | Missing: 1st / 2nd named | Identity vs `soft0.5` | Prompt vs `soft0.5` |
|---|---:|---:|---:|---:|---:|
| (0, 0): plain LCM | 80.1% | 9.1% | 163 / 252 | −0.022 [−0.031, −0.014] | +0.005 |
| (0.5, 0.5): `soft0.5` | 84.9% | 4.9% | 124 / 189 | | |
| (0.5, 0.75) | 87.8% | 4.6% | 134 / 126 | +0.021 [+0.013, +0.030] | −0.005 |
| (0.5, 1) | 88.8% | 4.9% | 150 / 84 | +0.029 [+0.018, +0.040] | −0.017 |
| (0.25, 0.75) | 86.4% | 5.7% | 141 / 149 | +0.015 [+0.007, +0.023] | −0.005 |
| (0.75, 0.5) | 82.0% | 8.0% | 115 / 260 | −0.014 [−0.024, −0.004] | −0.005 |
| (0, 0.5) | 83.6% | 7.1% | 122 / 220 | −0.006 [−0.013, +0.001] | +0.001 |

With a shared gain, the second-named person goes missing more often than the first (189 against 124 cases). A
stronger first step for the second-named person balances the two (134 / 126 at (0.5, 0.75)) and keeps both people
in 2.9 points more images. Giving the first-named person the stronger gain does the opposite.

**With a noise image per case** (seeds 42 and 43 pooled, [who is in the picture](fresh-pooled/failures.md)),
(0.5, 0.75) still helps, by less: both people in 91.6% of pair images against 90.7% for `soft0.5` and 89.0% for
plain LCM, missing first / second named 161 / 196 against 168 / 221 and 199 / 261. Against `soft0.5` its
two-person identity is +0.007 [+0.003, +0.011] at −0.006 prompt alignment
([people-level](fresh-pooled/cluster_ci_vs_tgs-lcm-k4-soft0.5.md)). With the late gain added, it has the largest
two-person identity gain of any schedule here (+0.030 over plain LCM) and the largest two-person prompt cost
(−0.010). (0.5, 1) reverses (seed 42 with per-case noise, [who is in the picture](fresh42/failures.md)): 84.8% both
present against 88.8% for plain LCM, the first-named person now missing more often (188 / 137), and identity and
prompt alignment 0.026 and 0.022 below plain LCM's.

## 5. One noise image per seed, or one per case

`tgs.run` seeds a CPU generator with the seed for every case ([model.py:92](../../tgs/model.py)), so all 2,655
cases of a run start from the same latent. That keeps comparisons exactly paired, but a "seed" is one draw of
noise shared by the whole benchmark, and that draw matters a lot for two-person layouts. `tgs.run --noise per-case`
(new) derives each case's noise from (seed, case): every configuration still sees the same noise for the same
case, but cases differ, so a run averages over 2,655 noise images instead of one.

| Two-person images | Seed 42 | Seed 43 | Seed 44 | Per case, seed 42 | Per case, seed 43 |
|---|---:|---:|---:|---:|---:|
| Plain LCM: both present / not drawn | 80.1% / 9.1% | 89.1% / 2.7% | 87.2% / 4.1% | 88.8% / 2.6% | 89.2% / 2.6% |
| `soft0.5`: both present / not drawn | 84.9% / 4.9% | 91.5% / 1.0% | 90.9% / 2.0% | 90.5% / 2.3% | 90.9% / 1.7% |
| Plain LCM: identity | 0.390 | 0.443 | 0.435 | 0.445 | 0.444 |

The two per-case runs agree with each other, and seed 42's shared image is the outlier: with it, plain LCM leaves
out the second person 3.5 times as often. That is the failure a half-strength first step fixes, so its effect was
largest there (+4.8 points of presence on seed 42, 2.4 on seed 43, 3.7 on seed 44, 1.8 with per-case noise). The
late gain works on likeness, not layout, and has the same effect under both kinds of noise (section 2). Case and
people-level intervals both treat the noise as fixed, so with shared noise they understate how much a result can
move on new noise; the search's pick shows this most (section 3). With a noise image per case, resampling cases
also resamples their noise images, so the same intervals then cover that variation. Per-case runs should be the
default from here on.

The first-step sweep with per-case noise (seed 42, against plain LCM; intervals in [ablation.md](fresh42/ablation.md),
[who is in the picture](fresh42/failures.md)):

| First-step gain | Both present | Not drawn | One person: identity | prompt | Two people: identity | prompt |
|---|---:|---:|---:|---:|---:|---:|
| 0 (plain LCM) | 88.8% | 2.6% | | | | |
| 0.25 | 89.9% | 2.5% | +0.006 | −0.001 | +0.002 | −0.000 |
| 0.5 (`soft0.5`) | 90.5% | 2.3% | +0.003 | −0.004 | +0.004 | −0.003 |
| 0.75 | 91.7% | 2.0% | +0.019 | −0.020 | +0.014 | −0.012 |
| 1 (no delay) | 88.4% | 4.9% | +0.015 | −0.040 | −0.015 | −0.024 |

On seed 42's image the same sweep lowered "not drawn" all the way to a full first step (9.1%, 7.1%, 4.9%, 3.4%,
2.6%; [delay report](../delay/failures.md)). With a noise image per case it barely moves up to 0.75 (2.6% to 2.0%)
and then doubles: a full first step goes from the best setting to the worst. That contradicts the timing rule of
section 1, which was fitted and tested on seed 42's image only. The rule's peak, a switch at t = 879 or 839, has not
been run with per-case noise yet; that test, with the outcomes that would confirm or refute the rule written down
first, is queued ([plan](../../individual_reports/ray/dec3-plan.md#follow-up-the-timing-rule-with-a-noise-image-per-case-written-december-4-2224-est-before-these-runs)).
The prompt cost rises steeply above 0.5, so 0.5 is still the reasonable first-step gain.

## 6. Speed on one H100

Median of 40 cases per method, batch size 1, everything from text encoding to the safety checker
([evaluation/profile.py](../../evaluation/profile.py), job 31430896):

| Method | U-Net passes | LoRA | Total | Per U-Net call | vs original |
|---|---:|---|---:|---:|---:|
| Original FastComposer (PNDM 50 + CFG 5) | 102 | none | 892 ms | 16.5 ms | 1.0× |
| DPM-Solver++ 20 + CFG 5 | 40 | none | 335 ms | 14.3 ms | 2.7× |
| DPM-Solver++ 10 + CFG 5 | 20 | none | 196 ms | 14.5 ms | 4.6× |
| LCM, K = 4 | 4 | unfused | 184 ms | 33.4 ms | 4.8× |
| LCM, K = 4 | 4 | fused | 120 ms | 17.4 ms | 7.4× |
| LCM + CFG 1.5, K = 4 | 8 | fused | 116 ms | 16.6 ms | 7.7× |
| LCM, K = 8 | 8 | fused | 163 ms | 14.6 ms | 5.5× |

- **Fusing the LoRA matters.** An unfused LoRA doubles each U-Net call's time at batch size 1. TGS changes only
  the conditioning, not the U-Net, so it can use the fused weights; earlier TGS timings (172 ms) were unfused.
- **CFG is almost free in latency here.** At K = 4, CFG's conditional and unconditional passes run as one batch of
  two and take no longer than plain LCM's single pass. On Rohan's A6000 the gap is also small (323 ms against
  301 ms). TGS halves the U-Net compute relative to CFG (1,795 against 3,590 GMACs per image), which matters for
  throughput at larger batches. It does not make a single image faster than LCM + CFG.

## 7. Eight steps

The two knobs at K = 8, seed 42 (shared noise), spread over twice as many steps: `[0.5, 0.5, 1, 1, 1.1, 1.1, 1.1,
1.1]` has two half-strength steps and four raised ones ([tables](k8-knobs/ablation.md),
[who is in the picture](k8-knobs/failures.md), people-level
[against plain LCM](k8-knobs/cluster_ci_vs_c-lcm-k8-cfg1-delay2.md) and
[against CFG 1.5](k8-knobs/cluster_ci_vs_d-lcm-k8-cfg1.5-delay2.md)). Plain 8-step LCM keeps two text-only steps.

| Against plain 8-step LCM | One person: identity | prompt | Two people: identity | prompt | Both present (points) |
|---|---:|---:|---:|---:|---:|
| CFG 1.5 (16 passes) | +0.029 [+0.019, +0.039] | +0.011 | +0.028 [+0.021, +0.036] | +0.006 | +3.4 [+1.7, +5.2] |
| `late1.1` | +0.020 [+0.012, +0.028] | −0.001 | +0.020 [+0.016, +0.025] | −0.002 | +2.1 [+1.0, +3.2] |
| `soft0.5` | +0.011 [−0.003, +0.025] | −0.007 | +0.026 [+0.018, +0.034] | −0.006 | +6.0 [+4.0, +8.2] |
| `soft0.5_late1.1` | +0.029 [+0.016, +0.043] | −0.009 | +0.045 [+0.036, +0.054] | −0.007 | +7.1 [+5.1, +9.2] |

The knobs carry over and add, as at K = 4. Against CFG 1.5 the picture is also the same as at K = 4 on this seed:
TGS with both knobs ties it on one-person identity (+0.001 [−0.013, +0.015]) and leads on two-person identity
(+0.017 [+0.006, +0.026]) and presence (+3.7 points [+1.6, +5.6]). Its prompt cost against CFG is larger (−0.020
one-person and −0.013 two-person, against −0.013 and −0.009 at K = 4), mostly because CFG's own prompt gain grows
with the step count (+0.011 one-person against +0.007 at K = 4). This is seed 42's noise image, where the
first-step knob looked two to three times as strong as with per-case noise (section 5).

## 8. A third knob: the second step

The search's pick lowered the second step to 0.82 (section 3). Five cells test that on seed 42 (shared noise;
[tables](mid/ablation.md), [who is in the picture](mid/failures.md), people-level
[against plain LCM](mid/cluster_ci_vs_c-lcm-k4-cfg1-delay1.md),
[against `soft0.5`](mid/cluster_ci_vs_tgs-lcm-k4-soft0.5.md) and
[against CFG 1.5](mid/cluster_ci_vs_d-lcm-k4-cfg1.5-delay1.md)):

| Gains | One person: identity | prompt | Two people: identity | prompt | Both present | Not drawn |
|---|---:|---:|---:|---:|---:|---:|
| `[0, 1, 1, 1]` plain LCM | | | | | 80.1% | 9.1% |
| `[0.5, 1, 1, 1]` `soft0.5` | +0.007 | −0.004 | +0.023 | −0.005 | 84.9% | 4.9% |
| `[0.5, 1, 1.1, 1.1]` | +0.023 | −0.006 | +0.036 | −0.007 | 84.4% | 5.4% |
| `[0, 0.8, 1, 1]` | −0.018 | +0.012 | +0.014 | +0.012 | 83.5% | 4.2% |
| `[0.5, 0.8, 1, 1]` | −0.009 | +0.006 | +0.035 | +0.007 | 87.7% | 1.8% |
| `[0.5, 0.7, 1.1, 1.1]` | −0.000 | +0.009 | +0.039 | +0.009 | 86.6% | 1.7% |
| `[0.5, 0.8, 1.1, 1.1]` | +0.011 | +0.003 | +0.054 | +0.004 | 88.8% | 1.8% |
| `[0.5, 0.9, 1.1, 1.1]` | +0.017 | −0.000 | +0.049 | −0.001 | 88.3% | 3.3% |
| CFG 1.5 (8 passes) | +0.018 | +0.007 | +0.017 | +0.003 | 80.8% | 10.2% |

Differences are from plain LCM (0.554 and 0.389 identity, 0.181 and 0.210 prompt alignment); people-level intervals
are in the linked tables.

- **A lower second step buys prompt alignment with one-person identity.** Alone (`[0, 0.8, 1, 1]`) it raises
  prompt alignment by 0.012 on both splits and lowers one-person identity by 0.018: the reverse of the late gain.
  On two-person images it also helps both people appear, like the first step.
- **With the other two knobs it is the best cell on seed 42.** `[0.5, 0.9, 1.1, 1.1]` ties CFG 1.5 on one-person
  identity (−0.001 [−0.015, +0.012]), beats it on two-person identity by 0.032 [+0.019, +0.044] and on presence
  by 7.7 points [+5.3, +9.9], and is 0.008 and 0.004 below it in prompt alignment, with half the U-Net passes. Its
  prompt alignment is plain LCM's.
- **Not yet trusted.** This is seed 42's noise image, where losing a person is 3.5 times as common as with per-case
  noise (section 5), and the cell was picked after seeing these results. The test on per-case noise was written
  down before it was queued ([plan](../../individual_reports/ray/dec3-plan.md#follow-up-a-second-step-gain-written-december-4-2217-est-before-any-per-case-run-of-it)):
  `[0.5, 0.9, 1.1, 1.1]` must beat `soft0.5` on identity on both splits, stay within 0.005 of plain LCM's prompt
  alignment, and not lose presence. The search's pick, which is close to it, gained +0.030 one-person identity with
  per-case noise at no prompt cost (section 3), so the test has a fair chance.

## 9. Another idea: draw again when a face is missing

Which pair images lose a person depends mostly on the noise, not on the prompt or the pair. With a noise image per
case, 11.2% of plain LCM's pair images on seed 42 do not show both people; of those cases, only 18% fail again on
seed 43, against 10.8% of all cases. So a second draw usually fixes a failure, and a cheap check can say when to
make one: count the faces (with MTCNN, the detector the evaluation already runs) and sample from a new noise image
if there are fewer than two. No identity is involved.

[reroll.py](../../experiments/reroll.py) simulates this from the two per-case runs: seed 42's image, replaced by
seed 43's when it fails the check. Two-person cases, people-level intervals
([against CFG 1.5](reroll/reroll_vs_cfg.md), [against plain LCM](reroll/reroll_vs_plain.md)):

| Sampler | U-Net passes | Drawn twice | Both present | Identity | Prompt | Against CFG 1.5: both present (points) | identity |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain LCM | 4 | | 88.8% | 0.444 | 0.2072 | −2.7 [−4.2, −1.4] | −0.016 [−0.023, −0.010] |
| plain LCM, again if under two faces | 4.13 | 3.3% | 91.7% | 0.459 | 0.2071 | +0.1 [−1.6, +1.7] | −0.002 [−0.009, +0.006] |
| CFG 1.5 | 8 | | 91.6% | 0.461 | 0.2090 | | |
| CFG 1.5, again if under two faces | 8.29 | 3.7% | 94.5% | 0.476 | 0.2092 | +2.9 [+2.2, +3.7] | +0.015 [+0.011, +0.019] |
| `soft0.5` (TGS) | 4 | | 90.6% | 0.449 | 0.2047 | −1.0 [−2.5, +0.5] | −0.012 [−0.020, −0.004] |
| `soft0.5`, again if under two faces | 4.11 | 2.7% | 93.0% | 0.460 | 0.2049 | +1.5 [−0.1, +3.0] | −0.000 [−0.008, +0.008] |
| `soft0.5_late1.1`, again if under two faces | 4.11 | 2.7% | 93.4% | 0.478 | 0.2025 | +1.8 [+0.0, +3.5] | +0.018 [+0.008, +0.028] |
| learned λ = 1, again if under two faces | 4.10 | 2.5% | 93.6% | 0.478 | 0.2042 | +2.0 [+0.3, +3.6] | +0.017 [+0.007, +0.027] |

- **Drawing again matches CFG at half the passes.** Plain LCM with the face count averages 4.13 passes and ties
  CFG 1.5 on presence and identity. It does not get CFG's prompt gain (−0.002). With the draws swapped (seed 43
  first), the picture is the same: +1.6 points [+0.3, +3.0] presence and −0.004 [−0.011, +0.003] identity against
  CFG.
- **For presence it does more than the first-step gain.** Against plain LCM, drawing again adds 2.9 points at
  0.13 extra passes; TGS's half-strength first step adds 1.8 at none. Both fix lost people, and they add: with both
  knobs and a second draw, TGS beats CFG on identity (+0.018) and presence (+1.8) at 4.11 passes, at TGS's usual
  prompt cost. For the TGS story the redraw is a competitor as much as a complement, and the report should say so.
- **Caveats.** This is a simulation from existing images, but a faithful one: the two seeds give each case
  independent noise images. The face count uses the evaluation's own detector, which may flatter presence a
  little; a different detector at sampling time would be the clean test. Checking with the recognizer instead
  (draw again unless both people are recognized) reaches 98% presence, but grades itself, so it is only an upper
  bound. The images drawn twice take twice as long.

## The headline schedule

The [rule written before these results](../../individual_reports/ray/dec3-plan.md#how-a-new-headline-schedule-would-be-chosen-written-before-any-dec-3-result-was-seen)
keeps `soft0.5` as the headline TGS schedule unless a named candidate passes four checks on data it was not
chosen on. Neither candidate passes, so **`soft0.5` stays the headline.**

`soft0.5_late1.1` on seeds 43 and 44 pooled, people-level intervals
([against `soft0.5`](headline-s43-44/cluster_ci_vs_soft0.5.md), [against plain LCM](headline-s43-44/cluster_ci_vs_plain.md)):

| Check | One person | Two people | |
|---|---:|---:|---|
| 2. Identity above `soft0.5`'s | +0.016 [+0.010, +0.023] | +0.015 [+0.012, +0.020] | passes |
| 3. Prompt alignment within 0.005 of plain LCM's | −0.008 [−0.010, −0.006] | −0.004 [−0.005, −0.003] | **fails** (one person) |
| 4. Both present, against `soft0.5` (not below −1 point) | | +0.3 [−0.4, +0.9] | passes |

- **The failed check is one the headline itself fails.** On the same seeds `soft0.5`'s one-person prompt alignment
  is 0.006 [0.004, 0.008] below plain LCM's, also beyond 0.005; the rule did not hold the incumbent to it. The
  late raise adds 0.002 of prompt cost on one-person images and 0.003 on two-person images, for +0.016 and +0.015
  identity. Rewriting the rule after seeing this would be a choice made on the results, so if the team prefers
  `soft0.5_late1.1`, the report should say so.
- **The search's pick**: fails. On the held-out cases its one-person identity equals `soft0.5`'s (−0.001,
  people-level [−0.012, +0.011]), and both people appear 1.3 points less often ([−3.3, +0.5]). It does beat
  `soft0.5` on two-person identity (+0.011) and prompt alignment (+0.004 and +0.005).
- **Brian's learned λ = 1 was left off the candidate list by oversight.** It was fitted on separate photos, not
  the benchmark, so it would have been a fair candidate. On seeds 43 and 44 it would pass checks 2 and 4 (+0.020
  and +0.014 identity, +0.4 points presence) and fail check 3 the same way (−0.006 one-person). Over three seeds
  and on the search's held-out cases it beats `soft0.5` on identity on both splits, at most 0.001 lower in prompt
  alignment.
  Under the rule as written it cannot become the headline; that is the team's call. With a noise image per case
  it holds up (section 2).
- **With a noise image per case** (seeds 42 and 43; not part of the rule, which named shared-noise seeds) the
  outcome is the same. `soft0.5_late1.1` beats `soft0.5` by +0.019 and +0.016 identity, presence +0.2 points
  [−0.5, +0.9], and again misses the prompt check on one-person images (−0.007 against plain LCM, where `soft0.5`
  is at −0.005). Learned λ = 1: +0.016 and +0.017, +0.8 points, −0.007.

## Still running

One H100 at a time, in this order (about 8 hours in all):

| Job | Run | What it answers |
|---|---|---|
| 31704828 | `orig42`, `orig43`: original FastComposer with per-case noise; `preview`: faces in every step's estimate, all pair cases, per-case noise | the original method next to the per-case runs; at which step a second person is lost |
| 31705747 | `mid-fresh42`, `mid-fresh43`: the five second-step cells, per-case noise | the pre-registered test of `[0.5, 0.9, 1.1, 1.1]` (section 8) |
| 31705748 | `fresh44`: plain LCM, CFG 1.5, `soft0.5`, `soft0.5_late1.1`, learned λ = 1 and `[0.5, 0.9, 1.1, 1.1]`, per-case noise, seed 44 | a third per-case seed |
| 31706421 | `switch-k8`, `switch-k6`, `switch-k3`, `switch-k2`: switches from t = 999 to t = 499, per-case noise, pair cases | whether the timing rule survives without seed 42's noise image (sections 1 and 5) |

## Reproduce

```bash
sbatch -p ou_bcs_high --job-name=tgs-dec3 --dependency=singleton cluster/campaign.sbatch \
  "knobs:4:experiments/schedules/k4_knobs.json:c d:42"
sbatch -p ou_bcs_high --export=ALL,NOISE=per-case cluster/campaign.sbatch \
  "fresh42:4:experiments/schedules/k4_fresh.json:c d:42"
python -m experiments.ablation --scores <eval>/knobs/scores --schedules experiments/schedules/k4_knobs.json \
  --out reports/dec3/knobs
python -m evaluation.failures --faces <eval>/knobs/faces --tau 0.260 --reference c-lcm-k4-cfg1-delay1 \
  --out reports/dec3/knobs
python -m experiments.merge_eval --kind scores --out <eval>/core-pooled/scores \
  --from <eval>/knobs <eval>/knobs-s43 <eval>/core-s44   # and --kind faces; --holdout drops the dev subjects
python -m experiments.cluster_ci --scores <eval>/core-pooled/scores --faces <eval>/core-pooled/faces \
  --reference c-lcm-k4-cfg1-delay1 --configs tgs-lcm-k4-soft0.5 ... \
  --out reports/dec3/core-pooled/cluster_ci_vs_c-lcm-k4-cfg1-delay1.md
python -m experiments.switch_check --reports reports/dec3 --out reports/dec3
python -m experiments.switch_time --reports reports --out reports/switch_time.png
python -m experiments.poster_figures --figures 4 --knobs <eval>/knobs --out poster
python -m experiments.poster_figures --figures 5 --pooled <eval>/core-pooled --fresh <eval>/fresh-pooled --out poster
sbatch -p ou_bcs_high --export=ALL,NOISE=per-case cluster/campaign.sbatch \
  "mid-fresh42:4:experiments/schedules/k4_mid.json::42" "mid-fresh43:4:experiments/schedules/k4_mid.json::43"
sbatch -p ou_bcs_high --export=ALL,NOISE=per-case cluster/campaign.sbatch \
  "switch-k8:8:experiments/schedules/k8_switch_fresh.json:c:42:pairs.jsonl"
python -m experiments.preview run --manifest <data>/full.jsonl --out <eval>/preview --baselines c \
  --schedules experiments/schedules/k4_preview.json --pairs 100000 --seed 42 --noise per-case
python -m experiments.preview report --faces <eval>/preview/faces --out reports/dec3/preview
python -m experiments.reroll --first <eval>/fresh42 --second <eval>/fresh43 --configs c-lcm-k4-cfg1-delay1 ... \
  --reference d-lcm-k4-cfg1.5-delay1 --out reports/dec3/reroll/reroll_vs_cfg.md
```
