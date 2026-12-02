# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 93.3 [92.2, 94.3] | 0.7 [0.4, 1.1] | 0.2 [0.0, 0.4] | 2.3 [1.7, 2.9] | 3.1 [2.5, 3.9] | 0.3 [0.1, 0.5] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 21.1 [20.8, 21.3] | 0.009 | 59 / 80 |
| `c-lcm-k4-cfg1-delay1` | 80.1 [78.4, 81.7] | 1.7 [1.2, 2.3] | 0.9 [0.5, 1.3] | 7.1 [6.0, 8.1] | 9.1 [8.0, 10.3] | 0.6 [0.3, 1.0] | 0.3 [0.1, 0.5] | 0.2 [0.0, 0.4] | 17.5 [17.4, 17.7] | 0.022 | 163 / 252 |
| `tgs-lcm-k4-nodelay` | 91.0 [89.8, 92.2] | 0.5 [0.3, 0.9] | 0.3 [0.1, 0.5] | 5.1 [4.2, 6.1] | 2.6 [2.0, 3.3] | 0.4 [0.1, 0.6] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 25.5 [25.2, 25.8] | 0.015 | 69 / 120 |
| `tgs-lcm-k4-soft0.5` | 84.9 [83.4, 86.4] | 1.3 [0.8, 1.8] | 1.4 [1.0, 1.9] | 6.6 [5.5, 7.7] | 4.9 [4.0, 5.9] | 0.8 [0.4, 1.2] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 17.7 [17.6, 17.9] | 0.022 | 124 / 189 |
| `tgs-lcm-k4-soft0.75` | 88.9 [87.5, 90.2] | 1.0 [0.6, 1.5] | 1.0 [0.6, 1.4] | 5.4 [4.4, 6.3] | 3.4 [2.6, 4.1] | 0.2 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.2 [0.0, 0.4] | 19.1 [18.9, 19.3] | 0.018 | 117 / 118 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 98.2 [96.9, 99.3] | 0.2 [0.0, 0.7] | 1.3 [0.4, 2.4] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.7] | 13.2 [12.7, 13.8] |
| `c-lcm-k4-cfg1-delay1` | 95.1 [92.9, 97.1] | 0.2 [0.0, 0.7] | 3.3 [1.8, 5.1] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.7] | 12.4 [11.9, 12.8] |
| `tgs-lcm-k4-nodelay` | 97.1 [95.6, 98.4] | 0.2 [0.0, 0.7] | 2.4 [1.1, 3.8] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.7] | 16.9 [16.2, 17.4] |
| `tgs-lcm-k4-soft0.5` | 96.4 [94.7, 98.0] | 0.4 [0.0, 1.1] | 2.2 [0.9, 3.6] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 12.5 [12.0, 13.0] |
| `tgs-lcm-k4-soft0.75` | 97.6 [96.0, 98.9] | 0.2 [0.0, 0.7] | 2.2 [0.9, 3.6] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 13.3 [12.9, 13.8] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `c-lcm-k4-cfg1-delay1` | pair | both present | -13.2 [-15.0, -11.5] |
| `c-lcm-k4-cfg1-delay1` | pair | merged | +1.0 [+0.4, +1.7] |
| `c-lcm-k4-cfg1-delay1` | pair | duplicated | +0.7 [+0.3, +1.2] |
| `c-lcm-k4-cfg1-delay1` | pair | one missing: other unrecognizable | +4.8 [+3.7, +6.0] |
| `c-lcm-k4-cfg1-delay1` | pair | one missing: other not drawn | +6.0 [+4.7, +7.3] |
| `c-lcm-k4-cfg1-delay1` | pair | no face | +0.3 [+0.1, +0.5] |
| `c-lcm-k4-cfg1-delay1` | pair | face area | -3.5 [-3.8, -3.3] |
| `tgs-lcm-k4-nodelay` | pair | both present | -2.3 [-3.8, -0.9] |
| `tgs-lcm-k4-nodelay` | pair | one missing: other unrecognizable | +2.9 [+1.7, +3.9] |
| `tgs-lcm-k4-nodelay` | pair | face area | +4.5 [+4.2, +4.7] |
| `tgs-lcm-k4-soft0.5` | pair | both present | -8.5 [-10.2, -6.8] |
| `tgs-lcm-k4-soft0.5` | pair | duplicated | +1.2 [+0.7, +1.8] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other unrecognizable | +4.3 [+3.2, +5.5] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | +1.8 [+0.7, +3.0] |
| `tgs-lcm-k4-soft0.5` | pair | neither | +0.5 [+0.1, +1.0] |
| `tgs-lcm-k4-soft0.5` | pair | face area | -3.3 [-3.5, -3.1] |
| `tgs-lcm-k4-soft0.75` | pair | both present | -4.4 [-6.0, -2.9] |
| `tgs-lcm-k4-soft0.75` | pair | duplicated | +0.8 [+0.3, +1.2] |
| `tgs-lcm-k4-soft0.75` | pair | one missing: other unrecognizable | +3.1 [+2.1, +4.1] |
| `tgs-lcm-k4-soft0.75` | pair | face area | -1.9 [-2.2, -1.7] |
| `c-lcm-k4-cfg1-delay1` | single | recognized | -3.1 [-5.3, -1.1] |
| `c-lcm-k4-cfg1-delay1` | single | unrecognized | +2.0 [+0.7, +3.8] |
| `c-lcm-k4-cfg1-delay1` | single | face area | -0.9 [-1.2, -0.6] |
| `tgs-lcm-k4-nodelay` | single | face area | +3.6 [+3.2, +4.0] |
| `tgs-lcm-k4-soft0.5` | single | face area | -0.7 [-1.1, -0.4] |

