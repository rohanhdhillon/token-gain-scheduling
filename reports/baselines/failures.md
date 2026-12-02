# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, fixed in advance. 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 93.3 [92.2, 94.3] | 0.7 [0.4, 1.1] | 0.2 [0.0, 0.4] | 2.3 [1.7, 2.9] | 3.1 [2.5, 3.9] | 0.3 [0.1, 0.5] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 21.1 [20.9, 21.4] | 0.009 | 59 / 80 |
| `b-dpmpp-k10-cfg5-delay2` | 94.7 [93.7, 95.6] | 0.5 [0.2, 0.8] | 0.3 [0.1, 0.5] | 2.0 [1.5, 2.7] | 2.4 [1.7, 3.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.3] | 21.8 [21.5, 22.0] | 0.008 | 51 / 62 |
| `b-dpmpp-k15-cfg5-delay3` | 94.6 [93.7, 95.6] | 0.6 [0.3, 0.9] | 0.3 [0.1, 0.5] | 2.1 [1.5, 2.7] | 2.0 [1.5, 2.7] | 0.2 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.3] | 21.8 [21.6, 22.1] | 0.008 | 50 / 60 |
| `b-dpmpp-k20-cfg5-delay4` | 94.6 [93.7, 95.6] | 0.5 [0.3, 0.9] | 0.2 [0.0, 0.4] | 2.0 [1.5, 2.7] | 2.4 [1.9, 3.1] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] | 0.1 [0.0, 0.2] | 21.8 [21.5, 22.0] | 0.008 | 52 / 63 |
| `c-lcm-k4-cfg1-delay1` | 80.0 [78.1, 81.5] | 1.7 [1.2, 2.3] | 1.1 [0.7, 1.6] | 7.1 [6.1, 8.2] | 9.1 [7.9, 10.4] | 0.6 [0.3, 0.9] | 0.3 [0.1, 0.5] | 0.1 [0.0, 0.2] | 17.6 [17.4, 17.8] | 0.021 | 166 / 255 |
| `c-lcm-k6-cfg1-delay1` | 73.0 [71.2, 74.8] | 1.7 [1.2, 2.3] | 0.8 [0.4, 1.1] | 7.8 [6.8, 9.0] | 15.1 [13.7, 16.6] | 0.6 [0.3, 0.9] | 0.8 [0.5, 1.2] | 0.2 [0.0, 0.4] | 18.1 [17.9, 18.4] | 0.019 | 195 / 366 |
| `c-lcm-k8-cfg1-delay2` | 79.2 [77.4, 80.9] | 2.1 [1.5, 2.7] | 1.3 [0.8, 1.8] | 8.0 [6.9, 9.2] | 7.7 [6.5, 8.9] | 0.8 [0.5, 1.2] | 0.5 [0.3, 0.9] | 0.4 [0.1, 0.6] | 16.9 [16.7, 17.0] | 0.019 | 176 / 245 |
| `d-lcm-k4-cfg1.5-delay1` | 80.8 [79.2, 82.5] | 1.7 [1.2, 2.2] | 1.3 [0.8, 1.7] | 5.2 [4.3, 6.2] | 10.3 [9.0, 11.6] | 0.5 [0.2, 0.8] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 16.8 [16.6, 17.0] | 0.016 | 164 / 244 |
| `d-lcm-k4-cfg2-delay1` | 74.2 [72.5, 76.0] | 3.0 [2.3, 3.7] | 1.8 [1.2, 2.3] | 6.6 [5.6, 7.6] | 13.1 [11.7, 14.5] | 0.8 [0.5, 1.2] | 0.6 [0.3, 0.9] | 0.0 [0.0, 0.0] | 15.8 [15.6, 16.0] | 0.017 | 211 / 327 |
| `d-lcm-k6-cfg1.5-delay1` | 75.0 [73.2, 76.9] | 1.6 [1.1, 2.2] | 0.9 [0.5, 1.3] | 3.4 [2.6, 4.1] | 15.7 [14.2, 17.2] | 0.8 [0.4, 1.2] | 2.4 [1.8, 3.0] | 0.2 [0.0, 0.4] | 17.0 [16.7, 17.2] | 0.015 | 179 / 298 |
| `d-lcm-k6-cfg2-delay1` | 72.9 [71.1, 74.8] | 1.6 [1.0, 2.1] | 0.3 [0.1, 0.6] | 3.7 [2.9, 4.6] | 17.1 [15.6, 18.8] | 1.0 [0.6, 1.4] | 3.2 [2.5, 4.0] | 0.1 [0.0, 0.3] | 16.0 [15.7, 16.2] | 0.015 | 196 / 306 |
| `d-lcm-k8-cfg1.5-delay2` | 82.5 [80.9, 84.1] | 1.5 [1.0, 2.0] | 1.0 [0.6, 1.4] | 4.9 [4.0, 5.9] | 7.6 [6.5, 8.7] | 0.8 [0.4, 1.1] | 1.6 [1.1, 2.1] | 0.1 [0.0, 0.2] | 16.2 [16.0, 16.4] | 0.017 | 165 / 166 |
| `d-lcm-k8-cfg2-delay2` | 78.6 [76.9, 80.3] | 1.4 [1.0, 1.9] | 1.1 [0.7, 1.6] | 4.8 [3.9, 5.7] | 11.7 [10.4, 13.1] | 1.0 [0.6, 1.5] | 1.3 [0.9, 1.8] | 0.0 [0.0, 0.0] | 15.5 [15.3, 15.7] | 0.015 | 178 / 243 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 98.2 [96.9, 99.3] | 0.2 [0.0, 0.7] | 1.3 [0.4, 2.4] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.7] | 13.1 [12.5, 13.7] |
| `b-dpmpp-k10-cfg5-delay2` | 96.9 [95.3, 98.4] | 0.9 [0.2, 1.8] | 1.3 [0.4, 2.4] | 0.2 [0.0, 0.7] | 0.7 [0.0, 1.6] | 13.6 [13.0, 14.2] |
| `b-dpmpp-k15-cfg5-delay3` | 97.8 [96.4, 99.1] | 0.2 [0.0, 0.7] | 1.1 [0.2, 2.2] | 0.2 [0.0, 0.7] | 0.7 [0.0, 1.6] | 13.6 [13.0, 14.2] |
| `b-dpmpp-k20-cfg5-delay4` | 98.4 [97.1, 99.6] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 0.0 [0.0, 0.0] | 0.2 [0.0, 0.7] | 13.7 [13.1, 14.3] |
| `c-lcm-k4-cfg1-delay1` | 95.8 [94.0, 97.6] | 0.2 [0.0, 0.7] | 2.7 [1.3, 4.2] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.2 [11.7, 12.7] |
| `c-lcm-k6-cfg1-delay1` | 96.7 [94.9, 98.2] | 0.2 [0.0, 0.7] | 2.2 [0.9, 3.8] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 13.2 [12.8, 13.7] |
| `c-lcm-k8-cfg1-delay2` | 94.2 [92.0, 96.4] | 0.4 [0.0, 1.1] | 4.2 [2.4, 6.2] | 0.4 [0.0, 1.1] | 0.7 [0.0, 1.6] | 11.4 [11.0, 11.9] |
| `d-lcm-k4-cfg1.5-delay1` | 95.6 [93.6, 97.3] | 0.7 [0.0, 1.6] | 2.9 [1.6, 4.4] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 11.4 [11.0, 11.8] |
| `d-lcm-k4-cfg2-delay1` | 94.0 [91.8, 96.0] | 1.1 [0.2, 2.0] | 3.1 [1.6, 4.9] | 0.0 [0.0, 0.0] | 1.8 [0.7, 3.1] | 10.9 [10.4, 11.3] |
| `d-lcm-k6-cfg1.5-delay1` | 98.0 [96.4, 99.1] | 0.4 [0.0, 1.1] | 1.1 [0.2, 2.2] | 0.0 [0.0, 0.0] | 0.4 [0.0, 1.1] | 12.5 [12.1, 13.0] |
| `d-lcm-k6-cfg2-delay1` | 95.1 [93.1, 96.9] | 0.9 [0.2, 1.8] | 2.2 [0.9, 3.6] | 0.4 [0.0, 1.1] | 1.3 [0.4, 2.7] | 11.8 [11.3, 12.2] |
| `d-lcm-k8-cfg1.5-delay2` | 96.9 [95.1, 98.4] | 0.0 [0.0, 0.0] | 2.0 [0.9, 3.3] | 0.4 [0.0, 1.1] | 0.7 [0.0, 1.6] | 11.0 [10.6, 11.4] |
| `d-lcm-k8-cfg2-delay2` | 96.0 [94.2, 97.8] | 0.2 [0.0, 0.7] | 2.2 [0.9, 3.8] | 0.7 [0.0, 1.6] | 0.9 [0.2, 1.8] | 10.7 [10.3, 11.2] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `b-dpmpp-k10-cfg5-delay2` | pair | both present | +1.4 [+0.3, +2.6] |
| `b-dpmpp-k10-cfg5-delay2` | pair | neither | -0.3 [-0.5, -0.1] |
| `b-dpmpp-k10-cfg5-delay2` | pair | face area | +0.6 [+0.5, +0.8] |
| `b-dpmpp-k15-cfg5-delay3` | pair | both present | +1.3 [+0.3, +2.3] |
| `b-dpmpp-k15-cfg5-delay3` | pair | one missing: other not drawn | -1.1 [-1.8, -0.4] |
| `b-dpmpp-k15-cfg5-delay3` | pair | face area | +0.7 [+0.6, +0.8] |
| `b-dpmpp-k20-cfg5-delay4` | pair | both present | +1.3 [+0.4, +2.2] |
| `b-dpmpp-k20-cfg5-delay4` | pair | face area | +0.6 [+0.5, +0.8] |
| `c-lcm-k4-cfg1-delay1` | pair | both present | -13.4 [-15.1, -11.5] |
| `c-lcm-k4-cfg1-delay1` | pair | merged | +1.0 [+0.4, +1.6] |
| `c-lcm-k4-cfg1-delay1` | pair | duplicated | +1.0 [+0.5, +1.5] |
| `c-lcm-k4-cfg1-delay1` | pair | one missing: other unrecognizable | +4.9 [+3.7, +6.0] |
| `c-lcm-k4-cfg1-delay1` | pair | one missing: other not drawn | +6.0 [+4.6, +7.3] |
| `c-lcm-k4-cfg1-delay1` | pair | no face | +0.3 [+0.1, +0.5] |
| `c-lcm-k4-cfg1-delay1` | pair | face area | -3.5 [-3.8, -3.3] |
| `c-lcm-k6-cfg1-delay1` | pair | both present | -20.4 [-22.3, -18.4] |
| `c-lcm-k6-cfg1-delay1` | pair | merged | +1.0 [+0.4, +1.6] |
| `c-lcm-k6-cfg1-delay1` | pair | duplicated | +0.6 [+0.2, +1.0] |
| `c-lcm-k6-cfg1-delay1` | pair | one missing: other unrecognizable | +5.6 [+4.4, +6.8] |
| `c-lcm-k6-cfg1-delay1` | pair | one missing: other not drawn | +12.0 [+10.4, +13.7] |
| `c-lcm-k6-cfg1-delay1` | pair | no face | +0.8 [+0.5, +1.2] |
| `c-lcm-k6-cfg1-delay1` | pair | face area | -3.0 [-3.2, -2.7] |
| `c-lcm-k8-cfg1-delay2` | pair | both present | -14.1 [-16.1, -12.3] |
| `c-lcm-k8-cfg1-delay2` | pair | merged | +1.4 [+0.7, +2.1] |
| `c-lcm-k8-cfg1-delay2` | pair | duplicated | +1.1 [+0.6, +1.6] |
| `c-lcm-k8-cfg1-delay2` | pair | one missing: other unrecognizable | +5.8 [+4.5, +7.0] |
| `c-lcm-k8-cfg1-delay2` | pair | one missing: other not drawn | +4.5 [+3.2, +5.8] |
| `c-lcm-k8-cfg1-delay2` | pair | neither | +0.5 [+0.1, +1.0] |
| `c-lcm-k8-cfg1-delay2` | pair | no face | +0.5 [+0.3, +0.9] |
| `c-lcm-k8-cfg1-delay2` | pair | face area | -4.3 [-4.5, -4.0] |
| `d-lcm-k4-cfg1.5-delay1` | pair | both present | -12.5 [-14.2, -10.7] |
| `d-lcm-k4-cfg1.5-delay1` | pair | merged | +1.0 [+0.4, +1.6] |
| `d-lcm-k4-cfg1.5-delay1` | pair | duplicated | +1.1 [+0.6, +1.6] |
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | +2.9 [+1.9, +4.0] |
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other not drawn | +7.2 [+5.8, +8.6] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -4.3 [-4.6, -4.1] |
| `d-lcm-k4-cfg2-delay1` | pair | both present | -19.1 [-21.0, -17.2] |
| `d-lcm-k4-cfg2-delay1` | pair | merged | +2.3 [+1.5, +3.0] |
| `d-lcm-k4-cfg2-delay1` | pair | duplicated | +1.6 [+1.0, +2.2] |
| `d-lcm-k4-cfg2-delay1` | pair | one missing: other unrecognizable | +4.3 [+3.2, +5.4] |
| `d-lcm-k4-cfg2-delay1` | pair | one missing: other not drawn | +9.9 [+8.5, +11.4] |
| `d-lcm-k4-cfg2-delay1` | pair | neither | +0.5 [+0.2, +1.0] |
| `d-lcm-k4-cfg2-delay1` | pair | no face | +0.6 [+0.3, +1.0] |
| `d-lcm-k4-cfg2-delay1` | pair | face area | -5.3 [-5.6, -5.0] |
| `d-lcm-k6-cfg1.5-delay1` | pair | both present | -18.3 [-20.2, -16.3] |
| `d-lcm-k6-cfg1.5-delay1` | pair | merged | +0.9 [+0.4, +1.5] |
| `d-lcm-k6-cfg1.5-delay1` | pair | duplicated | +0.7 [+0.3, +1.2] |
| `d-lcm-k6-cfg1.5-delay1` | pair | one missing: other unrecognizable | +1.1 [+0.2, +1.9] |
| `d-lcm-k6-cfg1.5-delay1` | pair | one missing: other not drawn | +12.6 [+11.0, +14.1] |
| `d-lcm-k6-cfg1.5-delay1` | pair | neither | +0.5 [+0.1, +0.9] |
| `d-lcm-k6-cfg1.5-delay1` | pair | no face | +2.4 [+1.8, +3.0] |
| `d-lcm-k6-cfg1.5-delay1` | pair | face area | -4.2 [-4.4, -3.9] |
| `d-lcm-k6-cfg2-delay1` | pair | both present | -20.4 [-22.4, -18.5] |
| `d-lcm-k6-cfg2-delay1` | pair | merged | +0.9 [+0.3, +1.4] |
| `d-lcm-k6-cfg2-delay1` | pair | one missing: other unrecognizable | +1.5 [+0.5, +2.4] |
| `d-lcm-k6-cfg2-delay1` | pair | one missing: other not drawn | +14.0 [+12.4, +15.6] |
| `d-lcm-k6-cfg2-delay1` | pair | neither | +0.7 [+0.2, +1.2] |
| `d-lcm-k6-cfg2-delay1` | pair | no face | +3.2 [+2.5, +3.9] |
| `d-lcm-k6-cfg2-delay1` | pair | face area | -5.2 [-5.5, -4.8] |
| `d-lcm-k8-cfg1.5-delay2` | pair | both present | -10.8 [-12.6, -9.1] |
| `d-lcm-k8-cfg1.5-delay2` | pair | merged | +0.8 [+0.2, +1.4] |
| `d-lcm-k8-cfg1.5-delay2` | pair | duplicated | +0.8 [+0.4, +1.2] |
| `d-lcm-k8-cfg1.5-delay2` | pair | one missing: other unrecognizable | +2.7 [+1.5, +3.7] |
| `d-lcm-k8-cfg1.5-delay2` | pair | one missing: other not drawn | +4.5 [+3.3, +5.8] |
| `d-lcm-k8-cfg1.5-delay2` | pair | neither | +0.5 [+0.1, +1.0] |
| `d-lcm-k8-cfg1.5-delay2` | pair | no face | +1.6 [+1.1, +2.1] |
| `d-lcm-k8-cfg1.5-delay2` | pair | face area | -4.9 [-5.2, -4.7] |
| `d-lcm-k8-cfg2-delay2` | pair | both present | -14.7 [-16.6, -12.9] |
| `d-lcm-k8-cfg2-delay2` | pair | merged | +0.7 [+0.2, +1.2] |
| `d-lcm-k8-cfg2-delay2` | pair | duplicated | +1.0 [+0.5, +1.4] |
| `d-lcm-k8-cfg2-delay2` | pair | one missing: other unrecognizable | +2.5 [+1.5, +3.5] |
| `d-lcm-k8-cfg2-delay2` | pair | one missing: other not drawn | +8.6 [+7.2, +10.1] |
| `d-lcm-k8-cfg2-delay2` | pair | neither | +0.7 [+0.3, +1.2] |
| `d-lcm-k8-cfg2-delay2` | pair | no face | +1.3 [+0.9, +1.8] |
| `d-lcm-k8-cfg2-delay2` | pair | face area | -5.7 [-6.0, -5.4] |
| `b-dpmpp-k10-cfg5-delay2` | single | face area | +0.5 [+0.2, +0.7] |
| `b-dpmpp-k15-cfg5-delay3` | single | face area | +0.5 [+0.2, +0.7] |
| `b-dpmpp-k20-cfg5-delay4` | single | face area | +0.6 [+0.5, +0.8] |
| `c-lcm-k4-cfg1-delay1` | single | recognized | -2.4 [-4.7, -0.4] |
| `c-lcm-k4-cfg1-delay1` | single | face area | -0.9 [-1.2, -0.6] |
| `c-lcm-k8-cfg1-delay2` | single | recognized | -4.0 [-6.2, -2.0] |
| `c-lcm-k8-cfg1-delay2` | single | unrecognized | +2.9 [+1.3, +4.7] |
| `c-lcm-k8-cfg1-delay2` | single | face area | -1.7 [-2.0, -1.3] |
| `d-lcm-k4-cfg1.5-delay1` | single | recognized | -2.7 [-4.7, -0.7] |
| `d-lcm-k4-cfg1.5-delay1` | single | unrecognized | +1.6 [+0.2, +3.1] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -1.7 [-2.1, -1.3] |
| `d-lcm-k4-cfg2-delay1` | single | recognized | -4.2 [-6.9, -2.0] |
| `d-lcm-k4-cfg2-delay1` | single | unrecognized | +1.8 [+0.2, +3.6] |
| `d-lcm-k4-cfg2-delay1` | single | safety-flagged | +1.6 [+0.4, +2.9] |
| `d-lcm-k4-cfg2-delay1` | single | face area | -2.2 [-2.6, -1.8] |
| `d-lcm-k6-cfg1.5-delay1` | single | face area | -0.6 [-0.9, -0.3] |
| `d-lcm-k6-cfg2-delay1` | single | recognized | -3.1 [-5.1, -1.1] |
| `d-lcm-k6-cfg2-delay1` | single | safety-flagged | +1.1 [+0.2, +2.2] |
| `d-lcm-k6-cfg2-delay1` | single | face area | -1.3 [-1.7, -1.0] |
| `d-lcm-k8-cfg1.5-delay2` | single | face area | -2.1 [-2.5, -1.7] |
| `d-lcm-k8-cfg2-delay2` | single | face area | -2.3 [-2.8, -1.9] |

