# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k8-cfg1-delay2` | 78.8 [77.1, 80.5] | 2.0 [1.4, 2.6] | 1.2 [0.8, 1.7] | 8.4 [7.3, 9.6] | 7.9 [6.8, 9.1] | 0.7 [0.4, 1.0] | 0.6 [0.3, 1.0] | 0.3 [0.1, 0.5] | 16.8 [16.7, 17.0] | 0.019 | 181 / 251 |
| `d-lcm-k8-cfg1.5-delay2` | 82.3 [80.7, 83.9] | 1.6 [1.1, 2.1] | 1.0 [0.6, 1.5] | 4.8 [3.9, 5.7] | 7.9 [6.8, 9.0] | 0.7 [0.4, 1.1] | 1.5 [1.0, 2.1] | 0.1 [0.0, 0.3] | 16.2 [16.0, 16.4] | 0.017 | 163 / 174 |
| `tgs-lcm-k8-delay1` | 66.6 [64.8, 68.6] | 2.3 [1.7, 2.9] | 0.8 [0.4, 1.1] | 7.6 [6.5, 8.7] | 20.4 [18.8, 22.0] | 1.0 [0.6, 1.5] | 1.3 [0.8, 1.7] | 0.1 [0.0, 0.3] | 18.3 [18.0, 18.5] | 0.019 | 202 / 482 |
| `tgs-lcm-k8-delay3` | 81.5 [80.0, 83.1] | 1.8 [1.3, 2.4] | 2.0 [1.5, 2.7] | 11.5 [10.2, 12.8] | 2.4 [1.8, 3.0] | 0.6 [0.3, 0.9] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.4] | 15.7 [15.6, 15.9] | 0.019 | 190 / 200 |
| `tgs-lcm-k8-k1.5` | 65.5 [63.4, 67.4] | 1.9 [1.4, 2.5] | 9.0 [7.8, 10.1] | 8.8 [7.7, 10.1] | 12.3 [10.9, 13.7] | 1.1 [0.7, 1.6] | 1.2 [0.8, 1.7] | 0.1 [0.0, 0.3] | 16.8 [16.6, 17.0] | 0.028 | 144 / 561 |
| `tgs-lcm-k8-ramp` | 81.8 [80.2, 83.3] | 1.3 [0.8, 1.8] | 0.9 [0.5, 1.3] | 8.7 [7.6, 9.8] | 6.7 [5.6, 7.7] | 0.4 [0.2, 0.7] | 0.2 [0.0, 0.5] | 0.1 [0.0, 0.3] | 16.9 [16.7, 17.1] | 0.021 | 157 / 228 |
| `tgs-lcm-k8-soft0.5` | 85.0 [83.6, 86.6] | 1.7 [1.2, 2.3] | 0.9 [0.5, 1.3] | 7.1 [6.0, 8.2] | 4.2 [3.3, 5.0] | 0.7 [0.4, 1.0] | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.0] | 16.6 [16.5, 16.8] | 0.017 | 111 / 195 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k8-cfg1-delay2` | 94.9 [92.7, 96.7] | 0.2 [0.0, 0.7] | 3.8 [2.2, 5.8] | 0.4 [0.0, 1.1] | 0.7 [0.0, 1.6] | 11.5 [11.1, 12.0] |
| `d-lcm-k8-cfg1.5-delay2` | 97.6 [96.0, 98.9] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 0.4 [0.0, 1.1] | 0.7 [0.0, 1.6] | 11.1 [10.7, 11.6] |
| `tgs-lcm-k8-delay1` | 97.3 [95.8, 98.7] | 0.4 [0.0, 1.1] | 1.8 [0.7, 3.1] | 0.0 [0.0, 0.0] | 0.4 [0.0, 1.1] | 14.1 [13.6, 14.6] |
| `tgs-lcm-k8-delay3` | 94.4 [92.2, 96.4] | 0.0 [0.0, 0.0] | 4.4 [2.7, 6.4] | 0.0 [0.0, 0.0] | 1.1 [0.2, 2.2] | 10.8 [10.4, 11.3] |
| `tgs-lcm-k8-k1.5` | 93.6 [91.1, 95.8] | 1.6 [0.4, 2.7] | 4.0 [2.2, 6.0] | 0.7 [0.0, 1.6] | 0.2 [0.0, 0.7] | 11.8 [11.4, 12.3] |
| `tgs-lcm-k8-ramp` | 97.3 [95.8, 98.7] | 0.0 [0.0, 0.0] | 2.4 [1.1, 4.0] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.7] | 11.6 [11.2, 12.0] |
| `tgs-lcm-k8-soft0.5` | 95.8 [93.8, 97.6] | 1.3 [0.4, 2.4] | 2.9 [1.6, 4.4] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 12.1 [11.7, 12.5] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k8-cfg1.5-delay2` | pair | both present | +3.5 [+1.7, +5.3] |
| `d-lcm-k8-cfg1.5-delay2` | pair | one missing: other unrecognizable | -3.6 [-4.9, -2.2] |
| `d-lcm-k8-cfg1.5-delay2` | pair | no face | +0.9 [+0.4, +1.5] |
| `d-lcm-k8-cfg1.5-delay2` | pair | face area | -0.7 [-0.8, -0.5] |
| `tgs-lcm-k8-delay1` | pair | both present | -12.2 [-14.6, -10.0] |
| `tgs-lcm-k8-delay1` | pair | one missing: other not drawn | +12.5 [+10.7, +14.3] |
| `tgs-lcm-k8-delay1` | pair | no face | +0.6 [+0.1, +1.2] |
| `tgs-lcm-k8-delay1` | pair | face area | +1.4 [+1.2, +1.6] |
| `tgs-lcm-k8-delay3` | pair | both present | +2.7 [+0.9, +4.6] |
| `tgs-lcm-k8-delay3` | pair | duplicated | +0.8 [+0.1, +1.5] |
| `tgs-lcm-k8-delay3` | pair | one missing: other unrecognizable | +3.0 [+1.5, +4.6] |
| `tgs-lcm-k8-delay3` | pair | one missing: other not drawn | -5.6 [-6.7, -4.4] |
| `tgs-lcm-k8-delay3` | pair | no face | -0.6 [-1.0, -0.3] |
| `tgs-lcm-k8-delay3` | pair | face area | -1.1 [-1.2, -1.0] |
| `tgs-lcm-k8-k1.5` | pair | both present | -13.3 [-15.1, -11.3] |
| `tgs-lcm-k8-k1.5` | pair | duplicated | +7.8 [+6.5, +9.0] |
| `tgs-lcm-k8-k1.5` | pair | one missing: other not drawn | +4.4 [+3.0, +5.7] |
| `tgs-lcm-k8-k1.5` | pair | no face | +0.6 [+0.2, +1.0] |
| `tgs-lcm-k8-ramp` | pair | both present | +2.9 [+1.4, +4.5] |
| `tgs-lcm-k8-ramp` | pair | merged | -0.7 [-1.4, -0.1] |
| `tgs-lcm-k8-ramp` | pair | one missing: other not drawn | -1.3 [-2.3, -0.2] |
| `tgs-lcm-k8-ramp` | pair | no face | -0.4 [-0.8, -0.1] |
| `tgs-lcm-k8-soft0.5` | pair | both present | +6.2 [+4.3, +8.2] |
| `tgs-lcm-k8-soft0.5` | pair | one missing: other not drawn | -3.8 [-5.0, -2.5] |
| `tgs-lcm-k8-soft0.5` | pair | safety-flagged | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k8-soft0.5` | pair | face area | -0.2 [-0.4, -0.0] |
| `d-lcm-k8-cfg1.5-delay2` | single | recognized | +2.7 [+0.4, +4.9] |
| `d-lcm-k8-cfg1.5-delay2` | single | unrecognized | -2.4 [-4.4, -0.7] |
| `d-lcm-k8-cfg1.5-delay2` | single | face area | -0.4 [-0.6, -0.2] |
| `tgs-lcm-k8-delay1` | single | recognized | +2.4 [+0.2, +4.7] |
| `tgs-lcm-k8-delay1` | single | unrecognized | -2.0 [-3.8, -0.2] |
| `tgs-lcm-k8-delay1` | single | face area | +2.6 [+2.2, +2.9] |
| `tgs-lcm-k8-delay3` | single | face area | -0.7 [-0.9, -0.5] |
| `tgs-lcm-k8-k1.5` | single | duplicated | +1.3 [+0.4, +2.4] |
| `tgs-lcm-k8-k1.5` | single | face area | +0.3 [+0.1, +0.5] |
| `tgs-lcm-k8-ramp` | single | recognized | +2.4 [+0.7, +4.4] |
| `tgs-lcm-k8-soft0.5` | single | face area | +0.5 [+0.3, +0.8] |

