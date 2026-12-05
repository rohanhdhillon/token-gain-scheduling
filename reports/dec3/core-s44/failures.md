# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 87.2 [85.8, 88.6] | 1.0 [0.5, 1.4] | 1.0 [0.6, 1.5] | 5.9 [4.9, 6.9] | 4.1 [3.3, 4.9] | 0.6 [0.3, 1.0] | 0.0 [0.0, 0.1] | 0.3 [0.1, 0.5] | 21.1 [20.8, 21.3] | 0.017 | 85 / 178 |
| `d-lcm-k4-cfg1.5-delay1` | 90.7 [89.5, 91.9] | 1.0 [0.6, 1.5] | 1.0 [0.6, 1.4] | 4.0 [3.2, 4.9] | 3.2 [2.5, 4.0] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 19.8 [19.6, 20.0] | 0.016 | 52 / 151 |
| `tgs-lcm-k4-late1.1` | 87.1 [85.8, 88.5] | 1.4 [0.9, 1.9] | 1.3 [0.9, 1.8] | 5.3 [4.4, 6.2] | 4.0 [3.2, 4.9] | 0.6 [0.3, 1.0] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.5] | 21.1 [20.8, 21.3] | 0.020 | 75 / 190 |
| `tgs-lcm-k4-learned_l1` | 91.0 [89.9, 92.2] | 0.6 [0.3, 1.0] | 1.0 [0.6, 1.5] | 5.2 [4.2, 6.1] | 1.6 [1.1, 2.2] | 0.2 [0.0, 0.4] | 0.0 [0.0, 0.0] | 0.3 [0.1, 0.6] | 20.7 [20.5, 21.0] | 0.022 | 78 / 109 |
| `tgs-lcm-k4-learned_l2` | 87.7 [86.3, 89.0] | 1.2 [0.8, 1.7] | 1.2 [0.8, 1.7] | 4.7 [3.8, 5.5] | 4.4 [3.5, 5.3] | 0.7 [0.4, 1.0] | 0.0 [0.0, 0.0] | 0.3 [0.1, 0.5] | 20.6 [20.3, 20.8] | 0.017 | 85 / 166 |
| `tgs-lcm-k4-soft0.5` | 90.9 [89.6, 92.0] | 0.8 [0.5, 1.2] | 0.8 [0.5, 1.2] | 5.3 [4.4, 6.3] | 2.0 [1.4, 2.5] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.3] | 21.2 [21.0, 21.5] | 0.018 | 85 / 111 |
| `tgs-lcm-k4-soft0.5_late1.1` | 91.2 [89.9, 92.4] | 0.6 [0.3, 1.0] | 1.0 [0.6, 1.5] | 4.9 [4.0, 5.9] | 1.9 [1.3, 2.5] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.4] | 21.1 [20.9, 21.4] | 0.020 | 65 / 122 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 94.2 [92.0, 96.2] | 0.2 [0.0, 0.7] | 4.4 [2.7, 6.4] | 0.2 [0.0, 0.7] | 0.9 [0.2, 1.8] | 12.7 [12.3, 13.1] |
| `d-lcm-k4-cfg1.5-delay1` | 94.0 [91.8, 96.2] | 0.7 [0.0, 1.6] | 4.2 [2.4, 6.2] | 0.4 [0.0, 1.1] | 0.7 [0.0, 1.6] | 12.0 [11.6, 12.4] |
| `tgs-lcm-k4-late1.1` | 94.2 [92.0, 96.2] | 0.2 [0.0, 0.7] | 2.9 [1.6, 4.7] | 0.7 [0.0, 1.6] | 2.0 [0.9, 3.3] | 12.6 [12.2, 13.0] |
| `tgs-lcm-k4-learned_l1` | 93.8 [91.3, 95.8] | 0.2 [0.0, 0.7] | 4.7 [2.9, 6.9] | 0.2 [0.0, 0.7] | 1.1 [0.2, 2.2] | 12.2 [11.9, 12.6] |
| `tgs-lcm-k4-learned_l2` | 93.8 [91.6, 95.8] | 0.2 [0.0, 0.7] | 4.4 [2.7, 6.7] | 0.2 [0.0, 0.7] | 1.3 [0.4, 2.4] | 12.5 [12.1, 12.9] |
| `tgs-lcm-k4-soft0.5` | 93.8 [91.6, 96.0] | 0.4 [0.0, 1.1] | 4.9 [2.9, 6.9] | 0.4 [0.0, 1.1] | 0.4 [0.0, 1.1] | 12.4 [12.0, 12.8] |
| `tgs-lcm-k4-soft0.5_late1.1` | 93.1 [90.7, 95.3] | 0.2 [0.0, 0.7] | 4.9 [3.1, 6.9] | 0.4 [0.0, 1.1] | 1.3 [0.4, 2.4] | 12.4 [12.0, 12.7] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | both present | +3.5 [+2.1, +5.1] |
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -1.9 [-3.1, -0.8] |
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other not drawn | -0.9 [-1.6, -0.1] |
| `d-lcm-k4-cfg1.5-delay1` | pair | neither | -0.5 [-0.9, -0.2] |
| `d-lcm-k4-cfg1.5-delay1` | pair | safety-flagged | -0.3 [-0.5, -0.1] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -1.3 [-1.4, -1.1] |
| `tgs-lcm-k4-late1.1` | pair | merged | +0.5 [+0.0, +0.9] |
| `tgs-lcm-k4-learned_l1` | pair | both present | +3.9 [+2.4, +5.4] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other not drawn | -2.4 [-3.3, -1.6] |
| `tgs-lcm-k4-learned_l1` | pair | neither | -0.4 [-0.8, -0.0] |
| `tgs-lcm-k4-learned_l1` | pair | face area | -0.4 [-0.5, -0.2] |
| `tgs-lcm-k4-learned_l2` | pair | one missing: other unrecognizable | -1.2 [-2.4, -0.1] |
| `tgs-lcm-k4-learned_l2` | pair | face area | -0.5 [-0.6, -0.4] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +3.7 [+2.2, +5.3] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -2.1 [-2.9, -1.3] |
| `tgs-lcm-k4-soft0.5` | pair | neither | -0.5 [-0.9, -0.2] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | both present | +4.0 [+2.4, +5.6] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | one missing: other not drawn | -2.2 [-3.0, -1.4] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | neither | -0.5 [-0.8, -0.1] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.7 [-1.0, -0.5] |
| `tgs-lcm-k4-late1.1` | single | unrecognized | -1.6 [-3.1, -0.2] |
| `tgs-lcm-k4-late1.1` | single | safety-flagged | +1.1 [+0.2, +2.0] |
| `tgs-lcm-k4-learned_l1` | single | face area | -0.4 [-0.7, -0.2] |
| `tgs-lcm-k4-learned_l2` | single | face area | -0.2 [-0.3, -0.1] |
| `tgs-lcm-k4-soft0.5` | single | face area | -0.3 [-0.6, -0.0] |
| `tgs-lcm-k4-soft0.5_late1.1` | single | face area | -0.3 [-0.6, -0.1] |

