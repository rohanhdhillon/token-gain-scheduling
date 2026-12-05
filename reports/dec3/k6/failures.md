# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k6-cfg1-delay1` | 72.7 [70.9, 74.6] | 1.9 [1.4, 2.5] | 0.8 [0.5, 1.2] | 7.8 [6.7, 8.9] | 15.1 [13.6, 16.5] | 0.7 [0.4, 1.1] | 0.8 [0.5, 1.1] | 0.2 [0.0, 0.5] | 18.1 [17.8, 18.3] | 0.018 | 192 / 372 |
| `tgs-lcm-k6-delay2` | 81.7 [80.2, 83.3] | 1.6 [1.1, 2.1] | 1.0 [0.6, 1.5] | 9.9 [8.7, 11.2] | 4.9 [4.0, 5.7] | 0.4 [0.1, 0.6] | 0.3 [0.1, 0.5] | 0.2 [0.0, 0.5] | 16.4 [16.2, 16.5] | 0.019 | 178 / 206 |
| `tgs-lcm-k6-soft0.5` | 77.7 [76.0, 79.4] | 1.8 [1.3, 2.4] | 0.6 [0.3, 1.0] | 6.3 [5.4, 7.3] | 12.4 [11.0, 13.7] | 0.6 [0.3, 1.0] | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.1] | 18.2 [18.0, 18.4] | 0.021 | 173 / 295 |
| `tgs-lcm-k6-soft0.5x2` | 86.3 [84.9, 87.8] | 0.9 [0.5, 1.3] | 1.5 [1.0, 2.0] | 8.7 [7.6, 9.8] | 1.8 [1.3, 2.4] | 0.6 [0.3, 0.9] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.4] | 16.2 [16.1, 16.4] | 0.018 | 123 / 161 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k6-cfg1-delay1` | 97.1 [95.6, 98.4] | 0.2 [0.0, 0.7] | 2.0 [0.9, 3.3] | 0.0 [0.0, 0.0] | 0.7 [0.0, 1.6] | 13.3 [12.9, 13.8] |
| `tgs-lcm-k6-delay2` | 94.0 [91.6, 96.0] | 0.0 [0.0, 0.0] | 4.7 [2.9, 6.7] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.7] | 10.8 [10.4, 11.2] |
| `tgs-lcm-k6-soft0.5` | 95.3 [93.3, 97.1] | 0.4 [0.0, 1.1] | 2.9 [1.6, 4.4] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 13.5 [13.0, 14.0] |
| `tgs-lcm-k6-soft0.5x2` | 96.0 [94.2, 97.6] | 0.9 [0.2, 1.8] | 3.1 [1.6, 4.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 11.5 [11.2, 12.0] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `tgs-lcm-k6-delay2` | pair | both present | +9.0 [+6.9, +11.2] |
| `tgs-lcm-k6-delay2` | pair | one missing: other unrecognizable | +2.1 [+0.5, +3.7] |
| `tgs-lcm-k6-delay2` | pair | one missing: other not drawn | -10.2 [-11.7, -8.8] |
| `tgs-lcm-k6-delay2` | pair | no face | -0.5 [-1.0, -0.1] |
| `tgs-lcm-k6-delay2` | pair | face area | -1.7 [-1.9, -1.5] |
| `tgs-lcm-k6-soft0.5` | pair | both present | +5.0 [+3.1, +6.8] |
| `tgs-lcm-k6-soft0.5` | pair | one missing: other unrecognizable | -1.5 [-2.9, -0.0] |
| `tgs-lcm-k6-soft0.5` | pair | one missing: other not drawn | -2.7 [-4.2, -1.1] |
| `tgs-lcm-k6-soft0.5` | pair | safety-flagged | -0.2 [-0.4, -0.0] |
| `tgs-lcm-k6-soft0.5x2` | pair | both present | +13.7 [+11.6, +15.8] |
| `tgs-lcm-k6-soft0.5x2` | pair | merged | -1.0 [-1.7, -0.3] |
| `tgs-lcm-k6-soft0.5x2` | pair | duplicated | +0.7 [+0.1, +1.3] |
| `tgs-lcm-k6-soft0.5x2` | pair | one missing: other not drawn | -13.3 [-14.7, -11.7] |
| `tgs-lcm-k6-soft0.5x2` | pair | no face | -0.8 [-1.1, -0.5] |
| `tgs-lcm-k6-soft0.5x2` | pair | face area | -1.9 [-2.0, -1.7] |
| `tgs-lcm-k6-delay2` | single | recognized | -3.1 [-5.3, -0.9] |
| `tgs-lcm-k6-delay2` | single | unrecognized | +2.7 [+0.9, +4.7] |
| `tgs-lcm-k6-delay2` | single | face area | -2.5 [-2.8, -2.1] |
| `tgs-lcm-k6-soft0.5x2` | single | face area | -1.8 [-2.1, -1.5] |

