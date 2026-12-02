# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k2-cfg1-delay0` | 85.8 [84.4, 87.2] | 0.7 [0.4, 1.1] | 0.6 [0.3, 0.9] | 10.7 [9.4, 12.1] | 1.6 [1.1, 2.2] | 0.5 [0.2, 0.7] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.1] | 25.7 [25.3, 26.0] | 0.011 | 109 / 193 |
| `d-lcm-k2-cfg1.5-delay0` | 80.9 [79.2, 82.5] | 1.0 [0.6, 1.4] | 0.8 [0.5, 1.2] | 11.7 [10.3, 13.0] | 4.5 [3.7, 5.4] | 1.1 [0.7, 1.5] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 25.4 [25.0, 25.7] | 0.018 | 187 / 209 |
| `tgs-lcm-k2-delay1` | 57.8 [55.7, 59.9] | 1.6 [1.1, 2.1] | 3.7 [2.9, 4.6] | 23.7 [22.0, 25.6] | 5.4 [4.5, 6.3] | 5.4 [4.5, 6.4] | 0.0 [0.0, 0.1] | 2.3 [1.7, 2.9] | 16.5 [16.3, 16.7] | 0.004 | 362 / 397 |
| `tgs-lcm-k2-soft0.5` | 65.5 [63.4, 67.4] | 1.3 [0.8, 1.8] | 3.1 [2.4, 3.9] | 21.5 [19.9, 23.3] | 3.3 [2.6, 4.0] | 3.8 [3.0, 4.6] | 0.0 [0.0, 0.0] | 1.5 [1.0, 2.0] | 16.7 [16.5, 16.9] | 0.010 | 285 / 359 |
| `tgs-lcm-k2-soft_v` | 63.7 [61.7, 65.6] | 1.0 [0.6, 1.5] | 2.5 [1.9, 3.2] | 23.5 [21.8, 25.3] | 3.2 [2.4, 3.9] | 3.7 [2.9, 4.5] | 0.1 [0.0, 0.2] | 2.3 [1.7, 2.9] | 17.1 [16.9, 17.3] | 0.013 | 272 / 394 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k2-cfg1-delay0` | 93.6 [91.3, 95.6] | 0.2 [0.0, 0.7] | 5.3 [3.3, 7.6] | 0.0 [0.0, 0.0] | 0.9 [0.0, 1.8] | 16.3 [15.5, 17.0] |
| `d-lcm-k2-cfg1.5-delay0` | 86.0 [82.7, 89.3] | 0.0 [0.0, 0.0] | 5.1 [3.1, 7.1] | 0.4 [0.0, 1.1] | 8.4 [6.0, 11.1] | 16.1 [15.4, 16.8] |
| `tgs-lcm-k2-delay1` | 74.4 [70.2, 78.2] | 0.0 [0.0, 0.0] | 17.8 [14.4, 21.3] | 2.0 [0.9, 3.3] | 5.8 [3.6, 8.0] | 10.0 [9.5, 10.5] |
| `tgs-lcm-k2-soft0.5` | 82.2 [78.4, 85.6] | 0.2 [0.0, 0.7] | 12.7 [9.8, 16.0] | 0.4 [0.0, 1.1] | 4.4 [2.7, 6.4] | 10.8 [10.4, 11.3] |
| `tgs-lcm-k2-soft_v` | 85.8 [82.4, 88.9] | 0.4 [0.0, 1.1] | 7.6 [5.1, 10.2] | 0.0 [0.0, 0.0] | 6.2 [4.0, 8.4] | 11.4 [10.8, 11.9] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k2-cfg1.5-delay0` | pair | both present | -4.9 [-6.5, -3.2] |
| `d-lcm-k2-cfg1.5-delay0` | pair | one missing: other not drawn | +2.9 [+2.0, +3.7] |
| `d-lcm-k2-cfg1.5-delay0` | pair | neither | +0.6 [+0.2, +1.1] |
| `d-lcm-k2-cfg1.5-delay0` | pair | face area | -0.3 [-0.4, -0.2] |
| `tgs-lcm-k2-delay1` | pair | both present | -28.0 [-30.3, -25.7] |
| `tgs-lcm-k2-delay1` | pair | merged | +0.9 [+0.2, +1.5] |
| `tgs-lcm-k2-delay1` | pair | duplicated | +3.1 [+2.3, +3.9] |
| `tgs-lcm-k2-delay1` | pair | one missing: other unrecognizable | +13.0 [+11.0, +15.1] |
| `tgs-lcm-k2-delay1` | pair | one missing: other not drawn | +3.8 [+2.7, +4.8] |
| `tgs-lcm-k2-delay1` | pair | neither | +5.0 [+4.0, +6.0] |
| `tgs-lcm-k2-delay1` | pair | safety-flagged | +2.3 [+1.6, +2.9] |
| `tgs-lcm-k2-delay1` | pair | face area | -9.2 [-9.5, -8.8] |
| `tgs-lcm-k2-soft0.5` | pair | both present | -20.3 [-22.6, -18.0] |
| `tgs-lcm-k2-soft0.5` | pair | merged | +0.5 [+0.0, +1.1] |
| `tgs-lcm-k2-soft0.5` | pair | duplicated | +2.5 [+1.8, +3.3] |
| `tgs-lcm-k2-soft0.5` | pair | one missing: other unrecognizable | +10.8 [+8.7, +12.8] |
| `tgs-lcm-k2-soft0.5` | pair | one missing: other not drawn | +1.6 [+0.8, +2.5] |
| `tgs-lcm-k2-soft0.5` | pair | neither | +3.4 [+2.5, +4.2] |
| `tgs-lcm-k2-soft0.5` | pair | safety-flagged | +1.5 [+1.0, +2.0] |
| `tgs-lcm-k2-soft0.5` | pair | face area | -9.0 [-9.3, -8.7] |
| `tgs-lcm-k2-soft_v` | pair | both present | -22.1 [-24.2, -19.9] |
| `tgs-lcm-k2-soft_v` | pair | duplicated | +1.9 [+1.3, +2.6] |
| `tgs-lcm-k2-soft_v` | pair | one missing: other unrecognizable | +12.8 [+10.8, +14.9] |
| `tgs-lcm-k2-soft_v` | pair | one missing: other not drawn | +1.5 [+0.7, +2.5] |
| `tgs-lcm-k2-soft_v` | pair | neither | +3.3 [+2.4, +4.1] |
| `tgs-lcm-k2-soft_v` | pair | safety-flagged | +2.3 [+1.7, +2.9] |
| `tgs-lcm-k2-soft_v` | pair | face area | -8.6 [-8.8, -8.3] |
| `d-lcm-k2-cfg1.5-delay0` | single | recognized | -7.6 [-10.9, -4.4] |
| `d-lcm-k2-cfg1.5-delay0` | single | safety-flagged | +7.6 [+5.1, +10.2] |
| `tgs-lcm-k2-delay1` | single | recognized | -19.1 [-23.3, -15.1] |
| `tgs-lcm-k2-delay1` | single | unrecognized | +12.4 [+8.9, +16.2] |
| `tgs-lcm-k2-delay1` | single | no face | +2.0 [+0.7, +3.3] |
| `tgs-lcm-k2-delay1` | single | safety-flagged | +4.9 [+2.9, +7.1] |
| `tgs-lcm-k2-delay1` | single | face area | -6.3 [-6.9, -5.6] |
| `tgs-lcm-k2-soft0.5` | single | recognized | -11.3 [-15.1, -7.6] |
| `tgs-lcm-k2-soft0.5` | single | unrecognized | +7.3 [+4.2, +10.4] |
| `tgs-lcm-k2-soft0.5` | single | safety-flagged | +3.6 [+1.6, +5.8] |
| `tgs-lcm-k2-soft0.5` | single | face area | -5.4 [-6.0, -4.9] |
| `tgs-lcm-k2-soft_v` | single | recognized | -7.8 [-11.3, -4.2] |
| `tgs-lcm-k2-soft_v` | single | safety-flagged | +5.3 [+3.1, +7.8] |
| `tgs-lcm-k2-soft_v` | single | face area | -4.9 [-5.3, -4.4] |

