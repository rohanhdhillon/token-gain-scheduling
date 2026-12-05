# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k5-cfg1-delay1` | 77.0 [75.2, 78.7] | 1.5 [1.0, 2.0] | 1.1 [0.7, 1.6] | 7.2 [6.2, 8.3] | 11.6 [10.2, 12.9] | 0.8 [0.5, 1.2] | 0.5 [0.2, 0.8] | 0.3 [0.1, 0.6] | 17.7 [17.5, 17.9] | 0.018 | 195 / 277 |
| `tgs-lcm-k5-delay2` | 80.0 [78.3, 81.7] | 1.8 [1.2, 2.4] | 1.5 [1.0, 2.0] | 10.6 [9.3, 11.9] | 4.7 [3.8, 5.6] | 1.1 [0.7, 1.5] | 0.0 [0.0, 0.1] | 0.4 [0.2, 0.7] | 16.2 [16.0, 16.3] | 0.019 | 178 / 229 |
| `tgs-lcm-k5-soft0.5` | 81.0 [79.3, 82.6] | 1.4 [0.9, 1.9] | 0.9 [0.5, 1.3] | 7.3 [6.2, 8.3] | 8.6 [7.4, 9.8] | 0.7 [0.4, 1.1] | 0.2 [0.0, 0.4] | 0.0 [0.0, 0.1] | 17.8 [17.6, 18.1] | 0.022 | 159 / 240 |
| `tgs-lcm-k5-soft0.5x2` | 86.1 [84.6, 87.5] | 0.9 [0.5, 1.3] | 1.7 [1.2, 2.2] | 9.3 [8.1, 10.5] | 1.4 [0.9, 1.9] | 0.6 [0.3, 1.0] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 16.1 [15.9, 16.2] | 0.018 | 137 / 154 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k5-cfg1-delay1` | 94.7 [92.4, 96.7] | 0.9 [0.2, 1.8] | 3.8 [2.2, 5.8] | 0.0 [0.0, 0.0] | 0.7 [0.0, 1.6] | 12.8 [12.3, 13.2] |
| `tgs-lcm-k5-delay2` | 92.4 [89.8, 94.7] | 0.0 [0.0, 0.0] | 5.8 [3.8, 8.0] | 0.2 [0.0, 0.7] | 1.6 [0.7, 2.9] | 10.5 [10.1, 11.0] |
| `tgs-lcm-k5-soft0.5` | 94.9 [92.7, 96.9] | 0.7 [0.0, 1.6] | 3.3 [1.8, 5.1] | 0.0 [0.0, 0.0] | 1.1 [0.2, 2.2] | 12.9 [12.4, 13.4] |
| `tgs-lcm-k5-soft0.5x2` | 93.3 [90.9, 95.6] | 0.4 [0.0, 1.1] | 5.6 [3.3, 7.6] | 0.0 [0.0, 0.0] | 0.7 [0.0, 1.6] | 11.4 [10.9, 11.8] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `tgs-lcm-k5-delay2` | pair | both present | +3.0 [+1.0, +5.2] |
| `tgs-lcm-k5-delay2` | pair | one missing: other unrecognizable | +3.4 [+1.9, +4.9] |
| `tgs-lcm-k5-delay2` | pair | one missing: other not drawn | -6.9 [-8.3, -5.5] |
| `tgs-lcm-k5-delay2` | pair | no face | -0.5 [-0.8, -0.2] |
| `tgs-lcm-k5-delay2` | pair | face area | -1.5 [-1.7, -1.3] |
| `tgs-lcm-k5-soft0.5` | pair | both present | +4.0 [+2.1, +5.9] |
| `tgs-lcm-k5-soft0.5` | pair | one missing: other not drawn | -2.9 [-4.3, -1.6] |
| `tgs-lcm-k5-soft0.5` | pair | safety-flagged | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k5-soft0.5x2` | pair | both present | +9.2 [+7.0, +11.2] |
| `tgs-lcm-k5-soft0.5x2` | pair | one missing: other unrecognizable | +2.0 [+0.6, +3.4] |
| `tgs-lcm-k5-soft0.5x2` | pair | one missing: other not drawn | -10.2 [-11.5, -8.9] |
| `tgs-lcm-k5-soft0.5x2` | pair | no face | -0.5 [-0.8, -0.2] |
| `tgs-lcm-k5-soft0.5x2` | pair | face area | -1.7 [-1.8, -1.5] |
| `tgs-lcm-k5-delay2` | single | duplicated | -0.9 [-1.8, -0.2] |
| `tgs-lcm-k5-delay2` | single | face area | -2.3 [-2.7, -1.9] |
| `tgs-lcm-k5-soft0.5x2` | single | face area | -1.4 [-1.7, -1.1] |

