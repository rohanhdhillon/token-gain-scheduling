# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k3-cfg1-delay1` | 79.2 [77.6, 80.9] | 1.9 [1.3, 2.4] | 1.9 [1.3, 2.4] | 10.8 [9.5, 12.1] | 4.5 [3.6, 5.4] | 1.1 [0.7, 1.6] | 0.1 [0.0, 0.2] | 0.5 [0.3, 0.9] | 17.5 [17.3, 17.6] | 0.014 | 182 / 237 |
| `tgs-lcm-k3-delay0` | 91.3 [90.1, 92.5] | 0.9 [0.5, 1.3] | 0.3 [0.1, 0.5] | 5.3 [4.4, 6.2] | 1.9 [1.3, 2.5] | 0.2 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.1 [0.0, 0.3] | 25.9 [25.5, 26.2] | 0.017 | 49 / 133 |
| `tgs-lcm-k3-soft0.5` | 84.6 [83.0, 86.0] | 1.1 [0.7, 1.6] | 1.5 [1.0, 2.1] | 8.7 [7.6, 9.9] | 2.7 [2.0, 3.4] | 1.0 [0.6, 1.5] | 0.0 [0.0, 0.0] | 0.4 [0.1, 0.6] | 17.5 [17.3, 17.7] | 0.021 | 118 / 192 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k3-cfg1-delay1` | 89.8 [86.9, 92.7] | 0.2 [0.0, 0.7] | 7.8 [5.3, 10.2] | 0.0 [0.0, 0.0] | 2.2 [0.9, 3.6] | 11.4 [11.0, 11.9] |
| `tgs-lcm-k3-delay0` | 96.4 [94.7, 98.0] | 0.2 [0.0, 0.7] | 3.1 [1.6, 4.9] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.7] | 16.7 [16.1, 17.4] |
| `tgs-lcm-k3-soft0.5` | 93.1 [90.7, 95.3] | 0.4 [0.0, 1.1] | 4.4 [2.7, 6.4] | 0.0 [0.0, 0.0] | 2.0 [0.9, 3.3] | 11.9 [11.5, 12.4] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `tgs-lcm-k3-delay0` | pair | both present | +12.1 [+10.1, +14.1] |
| `tgs-lcm-k3-delay0` | pair | merged | -1.0 [-1.6, -0.4] |
| `tgs-lcm-k3-delay0` | pair | duplicated | -1.6 [-2.2, -1.0] |
| `tgs-lcm-k3-delay0` | pair | one missing: other unrecognizable | -5.5 [-7.0, -4.0] |
| `tgs-lcm-k3-delay0` | pair | one missing: other not drawn | -2.6 [-3.7, -1.6] |
| `tgs-lcm-k3-delay0` | pair | neither | -0.9 [-1.4, -0.5] |
| `tgs-lcm-k3-delay0` | pair | safety-flagged | -0.4 [-0.8, -0.0] |
| `tgs-lcm-k3-delay0` | pair | face area | +8.4 [+8.1, +8.7] |
| `tgs-lcm-k3-soft0.5` | pair | both present | +5.4 [+3.5, +7.1] |
| `tgs-lcm-k3-soft0.5` | pair | merged | -0.7 [-1.3, -0.1] |
| `tgs-lcm-k3-soft0.5` | pair | one missing: other unrecognizable | -2.1 [-3.7, -0.5] |
| `tgs-lcm-k3-soft0.5` | pair | one missing: other not drawn | -1.8 [-2.7, -1.0] |
| `tgs-lcm-k3-delay0` | single | recognized | +6.7 [+4.0, +9.6] |
| `tgs-lcm-k3-delay0` | single | unrecognized | -4.7 [-7.1, -2.4] |
| `tgs-lcm-k3-delay0` | single | safety-flagged | -2.0 [-3.6, -0.7] |
| `tgs-lcm-k3-delay0` | single | face area | +5.3 [+4.8, +5.9] |
| `tgs-lcm-k3-soft0.5` | single | recognized | +3.3 [+0.2, +6.4] |
| `tgs-lcm-k3-soft0.5` | single | unrecognized | -3.3 [-5.8, -0.9] |
| `tgs-lcm-k3-soft0.5` | single | face area | +0.5 [+0.3, +0.8] |

