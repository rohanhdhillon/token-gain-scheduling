# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2205 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 80.1 [78.6, 81.8] | 1.7 [1.2, 2.3] | 0.9 [0.5, 1.3] | 7.1 [6.0, 8.1] | 9.1 [7.9, 10.3] | 0.6 [0.3, 0.9] | 0.3 [0.1, 0.5] | 0.2 [0.0, 0.4] | 17.5 [17.4, 17.7] | 0.022 | 163 / 252 |
| `tgs-lcm-k4-slots0.25_0.75` | 86.4 [84.9, 87.8] | 1.2 [0.8, 1.7] | 0.8 [0.4, 1.2] | 5.5 [4.6, 6.5] | 5.7 [4.8, 6.7] | 0.4 [0.1, 0.6] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 18.7 [18.5, 18.9] | 0.021 | 141 / 149 |
| `tgs-lcm-k4-slots0.5_0.75` | 87.8 [86.4, 89.2] | 0.9 [0.5, 1.3] | 1.0 [0.6, 1.5] | 5.4 [4.4, 6.3] | 4.6 [3.7, 5.5] | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 18.8 [18.6, 19.0] | 0.023 | 134 / 126 |
| `tgs-lcm-k4-slots0.5_1` | 88.8 [87.4, 90.1] | 1.3 [0.9, 1.8] | 0.3 [0.1, 0.5] | 4.1 [3.3, 4.9] | 4.9 [4.1, 5.9] | 0.5 [0.2, 0.8] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] | 24.4 [24.1, 24.8] | 0.024 | 150 / 84 |
| `tgs-lcm-k4-slots0.75_0.5` | 82.0 [80.3, 83.5] | 1.2 [0.7, 1.6] | 0.8 [0.5, 1.1] | 7.0 [5.9, 8.2] | 8.0 [7.0, 9.2] | 0.8 [0.5, 1.2] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.3] | 17.9 [17.6, 18.1] | 0.021 | 115 / 260 |
| `tgs-lcm-k4-slots0_0.5` | 83.6 [82.1, 85.1] | 1.3 [0.8, 1.8] | 1.0 [0.6, 1.4] | 6.2 [5.3, 7.3] | 7.1 [6.0, 8.1] | 0.5 [0.2, 0.8] | 0.1 [0.0, 0.2] | 0.3 [0.1, 0.5] | 17.6 [17.4, 17.8] | 0.023 | 122 / 220 |
| `tgs-lcm-k4-soft0.5` | 84.9 [83.4, 86.4] | 1.3 [0.8, 1.8] | 1.4 [1.0, 2.0] | 6.6 [5.5, 7.6] | 4.9 [4.0, 5.9] | 0.8 [0.5, 1.2] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 17.7 [17.5, 17.9] | 0.022 | 124 / 189 |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `tgs-lcm-k4-slots0.25_0.75` | pair | both present | +6.3 [+4.4, +8.0] |
| `tgs-lcm-k4-slots0.25_0.75` | pair | one missing: other unrecognizable | -1.6 [-2.8, -0.3] |
| `tgs-lcm-k4-slots0.25_0.75` | pair | one missing: other not drawn | -3.4 [-4.8, -2.2] |
| `tgs-lcm-k4-slots0.25_0.75` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-slots0.25_0.75` | pair | face area | +1.1 [+0.9, +1.3] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | both present | +7.7 [+5.9, +9.5] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | merged | -0.9 [-1.5, -0.3] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | one missing: other unrecognizable | -1.7 [-3.0, -0.5] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | one missing: other not drawn | -4.5 [-5.9, -3.3] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | safety-flagged | -0.2 [-0.4, -0.0] |
| `tgs-lcm-k4-slots0.5_0.75` | pair | face area | +1.2 [+1.1, +1.4] |
| `tgs-lcm-k4-slots0.5_1` | pair | both present | +8.7 [+6.7, +10.8] |
| `tgs-lcm-k4-slots0.5_1` | pair | duplicated | -0.6 [-1.0, -0.1] |
| `tgs-lcm-k4-slots0.5_1` | pair | one missing: other unrecognizable | -3.0 [-4.2, -1.7] |
| `tgs-lcm-k4-slots0.5_1` | pair | one missing: other not drawn | -4.2 [-5.7, -2.7] |
| `tgs-lcm-k4-slots0.5_1` | pair | safety-flagged | -0.2 [-0.4, -0.0] |
| `tgs-lcm-k4-slots0.5_1` | pair | face area | +6.9 [+6.6, +7.2] |
| `tgs-lcm-k4-slots0.75_0.5` | pair | face area | +0.3 [+0.1, +0.5] |
| `tgs-lcm-k4-slots0_0.5` | pair | both present | +3.5 [+1.8, +5.2] |
| `tgs-lcm-k4-slots0_0.5` | pair | one missing: other not drawn | -2.0 [-3.2, -0.9] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +4.7 [+2.9, +6.6] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -4.2 [-5.5, -3.0] |
| `tgs-lcm-k4-soft0.5` | pair | face area | +0.2 [+0.0, +0.3] |

