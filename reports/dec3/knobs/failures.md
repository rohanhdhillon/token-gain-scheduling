# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 80.1 [78.6, 81.8] | 1.7 [1.2, 2.3] | 0.9 [0.5, 1.3] | 7.1 [6.0, 8.1] | 9.1 [7.9, 10.3] | 0.6 [0.3, 0.9] | 0.3 [0.1, 0.5] | 0.2 [0.0, 0.4] | 17.6 [17.4, 17.8] | 0.022 | 163 / 252 |
| `d-lcm-k4-cfg1.5-delay1` | 80.8 [79.2, 82.4] | 1.7 [1.2, 2.3] | 1.2 [0.8, 1.7] | 5.4 [4.5, 6.3] | 10.2 [9.0, 11.4] | 0.5 [0.3, 0.9] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 16.8 [16.6, 17.0] | 0.017 | 165 / 243 |
| `tgs-lcm-k4-late1.1` | 79.7 [78.0, 81.4] | 1.3 [0.9, 1.8] | 1.6 [1.1, 2.1] | 6.6 [5.6, 7.7] | 9.4 [8.2, 10.7] | 0.8 [0.5, 1.2] | 0.2 [0.0, 0.4] | 0.4 [0.1, 0.6] | 17.5 [17.3, 17.7] | 0.023 | 161 / 256 |
| `tgs-lcm-k4-late1.2` | 78.1 [76.3, 79.8] | 1.2 [0.8, 1.7] | 1.5 [1.0, 2.0] | 8.1 [7.0, 9.3] | 9.1 [7.9, 10.3] | 0.8 [0.5, 1.2] | 0.4 [0.2, 0.7] | 0.9 [0.5, 1.3] | 17.4 [17.2, 17.6] | 0.027 | 173 / 265 |
| `tgs-lcm-k4-learned_l1` | 86.5 [85.0, 87.8] | 1.0 [0.7, 1.5] | 1.3 [0.8, 1.8] | 5.5 [4.5, 6.4] | 4.6 [3.7, 5.5] | 0.7 [0.4, 1.1] | 0.1 [0.0, 0.2] | 0.3 [0.1, 0.6] | 17.6 [17.4, 17.7] | 0.026 | 111 / 162 |
| `tgs-lcm-k4-learned_l2` | 80.3 [78.5, 82.0] | 1.6 [1.1, 2.1] | 1.4 [1.0, 2.0] | 6.8 [5.8, 7.9] | 8.7 [7.5, 9.8] | 0.7 [0.4, 1.0] | 0.1 [0.0, 0.3] | 0.4 [0.2, 0.7] | 17.4 [17.2, 17.6] | 0.022 | 151 / 256 |
| `tgs-lcm-k4-soft0.5` | 84.9 [83.4, 86.4] | 1.3 [0.8, 1.8] | 1.4 [1.0, 2.0] | 6.6 [5.5, 7.6] | 4.9 [4.0, 5.9] | 0.8 [0.5, 1.2] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 17.8 [17.6, 18.0] | 0.022 | 124 / 189 |
| `tgs-lcm-k4-soft0.5_late1.1` | 84.4 [82.8, 85.9] | 1.2 [0.8, 1.7] | 1.4 [0.9, 1.9] | 6.3 [5.4, 7.3] | 5.4 [4.5, 6.3] | 0.8 [0.5, 1.2] | 0.1 [0.0, 0.2] | 0.4 [0.2, 0.7] | 17.7 [17.5, 17.9] | 0.026 | 115 / 199 |
| `tgs-lcm-k4-soft0.5_late1.2` | 83.4 [81.8, 84.9] | 1.0 [0.7, 1.5] | 2.0 [1.5, 2.6] | 6.4 [5.4, 7.5] | 5.8 [4.8, 6.7] | 0.7 [0.4, 1.1] | 0.0 [0.0, 0.1] | 0.6 [0.3, 1.0] | 17.6 [17.4, 17.8] | 0.027 | 124 / 212 |
| `tgs-lcm-k4-soft0.5_late1.3` | 72.6 [70.6, 74.4] | 1.8 [1.2, 2.4] | 2.3 [1.6, 2.9] | 13.7 [12.2, 15.1] | 6.4 [5.4, 7.5] | 2.3 [1.7, 2.9] | 0.1 [0.0, 0.3] | 0.9 [0.5, 1.2] | 17.5 [17.3, 17.7] | 0.029 | 264 / 269 |
| `tgs-lcm-k4-soft0.5_latek1.2` | 85.3 [83.7, 86.8] | 1.4 [1.0, 1.9] | 1.6 [1.1, 2.1] | 5.8 [4.8, 6.8] | 4.9 [4.1, 5.9] | 0.8 [0.5, 1.2] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.3] | 17.8 [17.6, 18.0] | 0.022 | 101 / 202 |
| `tgs-lcm-k4-soft0.5_latev1.2` | 84.3 [82.7, 85.8] | 1.1 [0.7, 1.5] | 1.1 [0.7, 1.6] | 6.3 [5.4, 7.4] | 5.7 [4.7, 6.7] | 1.0 [0.5, 1.4] | 0.0 [0.0, 0.0] | 0.5 [0.2, 0.8] | 17.6 [17.4, 17.8] | 0.027 | 127 / 188 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 95.1 [93.1, 97.1] | 0.2 [0.0, 0.7] | 3.3 [1.8, 4.9] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.5 [12.0, 12.9] |
| `d-lcm-k4-cfg1.5-delay1` | 95.6 [93.6, 97.3] | 0.7 [0.0, 1.6] | 2.9 [1.6, 4.4] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 11.8 [11.3, 12.2] |
| `tgs-lcm-k4-late1.1` | 94.0 [91.8, 96.2] | 0.7 [0.0, 1.6] | 4.0 [2.4, 6.0] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.4 [12.0, 12.9] |
| `tgs-lcm-k4-late1.2` | 92.2 [89.8, 94.4] | 1.1 [0.2, 2.2] | 3.6 [2.0, 5.3] | 0.0 [0.0, 0.0] | 3.1 [1.6, 4.9] | 12.4 [12.0, 12.9] |
| `tgs-lcm-k4-learned_l1` | 96.0 [94.0, 97.8] | 0.4 [0.0, 1.1] | 2.2 [1.1, 3.8] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.5 [12.0, 13.0] |
| `tgs-lcm-k4-learned_l2` | 94.9 [92.9, 96.7] | 0.2 [0.0, 0.7] | 3.6 [2.0, 5.3] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.3 [11.8, 12.7] |
| `tgs-lcm-k4-soft0.5` | 96.4 [94.7, 98.0] | 0.4 [0.0, 1.1] | 2.2 [1.1, 3.6] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 12.6 [12.1, 13.0] |
| `tgs-lcm-k4-soft0.5_late1.1` | 95.1 [93.1, 97.1] | 0.7 [0.0, 1.6] | 2.2 [0.9, 3.6] | 0.0 [0.0, 0.0] | 2.0 [0.9, 3.3] | 12.6 [12.1, 13.1] |
| `tgs-lcm-k4-soft0.5_late1.2` | 93.6 [91.3, 95.6] | 0.7 [0.0, 1.6] | 2.4 [1.1, 4.0] | 0.0 [0.0, 0.0] | 3.3 [1.8, 5.1] | 12.5 [12.0, 13.0] |
| `tgs-lcm-k4-soft0.5_late1.3` | 87.6 [84.4, 90.4] | 1.3 [0.4, 2.4] | 9.1 [6.4, 11.8] | 0.0 [0.0, 0.0] | 2.0 [0.9, 3.3] | 12.6 [12.1, 13.0] |
| `tgs-lcm-k4-soft0.5_latek1.2` | 95.3 [93.3, 97.1] | 0.4 [0.0, 1.1] | 2.4 [1.1, 4.0] | 0.0 [0.0, 0.0] | 1.8 [0.7, 3.1] | 12.7 [12.2, 13.1] |
| `tgs-lcm-k4-soft0.5_latev1.2` | 93.3 [90.9, 95.6] | 0.7 [0.0, 1.6] | 2.2 [0.9, 3.8] | 0.0 [0.0, 0.0] | 3.8 [2.2, 5.6] | 12.6 [12.1, 13.0] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -1.7 [-2.9, -0.5] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -0.8 [-0.9, -0.7] |
| `tgs-lcm-k4-late1.1` | pair | duplicated | +0.7 [+0.3, +1.1] |
| `tgs-lcm-k4-late1.1` | pair | face area | -0.1 [-0.1, -0.0] |
| `tgs-lcm-k4-late1.2` | pair | both present | -2.0 [-3.2, -0.8] |
| `tgs-lcm-k4-late1.2` | pair | duplicated | +0.5 [+0.0, +1.0] |
| `tgs-lcm-k4-late1.2` | pair | safety-flagged | +0.7 [+0.3, +1.0] |
| `tgs-lcm-k4-late1.2` | pair | face area | -0.2 [-0.2, -0.1] |
| `tgs-lcm-k4-learned_l1` | pair | both present | +6.3 [+4.5, +8.0] |
| `tgs-lcm-k4-learned_l1` | pair | merged | -0.7 [-1.3, -0.1] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other unrecognizable | -1.6 [-2.8, -0.3] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other not drawn | -4.5 [-5.8, -3.3] |
| `tgs-lcm-k4-learned_l2` | pair | face area | -0.2 [-0.3, -0.1] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +4.7 [+2.9, +6.6] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -4.2 [-5.5, -3.0] |
| `tgs-lcm-k4-soft0.5` | pair | face area | +0.2 [+0.0, +0.3] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | both present | +4.3 [+2.4, +6.2] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | one missing: other not drawn | -3.7 [-4.9, -2.4] |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | both present | +3.2 [+1.5, +5.0] |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | merged | -0.7 [-1.3, -0.1] |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | duplicated | +1.1 [+0.4, +1.8] |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | one missing: other not drawn | -3.4 [-4.6, -2.1] |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | safety-flagged | +0.5 [+0.1, +0.8] |
| `tgs-lcm-k4-soft0.5_late1.3` | pair | both present | -7.6 [-9.7, -5.5] |
| `tgs-lcm-k4-soft0.5_late1.3` | pair | duplicated | +1.4 [+0.7, +2.1] |
| `tgs-lcm-k4-soft0.5_late1.3` | pair | one missing: other unrecognizable | +6.6 [+5.1, +8.3] |
| `tgs-lcm-k4-soft0.5_late1.3` | pair | one missing: other not drawn | -2.7 [-3.9, -1.4] |
| `tgs-lcm-k4-soft0.5_late1.3` | pair | neither | +1.7 [+1.0, +2.4] |
| `tgs-lcm-k4-soft0.5_late1.3` | pair | safety-flagged | +0.7 [+0.3, +1.1] |
| `tgs-lcm-k4-soft0.5_latek1.2` | pair | both present | +5.1 [+3.3, +6.9] |
| `tgs-lcm-k4-soft0.5_latek1.2` | pair | duplicated | +0.7 [+0.0, +1.3] |
| `tgs-lcm-k4-soft0.5_latek1.2` | pair | one missing: other not drawn | -4.2 [-5.4, -2.9] |
| `tgs-lcm-k4-soft0.5_latek1.2` | pair | face area | +0.2 [+0.0, +0.3] |
| `tgs-lcm-k4-soft0.5_latev1.2` | pair | both present | +4.1 [+2.3, +6.0] |
| `tgs-lcm-k4-soft0.5_latev1.2` | pair | merged | -0.6 [-1.3, -0.0] |
| `tgs-lcm-k4-soft0.5_latev1.2` | pair | one missing: other not drawn | -3.4 [-4.8, -2.1] |
| `tgs-lcm-k4-soft0.5_latev1.2` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-soft0.5_latev1.2` | pair | safety-flagged | +0.3 [+0.0, +0.6] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.7 [-0.9, -0.5] |
| `tgs-lcm-k4-late1.2` | single | recognized | -2.9 [-5.1, -0.9] |
| `tgs-lcm-k4-late1.2` | single | duplicated | +0.9 [+0.2, +1.8] |
| `tgs-lcm-k4-late1.2` | single | safety-flagged | +1.8 [+0.2, +3.3] |
| `tgs-lcm-k4-learned_l2` | single | face area | -0.2 [-0.3, -0.1] |
| `tgs-lcm-k4-soft0.5_late1.2` | single | safety-flagged | +2.0 [+0.4, +3.6] |
| `tgs-lcm-k4-soft0.5_late1.3` | single | recognized | -7.6 [-10.7, -4.4] |
| `tgs-lcm-k4-soft0.5_late1.3` | single | duplicated | +1.1 [+0.2, +2.2] |
| `tgs-lcm-k4-soft0.5_late1.3` | single | unrecognized | +5.8 [+3.3, +8.2] |
| `tgs-lcm-k4-soft0.5_latev1.2` | single | safety-flagged | +2.4 [+0.7, +4.4] |

