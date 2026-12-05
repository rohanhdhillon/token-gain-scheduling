# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2490 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 84.1 [82.6, 85.8] | 0.7 [0.4, 1.1] | 1.1 [0.6, 1.5] | 7.3 [6.1, 8.4] | 5.8 [4.8, 6.9] | 0.5 [0.2, 0.8] | 0.2 [0.0, 0.4] | 0.3 [0.1, 0.6] | 18.0 [17.7, 18.2] | 0.007 | 117 / 165 |
| `d-lcm-k4-cfg1.5-delay1` | 84.7 [83.0, 86.2] | 1.2 [0.7, 1.6] | 1.4 [1.0, 2.0] | 5.7 [4.7, 6.7] | 6.3 [5.3, 7.5] | 0.5 [0.2, 0.8] | 0.0 [0.0, 0.0] | 0.3 [0.1, 0.5] | 17.2 [17.0, 17.5] | 0.012 | 96 / 180 |
| `tgs-lcm-k4-learned_l1` | 87.8 [86.3, 89.2] | 1.0 [0.6, 1.5] | 1.2 [0.7, 1.7] | 6.7 [5.7, 7.9] | 2.3 [1.6, 3.0] | 0.3 [0.1, 0.6] | 0.0 [0.0, 0.0] | 0.7 [0.3, 1.1] | 17.7 [17.4, 17.9] | 0.013 | 109 / 102 |
| `tgs-lcm-k4-learned_l2` | 82.8 [81.1, 84.3] | 0.7 [0.3, 1.1] | 2.2 [1.6, 2.9] | 7.6 [6.4, 8.8] | 5.5 [4.5, 6.5] | 0.4 [0.2, 0.7] | 0.1 [0.0, 0.2] | 0.8 [0.4, 1.2] | 17.8 [17.6, 18.0] | 0.012 | 125 / 177 |
| `tgs-lcm-k4-searched` | 85.3 [83.7, 86.9] | 1.6 [1.1, 2.3] | 1.9 [1.3, 2.5] | 8.4 [7.2, 9.6] | 1.5 [1.0, 2.0] | 0.6 [0.3, 1.0] | 0.0 [0.0, 0.0] | 0.7 [0.3, 1.1] | 16.6 [16.4, 16.8] | 0.015 | 120 / 133 |
| `tgs-lcm-k4-soft0.5` | 87.0 [85.4, 88.4] | 1.0 [0.5, 1.4] | 1.6 [1.1, 2.2] | 7.1 [6.0, 8.3] | 2.6 [2.0, 3.4] | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.0] | 0.3 [0.1, 0.6] | 17.9 [17.7, 18.1] | 0.007 | 108 / 124 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 95.0 [93.3, 96.7] | 0.3 [0.0, 0.8] | 3.7 [2.2, 5.2] | 0.0 [0.0, 0.0] | 1.0 [0.3, 1.8] | 11.5 [11.1, 11.9] |
| `d-lcm-k4-cfg1.5-delay1` | 95.7 [93.8, 97.2] | 0.3 [0.0, 0.8] | 2.7 [1.5, 4.0] | 0.0 [0.0, 0.0] | 1.3 [0.5, 2.3] | 11.0 [10.6, 11.3] |
| `tgs-lcm-k4-learned_l1` | 94.3 [92.3, 96.0] | 1.0 [0.3, 1.8] | 3.3 [2.0, 4.8] | 0.0 [0.0, 0.0] | 1.3 [0.5, 2.3] | 11.7 [11.3, 12.0] |
| `tgs-lcm-k4-learned_l2` | 94.0 [92.0, 95.8] | 0.3 [0.0, 0.8] | 4.0 [2.5, 5.7] | 0.0 [0.0, 0.0] | 1.7 [0.8, 2.7] | 11.3 [10.9, 11.7] |
| `tgs-lcm-k4-searched` | 93.2 [91.0, 95.2] | 0.8 [0.2, 1.7] | 4.8 [3.2, 6.7] | 0.0 [0.0, 0.0] | 1.2 [0.3, 2.2] | 11.0 [10.6, 11.3] |
| `tgs-lcm-k4-soft0.5` | 95.2 [93.5, 96.8] | 1.2 [0.3, 2.2] | 3.2 [1.8, 4.7] | 0.0 [0.0, 0.0] | 0.5 [0.0, 1.2] | 11.7 [11.4, 12.1] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -1.6 [-3.1, -0.2] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -0.7 [-0.8, -0.6] |
| `tgs-lcm-k4-learned_l1` | pair | both present | +3.7 [+1.9, +5.5] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other not drawn | -3.5 [-4.6, -2.5] |
| `tgs-lcm-k4-learned_l1` | pair | face area | -0.3 [-0.5, -0.2] |
| `tgs-lcm-k4-learned_l2` | pair | duplicated | +1.2 [+0.5, +1.9] |
| `tgs-lcm-k4-learned_l2` | pair | safety-flagged | +0.5 [+0.2, +0.8] |
| `tgs-lcm-k4-learned_l2` | pair | face area | -0.2 [-0.3, -0.1] |
| `tgs-lcm-k4-searched` | pair | merged | +0.9 [+0.3, +1.5] |
| `tgs-lcm-k4-searched` | pair | duplicated | +0.8 [+0.1, +1.6] |
| `tgs-lcm-k4-searched` | pair | one missing: other not drawn | -4.3 [-5.4, -3.2] |
| `tgs-lcm-k4-searched` | pair | face area | -1.4 [-1.5, -1.2] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +2.9 [+1.1, +4.8] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -3.2 [-4.3, -2.1] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.5 [-0.7, -0.3] |
| `tgs-lcm-k4-learned_l2` | single | face area | -0.2 [-0.3, -0.1] |
| `tgs-lcm-k4-searched` | single | face area | -0.5 [-0.7, -0.3] |
| `tgs-lcm-k4-soft0.5` | single | face area | +0.3 [+0.1, +0.4] |

