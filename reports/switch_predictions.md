# Switch-timing predictions, written before the runs

Written Wednesday, December 2, 2026, 23:55 EST, before any of the runs below was submitted.

## The rule being tested

In two-person images, how often the second person is **not drawn at all** depends on the timestep at which
identity switches on fully, not on the number of steps K. Observed so far (shared gains, no guidance):

| Full identity from timestep | Runs | Not drawn | Unrecognizable |
|---|---|---:|---:|
| 999 (from the first step) | K = 2 (c), K = 4 nodelay | 1.6–2.6% | 5–11% |
| 879 | K = 8 delay1 | 20.4% | 7.6% |
| 839 | K = 6 (c), A6000 | 15.1% | 8% |
| 759 | K = 4 (c), K = 8 (c) | 9.1%, 7.9% | 7–8% |
| 639 | K = 8 delay3 | 2.4% | 11.5% |
| 499 | K = 2 delay1, K = 4 delay2 | 4.6–5.4% | 16–24% |

A half-strength first step (gain 0.5 before the switch) roughly halved "not drawn" at K = 4 (9.1% → 4.9%).

## Predictions

K = 3, 5 and 6 have not been run with TGS schedules. Their LCM timesteps are K = 3: 999, 679, 339;
K = 5: 999, 799, 599, 399, 199; K = 6: 999, 839, 679, 499, 339, 179.

| Run | Schedule | Full identity from | Predicted not drawn |
|---|---|---:|---:|
| K = 3 (c) | 0, 1, 1 | 679 | 3–7% |
| K = 3 delay0 | 1, 1, 1 | 999 | 1–3% |
| K = 3 soft0.5 | 0.5, 1, 1 | 679 | ≤ 4% |
| K = 5 (c) | 0, 1, 1, 1, 1 | 799 | 9–15% |
| K = 5 delay2 | 0, 0, 1, 1, 1 | 599 | 1–5% |
| K = 5 soft0.5 | 0.5, 1, 1, 1, 1 | 799 | 4–9% |
| K = 5 soft0.5x2 | 0.5, 0.5, 1, 1, 1 | 599 | ≤ 4% |
| K = 6 (c), H100 | 0, 1, 1, 1, 1, 1 | 839 | 12–18% (replicates 15.1%) |
| K = 6 delay2 | 0, 0, 1, 1, 1, 1 | 679 | 3–7% |
| K = 6 soft0.5 | 0.5, 1, 1, 1, 1, 1 | 839 | 5–10% |
| K = 6 soft0.5x2 | 0.5, 0.5, 1, 1, 1, 1 | 679 | ≤ 4% |

Two sharper predictions follow from the rule:

1. **Same switch, same rate.** K = 3 (c) and K = 6 delay2 both switch at t = 679, so their "not drawn" rates
   should agree within 2 points, as K = 4 and K = 8 did at t = 759.
2. **Later switches trade presence for likeness.** Switches at or below t ≈ 600 (K = 5 delay2) should keep
   "not drawn" low but raise "unrecognizable" above 10%, as at t = 639 and t = 499.

A prediction counts as confirmed if the observed rate falls inside its range. Every outcome will be reported,
including misses.
