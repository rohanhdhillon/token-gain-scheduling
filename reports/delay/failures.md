# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 80.1 [78.6, 81.8] | 1.7 [1.2, 2.3] | 0.9 [0.5, 1.3] | 7.1 [6.0, 8.1] | 9.1 [7.9, 10.3] | 0.6 [0.3, 0.9] | 0.3 [0.1, 0.5] | 0.2 [0.0, 0.4] | 17.6 [17.4, 17.8] | 0.022 | 163 / 252 |
| `d-lcm-k4-cfg1.5-delay1` | 80.8 [79.2, 82.4] | 1.7 [1.2, 2.3] | 1.2 [0.8, 1.7] | 5.4 [4.5, 6.3] | 10.2 [9.0, 11.4] | 0.5 [0.3, 0.9] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 16.8 [16.6, 17.0] | 0.017 | 165 / 243 |
| `tgs-lcm-k4-delay2` | 71.5 [69.7, 73.5] | 2.7 [2.1, 3.4] | 2.4 [1.8, 3.1] | 15.9 [14.3, 17.4] | 4.6 [3.8, 5.5] | 2.4 [1.8, 3.0] | 0.0 [0.0, 0.0] | 0.5 [0.2, 0.8] | 16.2 [16.0, 16.3] | 0.012 | 270 / 295 |
| `tgs-lcm-k4-nodelay` | 91.0 [89.8, 92.2] | 0.5 [0.3, 0.9] | 0.3 [0.1, 0.5] | 5.1 [4.3, 6.1] | 2.6 [2.0, 3.3] | 0.4 [0.1, 0.6] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] | 25.6 [25.3, 25.9] | 0.015 | 69 / 120 |
| `tgs-lcm-k4-ramp` | 76.5 [74.7, 78.2] | 2.1 [1.5, 2.7] | 1.9 [1.4, 2.4] | 14.0 [12.5, 15.5] | 3.3 [2.6, 4.0] | 2.0 [1.5, 2.6] | 0.0 [0.0, 0.0] | 0.3 [0.1, 0.5] | 16.3 [16.1, 16.5] | 0.014 | 235 / 233 |
| `tgs-lcm-k4-ramp_v` | 80.5 [78.8, 82.1] | 2.0 [1.4, 2.5] | 2.1 [1.5, 2.7] | 10.8 [9.5, 12.1] | 3.4 [2.7, 4.2] | 0.8 [0.5, 1.1] | 0.0 [0.0, 0.1] | 0.4 [0.1, 0.6] | 16.2 [16.0, 16.3] | 0.024 | 158 / 246 |
| `tgs-lcm-k4-soft0.25` | 81.6 [80.0, 83.2] | 1.8 [1.2, 2.4] | 0.8 [0.4, 1.1] | 7.5 [6.4, 8.6] | 7.1 [6.0, 8.2] | 0.9 [0.5, 1.3] | 0.1 [0.0, 0.2] | 0.3 [0.1, 0.5] | 17.6 [17.4, 17.8] | 0.020 | 167 / 211 |
| `tgs-lcm-k4-soft0.5` | 84.9 [83.3, 86.3] | 1.3 [0.8, 1.8] | 1.4 [0.9, 1.9] | 6.6 [5.6, 7.6] | 4.9 [4.1, 5.9] | 0.8 [0.5, 1.1] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 17.8 [17.6, 18.0] | 0.022 | 124 / 189 |
| `tgs-lcm-k4-soft0.75` | 88.9 [87.6, 90.2] | 1.0 [0.6, 1.5] | 1.0 [0.5, 1.4] | 5.4 [4.4, 6.3] | 3.4 [2.6, 4.1] | 0.2 [0.0, 0.5] | 0.0 [0.0, 0.1] | 0.2 [0.0, 0.4] | 19.2 [19.0, 19.4] | 0.018 | 117 / 118 |
| `tgs-lcm-k4-soft_k0.5` | 80.6 [78.9, 82.2] | 1.7 [1.2, 2.2] | 0.6 [0.3, 1.0] | 5.2 [4.3, 6.1] | 11.0 [9.7, 12.4] | 0.6 [0.3, 1.0] | 0.1 [0.0, 0.2] | 0.2 [0.0, 0.4] | 19.9 [19.6, 20.1] | 0.020 | 260 / 147 |
| `tgs-lcm-k4-soft_v0.5` | 84.1 [82.5, 85.6] | 0.8 [0.4, 1.1] | 1.0 [0.6, 1.5] | 7.0 [5.9, 8.1] | 5.9 [5.0, 6.9] | 0.6 [0.3, 1.0] | 0.3 [0.1, 0.5] | 0.3 [0.1, 0.5] | 18.0 [17.8, 18.2] | 0.018 | 122 / 203 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 95.1 [93.1, 96.9] | 0.2 [0.0, 0.7] | 3.3 [1.8, 5.1] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.4 [12.0, 12.9] |
| `d-lcm-k4-cfg1.5-delay1` | 95.6 [93.6, 97.3] | 0.7 [0.0, 1.6] | 2.9 [1.6, 4.7] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 11.7 [11.3, 12.2] |
| `tgs-lcm-k4-delay2` | 89.3 [86.2, 92.0] | 0.2 [0.0, 0.7] | 8.7 [6.2, 11.3] | 0.4 [0.0, 1.1] | 1.3 [0.4, 2.4] | 10.4 [10.0, 10.9] |
| `tgs-lcm-k4-nodelay` | 97.1 [95.6, 98.4] | 0.2 [0.0, 0.7] | 2.4 [1.1, 4.0] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.7] | 17.0 [16.4, 17.6] |
| `tgs-lcm-k4-ramp` | 90.2 [87.6, 92.7] | 0.0 [0.0, 0.0] | 8.2 [5.8, 10.7] | 0.7 [0.0, 1.6] | 0.9 [0.2, 1.8] | 10.5 [10.0, 11.0] |
| `tgs-lcm-k4-ramp_v` | 91.1 [88.4, 93.6] | 0.0 [0.0, 0.0] | 7.1 [4.9, 9.3] | 0.0 [0.0, 0.0] | 1.8 [0.7, 3.1] | 10.4 [10.0, 10.9] |
| `tgs-lcm-k4-soft0.25` | 93.8 [91.5, 96.0] | 0.7 [0.0, 1.6] | 4.2 [2.4, 6.2] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.4 [11.9, 12.8] |
| `tgs-lcm-k4-soft0.5` | 96.4 [94.7, 98.0] | 0.4 [0.0, 1.1] | 2.2 [1.1, 3.8] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 12.5 [12.1, 13.0] |
| `tgs-lcm-k4-soft0.75` | 97.6 [96.0, 98.9] | 0.2 [0.0, 0.7] | 2.2 [1.1, 3.8] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 13.4 [13.0, 13.9] |
| `tgs-lcm-k4-soft_k0.5` | 96.2 [94.4, 97.8] | 0.4 [0.0, 1.1] | 3.3 [1.8, 5.1] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 14.6 [14.1, 15.1] |
| `tgs-lcm-k4-soft_v0.5` | 96.0 [94.0, 97.8] | 0.4 [0.0, 1.1] | 3.1 [1.6, 4.9] | 0.0 [0.0, 0.0] | 0.4 [0.0, 1.1] | 12.9 [12.5, 13.4] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -1.7 [-2.9, -0.5] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -0.8 [-0.9, -0.7] |
| `tgs-lcm-k4-delay2` | pair | both present | -8.6 [-10.9, -6.4] |
| `tgs-lcm-k4-delay2` | pair | merged | +1.0 [+0.2, +1.8] |
| `tgs-lcm-k4-delay2` | pair | duplicated | +1.5 [+0.7, +2.3] |
| `tgs-lcm-k4-delay2` | pair | one missing: other unrecognizable | +8.8 [+7.0, +10.5] |
| `tgs-lcm-k4-delay2` | pair | one missing: other not drawn | -4.5 [-5.8, -3.2] |
| `tgs-lcm-k4-delay2` | pair | neither | +1.8 [+1.1, +2.5] |
| `tgs-lcm-k4-delay2` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-delay2` | pair | face area | -1.4 [-1.6, -1.2] |
| `tgs-lcm-k4-nodelay` | pair | both present | +10.9 [+8.9, +12.8] |
| `tgs-lcm-k4-nodelay` | pair | merged | -1.2 [-1.8, -0.6] |
| `tgs-lcm-k4-nodelay` | pair | duplicated | -0.6 [-1.1, -0.2] |
| `tgs-lcm-k4-nodelay` | pair | one missing: other unrecognizable | -2.0 [-3.3, -0.7] |
| `tgs-lcm-k4-nodelay` | pair | one missing: other not drawn | -6.5 [-7.8, -5.1] |
| `tgs-lcm-k4-nodelay` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-nodelay` | pair | face area | +8.0 [+7.7, +8.3] |
| `tgs-lcm-k4-ramp` | pair | both present | -3.7 [-5.9, -1.6] |
| `tgs-lcm-k4-ramp` | pair | duplicated | +1.0 [+0.3, +1.6] |
| `tgs-lcm-k4-ramp` | pair | one missing: other unrecognizable | +6.9 [+5.3, +8.6] |
| `tgs-lcm-k4-ramp` | pair | one missing: other not drawn | -5.8 [-7.1, -4.5] |
| `tgs-lcm-k4-ramp` | pair | neither | +1.5 [+0.8, +2.1] |
| `tgs-lcm-k4-ramp` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-ramp` | pair | face area | -1.3 [-1.4, -1.1] |
| `tgs-lcm-k4-ramp_v` | pair | duplicated | +1.2 [+0.5, +1.9] |
| `tgs-lcm-k4-ramp_v` | pair | one missing: other unrecognizable | +3.8 [+2.3, +5.2] |
| `tgs-lcm-k4-ramp_v` | pair | one missing: other not drawn | -5.7 [-6.9, -4.5] |
| `tgs-lcm-k4-ramp_v` | pair | face area | -1.4 [-1.6, -1.3] |
| `tgs-lcm-k4-soft0.25` | pair | both present | +1.5 [+0.0, +2.9] |
| `tgs-lcm-k4-soft0.25` | pair | one missing: other not drawn | -2.0 [-3.0, -1.1] |
| `tgs-lcm-k4-soft0.5` | pair | both present | +4.7 [+2.8, +6.6] |
| `tgs-lcm-k4-soft0.5` | pair | one missing: other not drawn | -4.2 [-5.4, -2.9] |
| `tgs-lcm-k4-soft0.5` | pair | face area | +0.2 [+0.1, +0.3] |
| `tgs-lcm-k4-soft0.75` | pair | both present | +8.8 [+6.8, +10.8] |
| `tgs-lcm-k4-soft0.75` | pair | merged | -0.7 [-1.4, -0.1] |
| `tgs-lcm-k4-soft0.75` | pair | one missing: other unrecognizable | -1.7 [-3.0, -0.5] |
| `tgs-lcm-k4-soft0.75` | pair | one missing: other not drawn | -5.8 [-7.2, -4.4] |
| `tgs-lcm-k4-soft0.75` | pair | face area | +1.6 [+1.4, +1.8] |
| `tgs-lcm-k4-soft_k0.5` | pair | one missing: other unrecognizable | -1.9 [-3.2, -0.5] |
| `tgs-lcm-k4-soft_k0.5` | pair | one missing: other not drawn | +1.9 [+0.2, +3.5] |
| `tgs-lcm-k4-soft_k0.5` | pair | face area | +2.3 [+2.1, +2.5] |
| `tgs-lcm-k4-soft_v0.5` | pair | both present | +3.9 [+1.8, +5.9] |
| `tgs-lcm-k4-soft_v0.5` | pair | merged | -1.0 [-1.6, -0.3] |
| `tgs-lcm-k4-soft_v0.5` | pair | one missing: other not drawn | -3.2 [-4.7, -1.8] |
| `tgs-lcm-k4-soft_v0.5` | pair | face area | +0.4 [+0.2, +0.6] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.7 [-0.9, -0.5] |
| `tgs-lcm-k4-delay2` | single | recognized | -5.8 [-8.9, -2.7] |
| `tgs-lcm-k4-delay2` | single | unrecognized | +5.3 [+2.9, +8.0] |
| `tgs-lcm-k4-delay2` | single | face area | -2.0 [-2.4, -1.6] |
| `tgs-lcm-k4-nodelay` | single | face area | +4.6 [+4.1, +5.0] |
| `tgs-lcm-k4-ramp` | single | recognized | -4.9 [-8.2, -1.8] |
| `tgs-lcm-k4-ramp` | single | unrecognized | +4.9 [+2.2, +7.8] |
| `tgs-lcm-k4-ramp` | single | face area | -1.9 [-2.3, -1.6] |
| `tgs-lcm-k4-ramp_v` | single | recognized | -4.0 [-6.5, -1.8] |
| `tgs-lcm-k4-ramp_v` | single | unrecognized | +3.8 [+1.8, +6.0] |
| `tgs-lcm-k4-ramp_v` | single | face area | -2.0 [-2.3, -1.7] |
| `tgs-lcm-k4-soft0.75` | single | recognized | +2.4 [+0.2, +4.7] |
| `tgs-lcm-k4-soft0.75` | single | safety-flagged | -1.3 [-2.4, -0.4] |
| `tgs-lcm-k4-soft0.75` | single | face area | +1.0 [+0.7, +1.3] |
| `tgs-lcm-k4-soft_k0.5` | single | safety-flagged | -1.3 [-2.4, -0.4] |
| `tgs-lcm-k4-soft_k0.5` | single | face area | +2.2 [+1.8, +2.5] |
| `tgs-lcm-k4-soft_v0.5` | single | face area | +0.5 [+0.2, +0.9] |

