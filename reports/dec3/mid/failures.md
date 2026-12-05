# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 80.1 [78.6, 81.8] | 1.7 [1.2, 2.3] | 0.9 [0.5, 1.3] | 7.1 [6.0, 8.1] | 9.1 [7.9, 10.3] | 0.6 [0.3, 0.9] | 0.3 [0.1, 0.5] | 0.2 [0.0, 0.4] | 17.6 [17.4, 17.7] | 0.022 | 163 / 252 |
| `d-lcm-k4-cfg1.5-delay1` | 80.8 [79.2, 82.4] | 1.7 [1.2, 2.3] | 1.2 [0.8, 1.7] | 5.4 [4.5, 6.3] | 10.2 [9.0, 11.4] | 0.5 [0.3, 0.9] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 16.7 [16.6, 16.9] | 0.017 | 165 / 243 |
| `tgs-lcm-k4-mid0.8` | 83.5 [82.0, 85.1] | 1.3 [0.9, 1.8] | 1.0 [0.6, 1.5] | 8.6 [7.5, 9.8] | 4.2 [3.4, 5.1] | 1.2 [0.8, 1.6] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.3] | 16.6 [16.5, 16.8] | 0.024 | 145 / 190 |
| `tgs-lcm-k4-soft0.5` | 84.9 [83.4, 86.4] | 1.3 [0.8, 1.8] | 1.4 [1.0, 1.9] | 6.6 [5.5, 7.7] | 4.9 [4.0, 5.9] | 0.8 [0.4, 1.2] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 17.8 [17.6, 17.9] | 0.022 | 124 / 189 |
| `tgs-lcm-k4-soft0.5_late1.1` | 84.4 [82.9, 85.9] | 1.2 [0.8, 1.7] | 1.4 [0.9, 1.9] | 6.3 [5.3, 7.3] | 5.4 [4.5, 6.4] | 0.8 [0.5, 1.2] | 0.1 [0.0, 0.2] | 0.4 [0.2, 0.7] | 17.7 [17.5, 17.8] | 0.026 | 115 / 199 |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | 86.6 [85.1, 88.0] | 0.8 [0.5, 1.1] | 2.0 [1.5, 2.6] | 7.9 [6.8, 9.0] | 1.7 [1.2, 2.3] | 0.8 [0.5, 1.2] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.4] | 16.3 [16.1, 16.4] | 0.026 | 120 / 153 |
| `tgs-lcm-k4-soft0.5_mid0.8` | 87.7 [86.3, 89.0] | 1.1 [0.7, 1.5] | 1.1 [0.7, 1.6] | 7.6 [6.5, 8.7] | 1.8 [1.2, 2.3] | 0.6 [0.3, 1.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 16.6 [16.5, 16.8] | 0.023 | 102 / 154 |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | 88.8 [87.4, 90.0] | 1.0 [0.6, 1.4] | 1.4 [1.0, 1.9] | 6.6 [5.5, 7.6] | 1.8 [1.3, 2.3] | 0.5 [0.2, 0.8] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 16.6 [16.4, 16.7] | 0.027 | 90 / 146 |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | 88.3 [86.9, 89.6] | 1.1 [0.7, 1.5] | 1.1 [0.7, 1.6] | 5.5 [4.5, 6.5] | 3.3 [2.6, 4.1] | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.0] | 0.3 [0.1, 0.5] | 17.1 [16.9, 17.2] | 0.027 | 98 / 145 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 95.1 [93.1, 96.9] | 0.2 [0.0, 0.7] | 3.3 [1.8, 5.1] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.3 [11.8, 12.7] |
| `d-lcm-k4-cfg1.5-delay1` | 95.6 [93.6, 97.3] | 0.7 [0.0, 1.6] | 2.9 [1.6, 4.7] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 11.6 [11.1, 12.0] |
| `tgs-lcm-k4-mid0.8` | 93.3 [90.9, 95.6] | 0.2 [0.0, 0.7] | 5.3 [3.3, 7.6] | 0.0 [0.0, 0.0] | 1.1 [0.2, 2.0] | 11.0 [10.5, 11.4] |
| `tgs-lcm-k4-soft0.5` | 96.4 [94.4, 98.0] | 0.4 [0.0, 1.1] | 2.2 [0.9, 3.6] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 12.4 [11.9, 12.8] |
| `tgs-lcm-k4-soft0.5_late1.1` | 95.1 [93.1, 97.1] | 0.7 [0.0, 1.6] | 2.2 [0.9, 3.6] | 0.0 [0.0, 0.0] | 2.0 [0.9, 3.3] | 12.4 [11.9, 12.8] |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | 93.3 [90.9, 95.6] | 0.4 [0.0, 1.1] | 4.9 [2.9, 6.9] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 11.2 [10.8, 11.7] |
| `tgs-lcm-k4-soft0.5_mid0.8` | 94.2 [92.2, 96.2] | 0.2 [0.0, 0.7] | 4.9 [2.9, 6.9] | 0.0 [0.0, 0.0] | 0.7 [0.0, 1.6] | 11.5 [11.1, 11.9] |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | 95.8 [93.6, 97.6] | 0.2 [0.0, 0.7] | 3.3 [1.8, 5.1] | 0.0 [0.0, 0.0] | 0.7 [0.0, 1.6] | 11.5 [11.1, 11.9] |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | 95.8 [93.8, 97.6] | 0.4 [0.0, 1.1] | 2.4 [1.1, 4.0] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 11.9 [11.4, 12.3] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -1.7 [-2.9, -0.5] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -0.8 [-0.9, -0.7] |
| `tgs-lcm-k4-mid0.8` | pair | both present | +3.4 [+1.6, +5.1] |
| `tgs-lcm-k4-mid0.8` | pair | one missing: other unrecognizable | +1.5 [+0.2, +2.9] |
| `tgs-lcm-k4-mid0.8` | pair | one missing: other not drawn | -4.9 [-6.0, -3.8] |
| `tgs-lcm-k4-mid0.8` | pair | neither | +0.6 [+0.1, +1.1] |
| `tgs-lcm-k4-mid0.8` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-mid0.8` | pair | face area | -0.9 [-1.1, -0.8] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +4.7 [+2.9, +6.5] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -4.2 [-5.4, -2.9] |
| `tgs-lcm-k4-soft0.5` | pair | face area | +0.2 [+0.1, +0.3] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | both present | +4.3 [+2.5, +6.1] |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | one missing: other not drawn | -3.7 [-4.9, -2.5] |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | pair | both present | +6.5 [+4.6, +8.4] |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | pair | merged | -1.0 [-1.5, -0.4] |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | pair | duplicated | +1.1 [+0.4, +1.8] |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | pair | one missing: other not drawn | -7.4 [-8.7, -6.2] |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | pair | face area | -1.3 [-1.4, -1.1] |
| `tgs-lcm-k4-soft0.5_mid0.8` | pair | both present | +7.6 [+5.8, +9.4] |
| `tgs-lcm-k4-soft0.5_mid0.8` | pair | one missing: other not drawn | -7.3 [-8.5, -6.2] |
| `tgs-lcm-k4-soft0.5_mid0.8` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-soft0.5_mid0.8` | pair | face area | -0.9 [-1.1, -0.8] |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | pair | both present | +8.6 [+6.8, +10.5] |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | pair | merged | -0.8 [-1.4, -0.1] |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | pair | one missing: other not drawn | -7.3 [-8.5, -6.2] |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | pair | face area | -1.0 [-1.1, -0.8] |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | pair | both present | +8.1 [+6.3, +10.0] |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | pair | merged | -0.6 [-1.3, -0.0] |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | pair | one missing: other unrecognizable | -1.6 [-2.9, -0.4] |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | pair | one missing: other not drawn | -5.8 [-7.1, -4.7] |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | pair | face area | -0.5 [-0.6, -0.4] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.7 [-0.9, -0.5] |
| `tgs-lcm-k4-mid0.8` | single | unrecognized | +2.0 [+0.2, +4.0] |
| `tgs-lcm-k4-mid0.8` | single | face area | -1.3 [-1.5, -1.1] |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | single | face area | -1.0 [-1.3, -0.8] |
| `tgs-lcm-k4-soft0.5_mid0.8` | single | face area | -0.8 [-1.0, -0.5] |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | single | face area | -0.8 [-1.1, -0.5] |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | single | face area | -0.4 [-0.7, -0.2] |

