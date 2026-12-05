# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 88.8 [87.5, 90.1] | 1.0 [0.6, 1.5] | 1.0 [0.6, 1.5] | 6.0 [5.0, 7.0] | 2.6 [2.0, 3.3] | 0.3 [0.1, 0.6] | 0.2 [0.0, 0.4] | 0.0 [0.0, 0.1] | 20.7 [20.5, 21.0] | 0.020 | 100 / 135 |
| `d-lcm-k4-cfg1.5-delay1` | 91.5 [90.2, 92.6] | 0.7 [0.4, 1.0] | 1.2 [0.7, 1.6] | 3.2 [2.4, 3.9] | 3.1 [2.4, 3.9] | 0.0 [0.0, 0.1] | 0.2 [0.0, 0.5] | 0.1 [0.0, 0.2] | 19.6 [19.4, 19.8] | 0.015 | 66 / 114 |
| `tgs-lcm-k4-late1.1` | 89.7 [88.4, 90.9] | 0.8 [0.4, 1.2] | 1.0 [0.6, 1.4] | 5.2 [4.3, 6.2] | 2.9 [2.2, 3.5] | 0.2 [0.0, 0.5] | 0.2 [0.0, 0.4] | 0.1 [0.0, 0.2] | 20.7 [20.4, 20.9] | 0.023 | 92 / 125 |
| `tgs-lcm-k4-learned_l1` | 91.2 [89.9, 92.2] | 0.5 [0.2, 0.8] | 0.9 [0.5, 1.3] | 4.9 [4.0, 5.8] | 2.2 [1.6, 2.9] | 0.2 [0.0, 0.4] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.5] | 20.4 [20.2, 20.6] | 0.024 | 79 / 107 |
| `tgs-lcm-k4-learned_l2` | 89.6 [88.3, 90.8] | 0.7 [0.4, 1.1] | 1.4 [0.9, 1.9] | 5.1 [4.2, 6.0] | 2.7 [2.1, 3.4] | 0.1 [0.0, 0.3] | 0.2 [0.0, 0.4] | 0.2 [0.0, 0.4] | 20.4 [20.2, 20.6] | 0.022 | 92 / 126 |
| `tgs-lcm-k4-nodelay` | 88.4 [87.1, 89.7] | 1.1 [0.7, 1.5] | 0.5 [0.3, 0.9] | 4.7 [3.9, 5.6] | 4.9 [4.1, 5.9] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.3] | 25.7 [25.4, 26.1] | 0.012 | 89 / 160 |
| `tgs-lcm-k4-searched` | 90.1 [88.8, 91.3] | 1.1 [0.7, 1.6] | 1.3 [0.9, 1.7] | 5.5 [4.6, 6.5] | 1.5 [1.0, 2.0] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.0] | 0.4 [0.1, 0.6] | 19.2 [19.0, 19.4] | 0.023 | 91 / 117 |
| `tgs-lcm-k4-slots0.5_0.75` | 91.3 [90.1, 92.4] | 0.6 [0.3, 1.0] | 0.5 [0.2, 0.7] | 5.0 [4.1, 5.9] | 2.2 [1.5, 2.8] | 0.3 [0.1, 0.5] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 21.5 [21.3, 21.8] | 0.018 | 84 / 97 |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 91.1 [90.0, 92.2] | 0.8 [0.5, 1.1] | 0.9 [0.5, 1.3] | 4.7 [3.9, 5.5] | 2.1 [1.5, 2.7] | 0.2 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 21.4 [21.2, 21.7] | 0.019 | 92 / 95 |
| `tgs-lcm-k4-slots0.5_1` | 84.8 [83.3, 86.3] | 1.7 [1.2, 2.3] | 0.8 [0.5, 1.2] | 5.8 [4.8, 6.8] | 6.4 [5.5, 7.5] | 0.4 [0.1, 0.6] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 25.1 [24.8, 25.5] | 0.015 | 188 / 137 |
| `tgs-lcm-k4-soft0.25` | 89.9 [88.6, 91.1] | 0.6 [0.3, 0.9] | 1.1 [0.7, 1.6] | 5.6 [4.7, 6.6] | 2.5 [1.9, 3.2] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.2] | 0.0 [0.0, 0.1] | 20.7 [20.4, 20.9] | 0.021 | 88 / 129 |
| `tgs-lcm-k4-soft0.5` | 90.5 [89.3, 91.7] | 0.5 [0.2, 0.8] | 0.9 [0.5, 1.3] | 5.4 [4.4, 6.3] | 2.3 [1.7, 2.9] | 0.3 [0.1, 0.5] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.2] | 20.7 [20.5, 20.9] | 0.021 | 81 / 119 |
| `tgs-lcm-k4-soft0.5_late1.1` | 90.8 [89.7, 92.0] | 0.4 [0.2, 0.7] | 1.0 [0.6, 1.5] | 5.0 [4.2, 5.9] | 2.3 [1.7, 2.9] | 0.2 [0.0, 0.4] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.3] | 20.6 [20.3, 20.8] | 0.023 | 75 / 118 |
| `tgs-lcm-k4-soft0.75` | 91.7 [90.5, 92.8] | 0.6 [0.3, 1.0] | 0.5 [0.2, 0.8] | 4.9 [4.0, 5.8] | 2.0 [1.5, 2.6] | 0.1 [0.0, 0.3] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.2] | 21.8 [21.5, 22.0] | 0.015 | 90 / 87 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 91.3 [88.7, 94.0] | 3.1 [1.6, 4.9] | 3.1 [1.6, 4.7] | 0.4 [0.0, 1.1] | 2.0 [0.7, 3.3] | 13.3 [12.9, 13.8] |
| `d-lcm-k4-cfg1.5-delay1` | 93.8 [91.6, 95.8] | 1.1 [0.2, 2.2] | 2.7 [1.3, 4.4] | 0.4 [0.0, 1.1] | 2.0 [0.9, 3.3] | 12.6 [12.2, 13.0] |
| `tgs-lcm-k4-late1.1` | 91.3 [88.7, 94.0] | 2.9 [1.6, 4.4] | 3.3 [1.8, 5.1] | 0.7 [0.0, 1.6] | 1.8 [0.7, 3.1] | 13.3 [12.8, 13.7] |
| `tgs-lcm-k4-learned_l1` | 90.2 [87.3, 92.9] | 2.7 [1.3, 4.2] | 4.7 [2.9, 6.7] | 0.2 [0.0, 0.7] | 2.2 [0.9, 3.6] | 13.1 [12.7, 13.5] |
| `tgs-lcm-k4-learned_l2` | 92.9 [90.4, 95.1] | 2.0 [0.9, 3.3] | 3.3 [1.8, 5.1] | 0.4 [0.0, 1.1] | 1.3 [0.4, 2.4] | 13.0 [12.6, 13.5] |
| `tgs-lcm-k4-nodelay` | 94.7 [92.7, 96.4] | 3.1 [1.6, 4.9] | 1.8 [0.7, 3.1] | 0.0 [0.0, 0.0] | 0.4 [0.0, 1.1] | 17.4 [16.8, 18.0] |
| `tgs-lcm-k4-searched` | 91.3 [88.7, 93.8] | 3.1 [1.6, 4.9] | 3.8 [2.0, 5.6] | 0.0 [0.0, 0.0] | 1.8 [0.7, 3.1] | 12.3 [11.8, 12.6] |
| `tgs-lcm-k4-slots0.5_0.75` | 91.3 [88.7, 93.8] | 2.4 [1.1, 4.0] | 4.2 [2.4, 6.2] | 0.2 [0.0, 0.7] | 1.8 [0.7, 3.1] | 13.3 [12.8, 13.7] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 91.8 [89.3, 94.2] | 3.3 [1.8, 5.1] | 2.4 [1.1, 4.0] | 0.2 [0.0, 0.7] | 2.2 [1.1, 3.8] | 13.2 [12.8, 13.6] |
| `tgs-lcm-k4-slots0.5_1` | 91.3 [88.7, 93.8] | 2.4 [1.1, 4.0] | 4.2 [2.4, 6.2] | 0.2 [0.0, 0.7] | 1.8 [0.7, 3.1] | 13.3 [12.8, 13.7] |
| `tgs-lcm-k4-soft0.25` | 91.8 [89.1, 94.2] | 2.7 [1.3, 4.2] | 3.1 [1.6, 4.9] | 0.4 [0.0, 1.1] | 2.0 [0.9, 3.3] | 13.2 [12.8, 13.7] |
| `tgs-lcm-k4-soft0.5` | 91.3 [88.4, 93.8] | 2.4 [1.1, 4.0] | 4.2 [2.4, 6.2] | 0.2 [0.0, 0.7] | 1.8 [0.7, 3.1] | 13.3 [12.8, 13.7] |
| `tgs-lcm-k4-soft0.5_late1.1` | 91.8 [89.1, 94.2] | 3.3 [1.8, 4.9] | 2.4 [1.1, 4.0] | 0.2 [0.0, 0.7] | 2.2 [0.9, 3.8] | 13.2 [12.8, 13.6] |
| `tgs-lcm-k4-soft0.75` | 94.2 [92.2, 96.2] | 1.8 [0.7, 3.1] | 2.7 [1.3, 4.2] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 14.2 [13.7, 14.6] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | both present | +2.7 [+1.3, +4.1] |
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -2.8 [-3.9, -1.8] |
| `d-lcm-k4-cfg1.5-delay1` | pair | neither | -0.3 [-0.5, -0.0] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -1.1 [-1.2, -1.0] |
| `tgs-lcm-k4-late1.1` | pair | face area | -0.1 [-0.1, -0.0] |
| `tgs-lcm-k4-learned_l1` | pair | both present | +2.4 [+1.0, +3.8] |
| `tgs-lcm-k4-learned_l1` | pair | merged | -0.6 [-1.1, -0.1] |
| `tgs-lcm-k4-learned_l1` | pair | no face | -0.2 [-0.4, -0.0] |
| `tgs-lcm-k4-learned_l1` | pair | face area | -0.3 [-0.5, -0.2] |
| `tgs-lcm-k4-learned_l2` | pair | face area | -0.4 [-0.4, -0.3] |
| `tgs-lcm-k4-nodelay` | pair | one missing: other unrecognizable | -1.3 [-2.4, -0.1] |
| `tgs-lcm-k4-nodelay` | pair | one missing: other not drawn | +2.3 [+1.2, +3.4] |
| `tgs-lcm-k4-nodelay` | pair | neither | -0.3 [-0.5, -0.0] |
| `tgs-lcm-k4-nodelay` | pair | face area | +5.0 [+4.7, +5.3] |
| `tgs-lcm-k4-searched` | pair | one missing: other not drawn | -1.1 [-1.8, -0.5] |
| `tgs-lcm-k4-searched` | pair | no face | -0.2 [-0.4, -0.0] |
| `tgs-lcm-k4-searched` | pair | safety-flagged | +0.3 [+0.1, +0.6] |
| `tgs-lcm-k4-searched` | pair | face area | -1.6 [-1.7, -1.4] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | both present | +2.5 [+1.1, +4.1] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | duplicated | -0.5 [-1.0, -0.1] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | face area | +0.8 [+0.6, +0.9] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | both present | +2.3 [+0.8, +3.8] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | one missing: other unrecognizable | -1.3 [-2.4, -0.1] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | face area | +0.7 [+0.5, +0.9] |
| `tgs-lcm-k4-slots0.5_1` | pair | both present | -4.0 [-5.9, -2.2] |
| `tgs-lcm-k4-slots0.5_1` | pair | one missing: other not drawn | +3.8 [+2.7, +4.9] |
| `tgs-lcm-k4-slots0.5_1` | pair | no face | -0.2 [-0.4, -0.0] |
| `tgs-lcm-k4-slots0.5_1` | pair | face area | +4.4 [+4.1, +4.7] |
| `tgs-lcm-k4-soft0.25` | pair | merged | -0.5 [-0.9, -0.0] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +1.7 [+0.4, +3.1] |
| `tgs-lcm-k4-soft0.5` | pair | merged | -0.5 [-1.0, -0.1] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | both present | +2.0 [+0.6, +3.5] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | merged | -0.6 [-1.1, -0.2] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | face area | -0.2 [-0.3, -0.1] |
| `tgs-lcm-k4-soft0.75` | pair | both present | +2.9 [+1.4, +4.4] |
| `tgs-lcm-k4-soft0.75` | pair | face area | +1.0 [+0.8, +1.2] |
| `d-lcm-k4-cfg1.5-delay1` | single | duplicated | -2.0 [-3.8, -0.4] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.8 [-1.0, -0.6] |
| `tgs-lcm-k4-learned_l2` | single | face area | -0.3 [-0.4, -0.2] |
| `tgs-lcm-k4-nodelay` | single | recognized | +3.3 [+0.2, +6.4] |
| `tgs-lcm-k4-nodelay` | single | safety-flagged | -1.6 [-2.9, -0.4] |
| `tgs-lcm-k4-nodelay` | single | face area | +4.0 [+3.5, +4.5] |
| `tgs-lcm-k4-searched` | single | face area | -1.1 [-1.4, -0.8] |
| `tgs-lcm-k4-soft0.75` | single | face area | +0.8 [+0.5, +1.2] |

