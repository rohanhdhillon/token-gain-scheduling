# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 89.1 [87.9, 90.4] | 0.6 [0.3, 1.0] | 1.5 [1.0, 2.0] | 5.7 [4.8, 6.8] | 2.7 [2.0, 3.4] | 0.3 [0.1, 0.5] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.3] | 20.9 [20.7, 21.1] | 0.017 | 98 / 134 |
| `d-lcm-k4-cfg1.5-delay1` | 90.0 [88.7, 91.2] | 0.5 [0.2, 0.8] | 1.2 [0.8, 1.7] | 5.0 [4.1, 5.9] | 3.1 [2.4, 3.9] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.4] | 19.8 [19.6, 20.0] | 0.019 | 75 / 141 |
| `tgs-lcm-k4-late1.1` | 89.1 [87.8, 90.4] | 0.4 [0.2, 0.7] | 1.6 [1.1, 2.1] | 5.6 [4.7, 6.6] | 2.8 [2.1, 3.5] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] | 0.4 [0.2, 0.7] | 20.8 [20.6, 21.0] | 0.022 | 92 / 138 |
| `tgs-lcm-k4-learned_l1` | 91.8 [90.7, 92.8] | 0.6 [0.3, 1.0] | 0.8 [0.5, 1.2] | 5.3 [4.4, 6.3] | 0.9 [0.5, 1.3] | 0.3 [0.1, 0.5] | 0.0 [0.0, 0.0] | 0.4 [0.1, 0.6] | 20.5 [20.3, 20.7] | 0.019 | 83 / 84 |
| `tgs-lcm-k4-learned_l2` | 89.1 [87.8, 90.3] | 0.5 [0.2, 0.8] | 1.7 [1.2, 2.3] | 5.4 [4.5, 6.4] | 2.7 [2.0, 3.4] | 0.2 [0.0, 0.4] | 0.0 [0.0, 0.0] | 0.4 [0.2, 0.7] | 20.5 [20.3, 20.7] | 0.019 | 91 / 137 |
| `tgs-lcm-k4-soft0.5` | 91.5 [90.3, 92.6] | 0.6 [0.3, 1.0] | 1.2 [0.8, 1.7] | 5.3 [4.4, 6.3] | 1.0 [0.6, 1.4] | 0.2 [0.0, 0.4] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.5] | 20.9 [20.7, 21.1] | 0.016 | 83 / 96 |
| `tgs-lcm-k4-soft0.5_late1.1` | 91.5 [90.3, 92.7] | 0.9 [0.5, 1.3] | 1.3 [0.9, 1.8] | 4.9 [4.1, 5.9] | 0.9 [0.5, 1.3] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.3 [0.1, 0.6] | 20.9 [20.7, 21.1] | 0.019 | 88 / 89 |
| `tgs-lcm-k4-soft0.5_late1.2` | 88.8 [87.5, 90.1] | 0.7 [0.4, 1.0] | 2.4 [1.7, 3.0] | 6.5 [5.5, 7.5] | 0.8 [0.5, 1.1] | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.0] | 0.5 [0.2, 0.8] | 20.8 [20.6, 21.0] | 0.020 | 101 / 126 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 94.0 [91.8, 96.2] | 1.6 [0.4, 2.7] | 2.9 [1.6, 4.4] | 0.0 [0.0, 0.0] | 1.6 [0.4, 2.7] | 12.2 [11.9, 12.6] |
| `d-lcm-k4-cfg1.5-delay1` | 94.9 [92.9, 96.7] | 1.3 [0.4, 2.4] | 1.8 [0.7, 3.1] | 0.0 [0.0, 0.0] | 2.0 [0.9, 3.3] | 11.7 [11.3, 12.1] |
| `tgs-lcm-k4-late1.1` | 93.8 [91.3, 96.0] | 1.8 [0.7, 3.1] | 2.9 [1.3, 4.7] | 0.0 [0.0, 0.0] | 1.6 [0.7, 2.7] | 12.2 [11.8, 12.5] |
| `tgs-lcm-k4-learned_l1` | 94.0 [91.8, 96.2] | 1.3 [0.4, 2.4] | 2.7 [1.3, 4.2] | 0.0 [0.0, 0.0] | 2.0 [0.7, 3.3] | 12.5 [12.2, 12.9] |
| `tgs-lcm-k4-learned_l2` | 93.3 [90.9, 95.6] | 1.3 [0.4, 2.4] | 2.9 [1.6, 4.4] | 0.0 [0.0, 0.0] | 2.4 [1.1, 4.0] | 12.0 [11.7, 12.3] |
| `tgs-lcm-k4-soft0.5` | 93.8 [91.6, 95.8] | 2.9 [1.3, 4.7] | 2.7 [1.3, 4.2] | 0.0 [0.0, 0.0] | 0.7 [0.0, 1.6] | 12.6 [12.3, 13.0] |
| `tgs-lcm-k4-soft0.5_late1.1` | 93.8 [91.6, 95.8] | 2.7 [1.3, 4.2] | 2.7 [1.3, 4.2] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 12.6 [12.2, 12.9] |
| `tgs-lcm-k4-soft0.5_late1.2` | 90.9 [88.2, 93.6] | 3.1 [1.6, 4.7] | 3.1 [1.6, 4.9] | 0.0 [0.0, 0.0] | 2.9 [1.6, 4.4] | 12.6 [12.2, 12.9] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -1.2 [-1.3, -1.1] |
| `tgs-lcm-k4-late1.1` | pair | neither | -0.2 [-0.5, -0.0] |
| `tgs-lcm-k4-late1.1` | pair | safety-flagged | +0.3 [+0.0, +0.5] |
| `tgs-lcm-k4-late1.1` | pair | face area | -0.1 [-0.2, -0.1] |
| `tgs-lcm-k4-learned_l1` | pair | both present | +2.7 [+1.2, +4.1] |
| `tgs-lcm-k4-learned_l1` | pair | duplicated | -0.6 [-1.2, -0.0] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other not drawn | -1.8 [-2.4, -1.2] |
| `tgs-lcm-k4-learned_l1` | pair | face area | -0.4 [-0.6, -0.3] |
| `tgs-lcm-k4-learned_l2` | pair | safety-flagged | +0.3 [+0.1, +0.5] |
| `tgs-lcm-k4-learned_l2` | pair | face area | -0.4 [-0.5, -0.3] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +2.4 [+1.0, +3.9] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -1.7 [-2.4, -1.1] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | both present | +2.4 [+1.0, +3.9] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | one missing: other not drawn | -1.8 [-2.5, -1.2] |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | duplicated | +0.9 [+0.1, +1.6] |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | one missing: other not drawn | -2.0 [-2.7, -1.3] |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | safety-flagged | +0.4 [+0.1, +0.7] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.5 [-0.7, -0.3] |
| `tgs-lcm-k4-late1.1` | single | face area | -0.1 [-0.1, -0.0] |
| `tgs-lcm-k4-learned_l1` | single | face area | +0.3 [+0.1, +0.5] |
| `tgs-lcm-k4-learned_l2` | single | face area | -0.3 [-0.4, -0.2] |
| `tgs-lcm-k4-soft0.5` | single | face area | +0.4 [+0.2, +0.6] |
| `tgs-lcm-k4-soft0.5_late1.1` | single | face area | +0.4 [+0.1, +0.6] |
| `tgs-lcm-k4-soft0.5_late1.2` | single | recognized | -3.1 [-5.8, -0.2] |
| `tgs-lcm-k4-soft0.5_late1.2` | single | duplicated | +1.6 [+0.2, +3.1] |
| `tgs-lcm-k4-soft0.5_late1.2` | single | face area | +0.3 [+0.1, +0.5] |

