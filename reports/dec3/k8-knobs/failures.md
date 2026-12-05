# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k8-cfg1-delay2` | 78.8 [77.1, 80.5] | 2.0 [1.4, 2.6] | 1.2 [0.8, 1.7] | 8.4 [7.3, 9.6] | 7.9 [6.8, 9.1] | 0.7 [0.4, 1.0] | 0.6 [0.3, 1.0] | 0.3 [0.1, 0.5] | 16.8 [16.7, 17.0] | 0.019 | 181 / 251 |
| `d-lcm-k8-cfg1.5-delay2` | 82.3 [80.7, 83.9] | 1.6 [1.1, 2.1] | 1.0 [0.6, 1.5] | 4.8 [3.9, 5.7] | 7.9 [6.8, 9.0] | 0.7 [0.4, 1.1] | 1.5 [1.0, 2.1] | 0.1 [0.0, 0.3] | 16.2 [16.0, 16.4] | 0.017 | 163 / 174 |
| `tgs-lcm-k8-late1.1` | 80.7 [79.0, 82.3] | 1.5 [1.0, 2.0] | 1.5 [1.0, 2.0] | 7.1 [6.0, 8.1] | 7.7 [6.6, 8.9] | 0.4 [0.2, 0.7] | 0.6 [0.3, 1.0] | 0.5 [0.3, 0.9] | 16.8 [16.6, 16.9] | 0.023 | 155 / 236 |
| `tgs-lcm-k8-soft0.5` | 85.0 [83.6, 86.4] | 1.7 [1.2, 2.3] | 0.9 [0.5, 1.3] | 7.1 [6.1, 8.2] | 4.2 [3.4, 5.0] | 0.7 [0.4, 1.0] | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.0] | 16.6 [16.5, 16.8] | 0.017 | 111 / 195 |
| `tgs-lcm-k8-soft0.5_late1.1` | 85.9 [84.4, 87.3] | 1.5 [1.0, 2.0] | 1.0 [0.5, 1.4] | 6.1 [5.1, 7.2] | 4.4 [3.5, 5.3] | 0.5 [0.2, 0.8] | 0.4 [0.1, 0.6] | 0.3 [0.1, 0.6] | 16.6 [16.4, 16.7] | 0.022 | 108 / 178 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k8-cfg1-delay2` | 94.9 [92.7, 96.7] | 0.2 [0.0, 0.7] | 3.8 [2.2, 5.6] | 0.4 [0.0, 1.1] | 0.7 [0.0, 1.6] | 11.7 [11.3, 12.1] |
| `d-lcm-k8-cfg1.5-delay2` | 97.6 [96.2, 98.9] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 0.4 [0.0, 1.1] | 0.7 [0.0, 1.6] | 11.3 [10.8, 11.7] |
| `tgs-lcm-k8-late1.1` | 94.7 [92.4, 96.7] | 0.2 [0.0, 0.7] | 3.8 [2.0, 5.6] | 0.4 [0.0, 1.1] | 0.9 [0.2, 1.8] | 11.6 [11.2, 12.0] |
| `tgs-lcm-k8-soft0.5` | 95.8 [93.6, 97.6] | 1.3 [0.4, 2.4] | 2.9 [1.3, 4.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 12.2 [11.8, 12.6] |
| `tgs-lcm-k8-soft0.5_late1.1` | 94.7 [92.4, 96.4] | 1.6 [0.4, 2.9] | 3.3 [1.8, 5.1] | 0.0 [0.0, 0.0] | 0.4 [0.0, 1.1] | 12.0 [11.7, 12.4] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k8-cfg1.5-delay2` | pair | both present | +3.5 [+1.7, +5.3] |
| `d-lcm-k8-cfg1.5-delay2` | pair | one missing: other unrecognizable | -3.6 [-4.9, -2.2] |
| `d-lcm-k8-cfg1.5-delay2` | pair | no face | +0.9 [+0.4, +1.5] |
| `d-lcm-k8-cfg1.5-delay2` | pair | face area | -0.6 [-0.8, -0.5] |
| `tgs-lcm-k8-late1.1` | pair | both present | +1.9 [+0.9, +2.9] |
| `tgs-lcm-k8-late1.1` | pair | merged | -0.5 [-1.0, -0.1] |
| `tgs-lcm-k8-late1.1` | pair | one missing: other unrecognizable | -1.3 [-2.3, -0.4] |
| `tgs-lcm-k8-late1.1` | pair | safety-flagged | +0.3 [+0.1, +0.5] |
| `tgs-lcm-k8-late1.1` | pair | face area | -0.1 [-0.1, -0.0] |
| `tgs-lcm-k8-soft0.5` | pair | both present | +6.2 [+4.4, +8.2] |
| `tgs-lcm-k8-soft0.5` | pair | one missing: other not drawn | -3.8 [-5.0, -2.5] |
| `tgs-lcm-k8-soft0.5` | pair | safety-flagged | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k8-soft0.5` | pair | face area | -0.2 [-0.4, -0.0] |
| `tgs-lcm-k8-soft0.5_late1.1` | pair | both present | +7.1 [+5.3, +9.0] |
| `tgs-lcm-k8-soft0.5_late1.1` | pair | one missing: other unrecognizable | -2.3 [-3.7, -1.0] |
| `tgs-lcm-k8-soft0.5_late1.1` | pair | one missing: other not drawn | -3.5 [-4.8, -2.4] |
| `tgs-lcm-k8-soft0.5_late1.1` | pair | face area | -0.3 [-0.5, -0.1] |
| `d-lcm-k8-cfg1.5-delay2` | single | recognized | +2.7 [+0.4, +4.9] |
| `d-lcm-k8-cfg1.5-delay2` | single | unrecognized | -2.4 [-4.4, -0.7] |
| `d-lcm-k8-cfg1.5-delay2` | single | face area | -0.4 [-0.6, -0.2] |
| `tgs-lcm-k8-soft0.5` | single | face area | +0.5 [+0.3, +0.8] |
| `tgs-lcm-k8-soft0.5_late1.1` | single | duplicated | +1.3 [+0.2, +2.7] |
| `tgs-lcm-k8-soft0.5_late1.1` | single | face area | +0.4 [+0.2, +0.6] |

