# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 5310 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 84.6 [83.5, 85.6] | 1.2 [0.9, 1.5] | 1.2 [0.9, 1.5] | 6.4 [5.7, 7.1] | 5.9 [5.2, 6.6] | 0.4 [0.2, 0.6] | 0.1 [0.0, 0.2] | 0.2 [0.0, 0.3] | 19.2 [19.1, 19.4] | 0.019 | 261 / 386 |
| `d-lcm-k4-cfg1.5-delay1` | 85.4 [84.4, 86.4] | 1.1 [0.8, 1.4] | 1.2 [0.9, 1.5] | 5.2 [4.5, 5.9] | 6.7 [5.9, 7.4] | 0.3 [0.2, 0.5] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.2] | 18.3 [18.1, 18.4] | 0.018 | 240 / 384 |
| `tgs-lcm-k4-learned_l1` | 89.1 [88.2, 90.1] | 0.8 [0.6, 1.1] | 1.0 [0.7, 1.4] | 5.4 [4.7, 6.0] | 2.7 [2.3, 3.2] | 0.5 [0.3, 0.7] | 0.0 [0.0, 0.1] | 0.3 [0.2, 0.5] | 19.0 [18.9, 19.1] | 0.022 | 194 / 246 |
| `tgs-lcm-k4-learned_l2` | 84.7 [83.6, 85.7] | 1.0 [0.7, 1.3] | 1.6 [1.2, 2.0] | 6.1 [5.4, 6.8] | 5.7 [5.0, 6.4] | 0.4 [0.2, 0.6] | 0.1 [0.0, 0.2] | 0.4 [0.2, 0.6] | 18.9 [18.8, 19.1] | 0.021 | 242 / 393 |
| `tgs-lcm-k4-searched` | 88.5 [87.6, 89.4] | 1.1 [0.8, 1.4] | 1.5 [1.1, 1.8] | 6.4 [5.7, 7.1] | 1.6 [1.3, 2.0] | 0.5 [0.3, 0.8] | 0.0 [0.0, 0.0] | 0.4 [0.2, 0.6] | 17.6 [17.5, 17.8] | 0.025 | 194 / 274 |
| `tgs-lcm-k4-soft0.5` | 88.2 [87.2, 89.1] | 0.9 [0.6, 1.2] | 1.3 [1.0, 1.7] | 5.9 [5.2, 6.6] | 3.0 [2.5, 3.5] | 0.5 [0.3, 0.7] | 0.0 [0.0, 0.1] | 0.2 [0.1, 0.3] | 19.3 [19.2, 19.5] | 0.019 | 207 / 285 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 94.6 [93.1, 96.0] | 0.9 [0.3, 1.6] | 3.1 [2.0, 4.2] | 0.0 [0.0, 0.0] | 1.4 [0.7, 2.3] | 12.3 [12.0, 12.5] |
| `d-lcm-k4-cfg1.5-delay1` | 95.2 [93.8, 96.6] | 1.0 [0.4, 1.8] | 2.3 [1.3, 3.3] | 0.0 [0.0, 0.0] | 1.4 [0.8, 2.3] | 11.7 [11.4, 11.9] |
| `tgs-lcm-k4-learned_l1` | 95.0 [93.6, 96.3] | 0.9 [0.3, 1.6] | 2.4 [1.4, 3.6] | 0.0 [0.0, 0.0] | 1.7 [0.9, 2.6] | 12.4 [12.2, 12.7] |
| `tgs-lcm-k4-learned_l2` | 94.1 [92.4, 95.7] | 0.8 [0.2, 1.3] | 3.2 [2.1, 4.4] | 0.0 [0.0, 0.0] | 1.9 [1.1, 2.9] | 12.0 [11.7, 12.3] |
| `tgs-lcm-k4-searched` | 94.0 [92.3, 95.4] | 1.3 [0.7, 2.1] | 3.6 [2.4, 4.8] | 0.0 [0.0, 0.0] | 1.1 [0.4, 1.9] | 11.7 [11.4, 11.9] |
| `tgs-lcm-k4-soft0.5` | 95.1 [93.7, 96.4] | 1.7 [0.9, 2.6] | 2.4 [1.6, 3.6] | 0.0 [0.0, 0.0] | 0.8 [0.2, 1.3] | 12.5 [12.2, 12.8] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -1.2 [-2.1, -0.3] |
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other not drawn | +0.7 [+0.1, +1.4] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -1.0 [-1.1, -0.9] |
| `tgs-lcm-k4-learned_l1` | pair | both present | +4.5 [+3.4, +5.7] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other unrecognizable | -1.0 [-1.9, -0.2] |
| `tgs-lcm-k4-learned_l1` | pair | one missing: other not drawn | -3.2 [-3.9, -2.5] |
| `tgs-lcm-k4-learned_l1` | pair | face area | -0.2 [-0.3, -0.1] |
| `tgs-lcm-k4-learned_l2` | pair | safety-flagged | +0.2 [+0.1, +0.4] |
| `tgs-lcm-k4-learned_l2` | pair | face area | -0.3 [-0.3, -0.2] |
| `tgs-lcm-k4-searched` | pair | both present | +3.9 [+2.8, +5.1] |
| `tgs-lcm-k4-searched` | pair | one missing: other not drawn | -4.3 [-5.0, -3.6] |
| `tgs-lcm-k4-searched` | pair | no face | -0.1 [-0.2, -0.0] |
| `tgs-lcm-k4-searched` | pair | safety-flagged | +0.2 [+0.0, +0.5] |
| `tgs-lcm-k4-searched` | pair | face area | -1.6 [-1.7, -1.5] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +3.6 [+2.4, +4.7] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -2.9 [-3.7, -2.3] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.6 [-0.8, -0.4] |
| `tgs-lcm-k4-learned_l1` | single | face area | +0.2 [+0.0, +0.3] |
| `tgs-lcm-k4-learned_l2` | single | face area | -0.2 [-0.3, -0.2] |
| `tgs-lcm-k4-searched` | single | face area | -0.6 [-0.8, -0.4] |
| `tgs-lcm-k4-soft0.5` | single | face area | +0.3 [+0.1, +0.4] |

