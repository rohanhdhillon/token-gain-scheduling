# Switch-timing predictions against the runs

Predictions from [switch_predictions.md](../../individual_reports/ray/switch_predictions.md), written before the runs. Rates are over all two-person cases; intervals are 95% case bootstraps. A prediction is confirmed when the observed rate falls inside its range.

**10 of 11 range predictions confirmed.**

| K | Gains | Full identity from | Predicted not drawn | Observed not drawn | Unrecognizable | Result |
|---:|---|---:|---:|---:|---:|---|
| 3 | 0, 1, 1 | 679 | 3–7% | 4.5% [3.6, 5.4] | 10.8% | inside |
| 3 | 1, 1, 1 | 999 | 1–3% | 1.9% [1.3, 2.5] | 5.3% | inside |
| 3 | 0.5, 1, 1 | 679 | ≤ 4% | 2.7% [2.0, 3.4] | 8.7% | inside |
| 5 | 0, 1, 1, 1, 1 | 799 | 9–15% | 11.6% [10.2, 12.9] | 7.2% | inside |
| 5 | 0, 0, 1, 1, 1 | 599 | 1–5% | 4.7% [3.8, 5.6] | 10.6% | inside |
| 5 | 0.5, 1, 1, 1, 1 | 799 | 4–9% | 8.6% [7.4, 9.8] | 7.3% | inside |
| 5 | 0.5, 0.5, 1, 1, 1 | 599 | ≤ 4% | 1.4% [0.9, 1.9] | 9.3% | inside |
| 6 | 0, 1, 1, 1, 1, 1 | 839 | 12–18% | 15.1% [13.6, 16.5] | 7.8% | inside |
| 6 | 0, 0, 1, 1, 1, 1 | 679 | 3–7% | 4.9% [4.0, 5.7] | 9.9% | inside |
| 6 | 0.5, 1, 1, 1, 1, 1 | 839 | 5–10% | 12.4% [11.0, 13.7] | 6.3% | outside (+2.4 points) |
| 6 | 0.5, 0.5, 1, 1, 1, 1 | 679 | ≤ 4% | 1.8% [1.3, 2.4] | 8.7% | inside |

| Sharper prediction | Observed | Result |
|---|---|---|
| K = 3 (c) and K = 6 delay2 (both switch at t = 679) agree within 2 points on not drawn | 4.5% vs 4.9% (gap 0.4) | confirmed |
| K = 5 delay2 (t = 599) draws the other person unrecognizably in more than 10% of images | 10.6% | confirmed |
