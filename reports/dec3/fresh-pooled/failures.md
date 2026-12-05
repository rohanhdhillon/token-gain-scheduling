# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 5310 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 89.0 [88.0, 89.9] | 1.0 [0.7, 1.3] | 0.9 [0.6, 1.2] | 5.9 [5.3, 6.7] | 2.6 [2.2, 3.1] | 0.4 [0.2, 0.5] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 20.7 [20.6, 20.9] | 0.020 | 199 / 261 |
| `d-lcm-k4-cfg1.5-delay1` | 90.9 [90.0, 91.7] | 0.7 [0.5, 0.9] | 1.0 [0.7, 1.3] | 3.9 [3.3, 4.4] | 3.2 [2.7, 3.7] | 0.2 [0.0, 0.3] | 0.2 [0.1, 0.3] | 0.1 [0.0, 0.2] | 19.6 [19.4, 19.7] | 0.015 | 145 / 239 |
| `tgs-lcm-k4-late1.1` | 89.4 [88.5, 90.3] | 0.8 [0.5, 1.0] | 1.0 [0.7, 1.3] | 5.4 [4.7, 6.1] | 2.8 [2.3, 3.3] | 0.3 [0.1, 0.4] | 0.1 [0.0, 0.2] | 0.2 [0.1, 0.4] | 20.7 [20.5, 20.8] | 0.021 | 186 / 254 |
| `tgs-lcm-k4-learned_l1` | 91.6 [90.7, 92.4] | 0.6 [0.4, 0.9] | 0.8 [0.5, 1.0] | 4.8 [4.1, 5.4] | 1.9 [1.5, 2.3] | 0.2 [0.1, 0.3] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.2] | 20.5 [20.3, 20.6] | 0.022 | 157 / 197 |
| `tgs-lcm-k4-learned_l2` | 89.4 [88.5, 90.3] | 0.6 [0.4, 0.9] | 1.3 [1.0, 1.6] | 5.5 [4.8, 6.1] | 2.7 [2.2, 3.2] | 0.2 [0.1, 0.4] | 0.1 [0.0, 0.2] | 0.2 [0.1, 0.3] | 20.4 [20.2, 20.5] | 0.022 | 183 / 260 |
| `tgs-lcm-k4-slots0.5_0.75` | 91.6 [90.7, 92.4] | 0.8 [0.5, 1.0] | 0.5 [0.3, 0.7] | 4.9 [4.2, 5.5] | 1.9 [1.5, 2.4] | 0.2 [0.1, 0.3] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.2] | 21.5 [21.3, 21.7] | 0.017 | 161 / 196 |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 91.5 [90.6, 92.3] | 0.8 [0.5, 1.1] | 0.9 [0.6, 1.2] | 4.4 [3.8, 5.0] | 2.0 [1.6, 2.4] | 0.2 [0.0, 0.3] | 0.0 [0.0, 0.1] | 0.2 [0.1, 0.4] | 21.4 [21.2, 21.6] | 0.019 | 172 / 184 |
| `tgs-lcm-k4-soft0.5` | 90.7 [89.8, 91.5] | 0.7 [0.5, 1.0] | 1.0 [0.7, 1.3] | 5.1 [4.5, 5.7] | 2.0 [1.6, 2.4] | 0.3 [0.1, 0.4] | 0.0 [0.0, 0.1] | 0.2 [0.0, 0.3] | 20.7 [20.6, 20.9] | 0.019 | 168 / 221 |
| `tgs-lcm-k4-soft0.5_late1.1` | 90.9 [90.0, 91.7] | 0.7 [0.5, 1.0] | 1.1 [0.8, 1.5] | 4.8 [4.1, 5.4] | 2.0 [1.6, 2.5] | 0.2 [0.1, 0.3] | 0.0 [0.0, 0.1] | 0.2 [0.1, 0.3] | 20.6 [20.5, 20.8] | 0.021 | 170 / 212 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 91.9 [90.1, 93.7] | 2.7 [1.7, 3.8] | 3.0 [2.0, 4.2] | 0.3 [0.0, 0.8] | 2.1 [1.2, 3.1] | 13.2 [12.9, 13.5] |
| `d-lcm-k4-cfg1.5-delay1` | 93.3 [91.8, 94.8] | 1.6 [0.8, 2.3] | 2.2 [1.3, 3.2] | 0.9 [0.3, 1.6] | 2.0 [1.2, 3.0] | 12.5 [12.2, 12.8] |
| `tgs-lcm-k4-late1.1` | 91.2 [89.3, 92.9] | 2.7 [1.7, 3.7] | 3.2 [2.1, 4.4] | 0.4 [0.1, 0.9] | 2.4 [1.4, 3.4] | 13.1 [12.8, 13.4] |
| `tgs-lcm-k4-learned_l1` | 92.4 [90.7, 94.1] | 2.1 [1.2, 3.1] | 3.1 [2.0, 4.2] | 0.3 [0.0, 0.8] | 2.0 [1.1, 3.0] | 13.1 [12.8, 13.4] |
| `tgs-lcm-k4-learned_l2` | 93.3 [91.6, 95.0] | 1.7 [0.9, 2.6] | 2.7 [1.7, 3.8] | 0.4 [0.1, 0.9] | 1.9 [1.0, 2.8] | 12.9 [12.6, 13.3] |
| `tgs-lcm-k4-slots0.5_0.75` | 92.8 [91.1, 94.4] | 1.9 [1.1, 2.8] | 3.3 [2.1, 4.4] | 0.6 [0.1, 1.1] | 1.4 [0.7, 2.2] | 13.3 [12.9, 13.6] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 93.0 [91.3, 94.6] | 2.4 [1.6, 3.6] | 2.1 [1.2, 3.1] | 0.3 [0.0, 0.8] | 2.1 [1.2, 3.1] | 13.2 [12.9, 13.5] |
| `tgs-lcm-k4-soft0.5` | 92.8 [91.0, 94.3] | 1.9 [1.1, 2.8] | 3.3 [2.2, 4.6] | 0.6 [0.1, 1.1] | 1.4 [0.7, 2.2] | 13.3 [12.9, 13.6] |
| `tgs-lcm-k4-soft0.5_late1.1` | 93.0 [91.3, 94.7] | 2.4 [1.4, 3.4] | 2.1 [1.2, 3.1] | 0.3 [0.0, 0.8] | 2.1 [1.2, 3.1] | 13.2 [12.9, 13.5] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | both present | +1.9 [+0.9, +2.9] |
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -2.1 [-2.8, -1.3] |
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other not drawn | +0.6 [+0.0, +1.1] |
| `d-lcm-k4-cfg1.5-delay1` | pair | neither | -0.2 [-0.4, -0.0] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -1.2 [-1.2, -1.1] |
| `tgs-lcm-k4-late1.1` | pair | face area | -0.1 [-0.1, -0.1] |
| `tgs-lcm-k4-learned_l1` | pair | both present | +2.6 [+1.6, +3.6] |
| `tgs-lcm-k4-learned_l1` | pair | merged | -0.4 [-0.7, -0.1] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other unrecognizable | -1.2 [-2.0, -0.4] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other not drawn | -0.7 [-1.2, -0.2] |
| `tgs-lcm-k4-learned_l1` | pair | face area | -0.3 [-0.4, -0.2] |
| `tgs-lcm-k4-learned_l2` | pair | merged | -0.4 [-0.7, -0.1] |
| `tgs-lcm-k4-learned_l2` | pair | duplicated | +0.4 [+0.0, +0.8] |
| `tgs-lcm-k4-learned_l2` | pair | face area | -0.4 [-0.4, -0.3] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | both present | +2.6 [+1.6, +3.6] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | one missing: other unrecognizable | -1.1 [-1.9, -0.2] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | one missing: other not drawn | -0.7 [-1.2, -0.2] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | face area | +0.7 [+0.6, +0.9] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | both present | +2.5 [+1.5, +3.5] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | one missing: other unrecognizable | -1.5 [-2.4, -0.7] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | one missing: other not drawn | -0.6 [-1.2, -0.1] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | neither | -0.2 [-0.4, -0.0] |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | face area | +0.6 [+0.5, +0.8] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +1.7 [+0.7, +2.7] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other unrecognizable | -0.9 [-1.7, -0.0] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -0.6 [-1.0, -0.1] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | both present | +1.9 [+0.9, +2.9] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | one missing: other unrecognizable | -1.2 [-2.0, -0.4] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | one missing: other not drawn | -0.6 [-1.0, -0.1] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | face area | -0.1 [-0.2, -0.0] |
| `d-lcm-k4-cfg1.5-delay1` | single | duplicated | -1.1 [-2.1, -0.1] |
| `d-lcm-k4-cfg1.5-delay1` | single | no face | +0.6 [+0.1, +1.1] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.8 [-0.9, -0.6] |
| `tgs-lcm-k4-late1.1` | single | face area | -0.1 [-0.1, -0.0] |
| `tgs-lcm-k4-learned_l2` | single | duplicated | -1.0 [-1.8, -0.2] |
| `tgs-lcm-k4-learned_l2` | single | face area | -0.3 [-0.4, -0.2] |

