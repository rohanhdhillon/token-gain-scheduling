# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 89.2 [87.8, 90.5] | 1.0 [0.6, 1.5] | 0.7 [0.4, 1.1] | 5.9 [4.9, 6.9] | 2.6 [1.9, 3.3] | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.1] | 0.2 [0.0, 0.4] | 20.8 [20.6, 21.0] | 0.019 | 99 / 126 |
| `d-lcm-k4-cfg1.5-delay1` | 90.2 [89.0, 91.5] | 0.7 [0.4, 1.0] | 0.8 [0.5, 1.1] | 4.6 [3.7, 5.5] | 3.2 [2.5, 4.0] | 0.3 [0.1, 0.5] | 0.2 [0.0, 0.4] | 0.0 [0.0, 0.1] | 19.6 [19.4, 19.8] | 0.015 | 79 / 125 |
| `tgs-lcm-k4-late1.1` | 89.1 [87.8, 90.4] | 0.8 [0.5, 1.1] | 1.0 [0.6, 1.4] | 5.6 [4.7, 6.6] | 2.8 [2.1, 3.4] | 0.3 [0.1, 0.6] | 0.1 [0.0, 0.2] | 0.4 [0.1, 0.6] | 20.7 [20.5, 20.9] | 0.020 | 94 / 129 |
| `tgs-lcm-k4-learned_l1` | 92.0 [90.8, 93.2] | 0.8 [0.5, 1.1] | 0.7 [0.4, 1.0] | 4.6 [3.8, 5.5] | 1.5 [1.0, 2.1] | 0.2 [0.0, 0.5] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.1] | 20.5 [20.3, 20.8] | 0.020 | 78 / 90 |
| `tgs-lcm-k4-learned_l2` | 89.2 [87.9, 90.5] | 0.5 [0.2, 0.8] | 1.2 [0.8, 1.6] | 5.9 [4.9, 6.9] | 2.6 [2.0, 3.3] | 0.4 [0.1, 0.6] | 0.1 [0.0, 0.2] | 0.2 [0.0, 0.4] | 20.4 [20.2, 20.6] | 0.022 | 91 / 134 |
| `tgs-lcm-k4-slots0.5_0.75` | 91.8 [90.7, 92.9] | 1.0 [0.6, 1.4] | 0.6 [0.3, 1.0] | 4.8 [3.9, 5.6] | 1.7 [1.2, 2.2] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 21.5 [21.3, 21.8] | 0.017 | 77 / 99 |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 91.8 [90.7, 92.9] | 0.8 [0.5, 1.2] | 0.9 [0.5, 1.3] | 4.1 [3.3, 5.0] | 1.8 [1.3, 2.4] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.1] | 0.4 [0.1, 0.6] | 21.4 [21.2, 21.6] | 0.019 | 80 / 89 |
| `tgs-lcm-k4-soft0.5` | 90.9 [89.6, 92.1] | 1.0 [0.6, 1.5] | 1.0 [0.6, 1.5] | 4.8 [3.9, 5.7] | 1.7 [1.2, 2.3] | 0.3 [0.1, 0.5] | 0.0 [0.0, 0.1] | 0.2 [0.0, 0.5] | 20.9 [20.6, 21.1] | 0.018 | 87 / 102 |
| `tgs-lcm-k4-soft0.5_late1.1` | 90.9 [89.7, 92.1] | 1.0 [0.6, 1.5] | 1.3 [0.8, 1.8] | 4.5 [3.7, 5.4] | 1.8 [1.2, 2.3] | 0.2 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.3 [0.1, 0.5] | 20.8 [20.6, 21.0] | 0.019 | 95 / 94 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 92.4 [90.0, 94.7] | 2.2 [1.1, 3.8] | 2.9 [1.6, 4.7] | 0.2 [0.0, 0.7] | 2.2 [0.9, 3.6] | 13.1 [12.6, 13.6] |
| `d-lcm-k4-cfg1.5-delay1` | 92.9 [90.4, 95.3] | 2.0 [0.9, 3.3] | 1.8 [0.7, 3.1] | 1.3 [0.4, 2.4] | 2.0 [0.9, 3.3] | 12.4 [11.9, 12.8] |
| `tgs-lcm-k4-late1.1` | 91.1 [88.4, 93.6] | 2.4 [1.1, 4.0] | 3.1 [1.8, 4.9] | 0.2 [0.0, 0.7] | 3.1 [1.8, 4.7] | 13.0 [12.5, 13.4] |
| `tgs-lcm-k4-learned_l1` | 94.7 [92.7, 96.7] | 1.6 [0.4, 2.7] | 1.6 [0.4, 2.9] | 0.4 [0.0, 1.1] | 1.8 [0.7, 3.1] | 13.0 [12.6, 13.5] |
| `tgs-lcm-k4-learned_l2` | 93.8 [91.6, 96.0] | 1.3 [0.4, 2.7] | 2.0 [0.9, 3.3] | 0.4 [0.0, 1.1] | 2.4 [1.1, 4.0] | 12.9 [12.4, 13.3] |
| `tgs-lcm-k4-slots0.5_0.75` | 94.2 [92.2, 96.2] | 1.3 [0.4, 2.4] | 2.4 [1.1, 4.0] | 0.9 [0.2, 1.8] | 1.1 [0.2, 2.2] | 13.2 [12.8, 13.7] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 94.2 [92.0, 96.2] | 1.6 [0.4, 2.9] | 1.8 [0.7, 3.1] | 0.4 [0.0, 1.1] | 2.0 [0.9, 3.6] | 13.2 [12.7, 13.6] |
| `tgs-lcm-k4-soft0.5` | 94.2 [92.0, 96.2] | 1.3 [0.4, 2.4] | 2.4 [1.1, 4.0] | 0.9 [0.2, 1.8] | 1.1 [0.2, 2.2] | 13.2 [12.8, 13.7] |
| `tgs-lcm-k4-soft0.5_late1.1` | 94.2 [92.0, 96.2] | 1.6 [0.7, 2.9] | 1.8 [0.7, 3.1] | 0.4 [0.0, 1.1] | 2.0 [0.9, 3.3] | 13.2 [12.7, 13.6] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -1.3 [-2.4, -0.2] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -1.2 [-1.3, -1.1] |
| `tgs-lcm-k4-late1.1` | pair | face area | -0.1 [-0.1, -0.1] |
| `tgs-lcm-k4-learned_l1` | pair | both present | +2.9 [+1.5, +4.3] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other unrecognizable | -1.3 [-2.4, -0.1] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other not drawn | -1.0 [-1.8, -0.4] |
| `tgs-lcm-k4-learned_l1` | pair | face area | -0.2 [-0.4, -0.1] |
| `tgs-lcm-k4-learned_l2` | pair | merged | -0.5 [-1.0, -0.1] |
| `tgs-lcm-k4-learned_l2` | pair | face area | -0.4 [-0.4, -0.3] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | both present | +2.6 [+1.2, +4.1] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | one missing: other not drawn | -0.9 [-1.7, -0.1] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | face area | +0.7 [+0.5, +0.9] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | both present | +2.7 [+1.2, +4.2] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | one missing: other unrecognizable | -1.8 [-3.0, -0.5] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | one missing: other not drawn | -0.8 [-1.6, -0.0] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | neither | -0.3 [-0.6, -0.0] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | face area | +0.6 [+0.4, +0.8] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +1.7 [+0.3, +3.1] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -0.9 [-1.5, -0.2] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | both present | +1.8 [+0.4, +3.2] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | one missing: other unrecognizable | -1.4 [-2.5, -0.3] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | one missing: other not drawn | -0.8 [-1.5, -0.2] |
| `d-lcm-k4-cfg1.5-delay1` | single | no face | +1.1 [+0.2, +2.2] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.7 [-1.0, -0.5] |
| `tgs-lcm-k4-late1.1` | single | face area | -0.1 [-0.2, -0.0] |
| `tgs-lcm-k4-learned_l2` | single | face area | -0.2 [-0.3, -0.1] |

