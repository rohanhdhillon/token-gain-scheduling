# Who is in the picture: failure modes

A face counts as a subject at FaceNet similarity ≥ **τ = 0.260**, the equal-error point on 444 single-subject images (EER 3.4%). 2655 cases per configuration; safety-flagged images are their own class. Cells are % of images with 95% case-bootstrap intervals. Face area is the % of the image covered by the largest detected face (the two largest for two subjects), over cases flagged in no configuration.

![Failure modes](failures.png)

## Two subjects

| Configuration | both present | merged | duplicated | one missing: other unrecognizable | one missing: other not drawn | neither | no face | safety-flagged | Face area | Leakage | Missing 1st / 2nd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 80.1 [78.6, 81.8] | 1.7 [1.2, 2.3] | 0.9 [0.5, 1.3] | 7.1 [6.0, 8.1] | 9.1 [7.9, 10.3] | 0.6 [0.3, 0.9] | 0.3 [0.1, 0.5] | 0.2 [0.0, 0.4] | 17.7 [17.5, 17.9] | 0.022 | 163 / 252 |
| `d-lcm-k4-cfg1.5-delay1` | 80.8 [79.2, 82.4] | 1.7 [1.2, 2.3] | 1.2 [0.8, 1.7] | 5.4 [4.5, 6.3] | 10.2 [9.0, 11.4] | 0.5 [0.3, 0.9] | 0.1 [0.0, 0.2] | 0.1 [0.0, 0.2] | 16.8 [16.7, 17.0] | 0.017 | 165 / 243 |
| `tgs-lcm-k4-g0.75` | 33.5 [31.6, 35.5] | 3.0 [2.3, 3.7] | 2.7 [2.0, 3.4] | 41.1 [39.0, 43.1] | 2.6 [2.0, 3.3] | 16.7 [15.2, 18.4] | 0.1 [0.0, 0.2] | 0.3 [0.1, 0.5] | 16.7 [16.5, 16.9] | -0.005 | 679 / 410 |
| `tgs-lcm-k4-g1.25` | 52.4 [50.3, 54.4] | 2.4 [1.8, 3.1] | 3.6 [2.9, 4.5] | 12.7 [11.3, 14.1] | 23.8 [22.0, 25.6] | 3.0 [2.3, 3.7] | 1.0 [0.5, 1.4] | 1.2 [0.7, 1.7] | 18.2 [18.0, 18.4] | 0.029 | 263 / 674 |
| `tgs-lcm-k4-g1.5_first` | 33.8 [31.8, 35.7] | 4.4 [3.5, 5.2] | 2.4 [1.8, 3.1] | 10.6 [9.4, 11.9] | 38.2 [36.1, 40.2] | 6.2 [5.3, 7.3] | 2.5 [1.9, 3.2] | 2.0 [1.4, 2.5] | 17.1 [16.8, 17.3] | 0.024 | 290 / 935 |
| `tgs-lcm-k4-k1.5` | 61.5 [59.5, 63.6] | 2.2 [1.6, 2.8] | 11.3 [10.0, 12.7] | 9.2 [8.0, 10.3] | 14.1 [12.6, 15.5] | 1.1 [0.7, 1.5] | 0.6 [0.4, 1.0] | 0.1 [0.0, 0.3] | 17.4 [17.2, 17.6] | 0.031 | 137 / 672 |
| `tgs-lcm-k4-k1.5_v0.75` | 52.1 [50.0, 54.2] | 1.9 [1.4, 2.5] | 10.4 [9.2, 11.7] | 24.0 [22.3, 25.7] | 7.7 [6.6, 8.8] | 3.6 [2.9, 4.4] | 0.1 [0.0, 0.3] | 0.1 [0.0, 0.2] | 16.9 [16.7, 17.1] | 0.019 | 288 / 684 |
| `tgs-lcm-k4-k2` | 39.5 [37.5, 41.5] | 2.9 [2.2, 3.5] | 29.7 [27.8, 31.6] | 10.0 [8.8, 11.2] | 14.4 [13.0, 15.8] | 2.9 [2.2, 3.5] | 0.7 [0.4, 1.1] | 0.0 [0.0, 0.0] | 17.2 [17.0, 17.5] | 0.079 | 120 / 1136 |
| `tgs-lcm-k4-k2_first` | 59.5 [57.5, 61.6] | 2.1 [1.5, 2.7] | 6.8 [5.8, 7.9] | 13.2 [11.8, 14.6] | 14.4 [12.9, 15.9] | 2.7 [2.0, 3.4] | 1.1 [0.7, 1.6] | 0.2 [0.0, 0.4] | 17.0 [16.8, 17.3] | 0.040 | 163 / 642 |
| `tgs-lcm-k4-v0.5` | 10.8 [9.6, 12.1] | 1.6 [1.1, 2.2] | 2.9 [2.2, 3.6] | 41.7 [39.6, 43.8] | 1.6 [1.1, 2.1] | 40.8 [38.8, 42.9] | 0.0 [0.0, 0.0] | 0.5 [0.3, 0.9] | 16.5 [16.4, 16.7] | 0.000 | 507 / 547 |
| `tgs-lcm-k4-v0.75` | 59.5 [57.6, 61.7] | 2.4 [1.8, 3.1] | 2.9 [2.2, 3.6] | 27.2 [25.4, 29.0] | 3.7 [2.9, 4.4] | 3.9 [3.1, 4.7] | 0.0 [0.0, 0.1] | 0.3 [0.1, 0.6] | 17.1 [16.9, 17.2] | 0.013 | 316 / 483 |
| `tgs-lcm-k4-v1.25` | 61.7 [59.6, 63.8] | 1.9 [1.3, 2.4] | 1.8 [1.2, 2.4] | 10.7 [9.5, 12.1] | 19.4 [17.6, 21.0] | 2.7 [2.1, 3.4] | 0.7 [0.4, 1.0] | 1.2 [0.7, 1.6] | 18.3 [18.0, 18.5] | 0.026 | 325 / 419 |

## One subject

| Configuration | recognized | duplicated | unrecognized | no face | safety-flagged | Face area |
|---|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 95.1 [93.1, 97.1] | 0.2 [0.0, 0.7] | 3.3 [1.8, 4.9] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 12.4 [12.0, 12.9] |
| `d-lcm-k4-cfg1.5-delay1` | 95.6 [93.6, 97.3] | 0.7 [0.0, 1.6] | 2.9 [1.6, 4.4] | 0.0 [0.0, 0.0] | 0.9 [0.2, 1.8] | 11.8 [11.3, 12.3] |
| `tgs-lcm-k4-g0.75` | 78.7 [74.9, 82.4] | 0.0 [0.0, 0.0] | 20.9 [17.1, 24.7] | 0.0 [0.0, 0.0] | 0.4 [0.0, 1.1] | 11.0 [10.6, 11.5] |
| `tgs-lcm-k4-g1.25` | 84.7 [81.1, 88.0] | 3.3 [1.8, 5.1] | 6.9 [4.7, 9.3] | 0.2 [0.0, 0.7] | 4.9 [3.1, 7.1] | 13.7 [13.2, 14.3] |
| `tgs-lcm-k4-g1.5_first` | 87.3 [84.2, 90.2] | 1.8 [0.7, 3.1] | 6.2 [4.2, 8.7] | 1.1 [0.2, 2.2] | 3.6 [2.0, 5.3] | 14.0 [13.5, 14.6] |
| `tgs-lcm-k4-k1.5` | 90.4 [87.6, 92.9] | 5.3 [3.3, 7.3] | 3.6 [2.0, 5.3] | 0.0 [0.0, 0.0] | 0.7 [0.0, 1.6] | 12.6 [12.1, 13.1] |
| `tgs-lcm-k4-k1.5_v0.75` | 86.9 [83.8, 90.0] | 0.4 [0.0, 1.1] | 12.0 [8.9, 15.1] | 0.0 [0.0, 0.0] | 0.7 [0.0, 1.6] | 11.7 [11.2, 12.1] |
| `tgs-lcm-k4-k2` | 81.3 [77.8, 84.7] | 14.2 [10.9, 17.6] | 3.8 [2.2, 5.8] | 0.7 [0.0, 1.6] | 0.0 [0.0, 0.0] | 12.3 [11.8, 12.7] |
| `tgs-lcm-k4-k2_first` | 86.9 [83.6, 89.8] | 7.6 [5.3, 10.0] | 4.2 [2.4, 6.2] | 0.4 [0.0, 1.1] | 0.9 [0.2, 1.8] | 12.2 [11.8, 12.7] |
| `tgs-lcm-k4-v0.5` | 37.8 [33.3, 42.4] | 0.0 [0.0, 0.0] | 60.9 [56.2, 65.6] | 0.0 [0.0, 0.0] | 1.3 [0.4, 2.4] | 10.7 [10.2, 11.2] |
| `tgs-lcm-k4-v0.75` | 86.2 [82.9, 89.3] | 0.0 [0.0, 0.0] | 13.3 [10.2, 16.7] | 0.0 [0.0, 0.0] | 0.4 [0.0, 1.1] | 11.4 [11.0, 11.9] |
| `tgs-lcm-k4-v1.25` | 87.6 [84.4, 90.7] | 1.8 [0.7, 3.1] | 6.2 [4.0, 8.7] | 0.0 [0.0, 0.0] | 4.4 [2.7, 6.4] | 13.4 [12.9, 13.9] |

## Paired differences from the reference

Percentage points (of images, or of image area for face area), configuration minus reference on identical cases. Only intervals that exclude zero are listed.

| Configuration | Split | Class | Δ (pp) |
|---|---|---|---:|
| `d-lcm-k4-cfg1.5-delay1` | pair | one missing: other unrecognizable | -1.7 [-2.9, -0.5] |
| `d-lcm-k4-cfg1.5-delay1` | pair | face area | -0.8 [-1.0, -0.7] |
| `tgs-lcm-k4-g0.75` | pair | both present | -46.6 [-48.9, -44.3] |
| `tgs-lcm-k4-g0.75` | pair | merged | +1.3 [+0.4, +2.1] |
| `tgs-lcm-k4-g0.75` | pair | duplicated | +1.8 [+1.0, +2.6] |
| `tgs-lcm-k4-g0.75` | pair | one missing: other unrecognizable | +34.0 [+31.7, +36.2] |
| `tgs-lcm-k4-g0.75` | pair | one missing: other not drawn | -6.5 [-7.7, -5.3] |
| `tgs-lcm-k4-g0.75` | pair | neither | +16.1 [+14.6, +17.8] |
| `tgs-lcm-k4-g0.75` | pair | face area | -1.0 [-1.1, -0.8] |
| `tgs-lcm-k4-g1.25` | pair | both present | -27.8 [-30.0, -25.6] |
| `tgs-lcm-k4-g1.25` | pair | duplicated | +2.7 [+1.9, +3.6] |
| `tgs-lcm-k4-g1.25` | pair | one missing: other unrecognizable | +5.6 [+4.0, +7.2] |
| `tgs-lcm-k4-g1.25` | pair | one missing: other not drawn | +14.6 [+12.9, +16.5] |
| `tgs-lcm-k4-g1.25` | pair | neither | +2.4 [+1.7, +3.1] |
| `tgs-lcm-k4-g1.25` | pair | no face | +0.7 [+0.2, +1.1] |
| `tgs-lcm-k4-g1.25` | pair | safety-flagged | +1.0 [+0.5, +1.5] |
| `tgs-lcm-k4-g1.25` | pair | face area | +0.5 [+0.3, +0.7] |
| `tgs-lcm-k4-g1.5_first` | pair | both present | -46.3 [-48.6, -44.0] |
| `tgs-lcm-k4-g1.5_first` | pair | merged | +2.6 [+1.7, +3.6] |
| `tgs-lcm-k4-g1.5_first` | pair | duplicated | +1.5 [+0.8, +2.2] |
| `tgs-lcm-k4-g1.5_first` | pair | one missing: other unrecognizable | +3.5 [+1.9, +5.1] |
| `tgs-lcm-k4-g1.5_first` | pair | one missing: other not drawn | +29.1 [+26.9, +31.3] |
| `tgs-lcm-k4-g1.5_first` | pair | neither | +5.6 [+4.6, +6.7] |
| `tgs-lcm-k4-g1.5_first` | pair | no face | +2.2 [+1.5, +2.9] |
| `tgs-lcm-k4-g1.5_first` | pair | safety-flagged | +1.8 [+1.2, +2.4] |
| `tgs-lcm-k4-g1.5_first` | pair | face area | -0.6 [-0.9, -0.4] |
| `tgs-lcm-k4-k1.5` | pair | both present | -18.7 [-20.7, -16.6] |
| `tgs-lcm-k4-k1.5` | pair | duplicated | +10.4 [+9.0, +11.7] |
| `tgs-lcm-k4-k1.5` | pair | one missing: other unrecognizable | +2.1 [+0.7, +3.5] |
| `tgs-lcm-k4-k1.5` | pair | one missing: other not drawn | +4.9 [+3.5, +6.3] |
| `tgs-lcm-k4-k1.5` | pair | neither | +0.5 [+0.0, +1.0] |
| `tgs-lcm-k4-k1.5` | pair | no face | +0.4 [+0.0, +0.7] |
| `tgs-lcm-k4-k1.5` | pair | face area | -0.3 [-0.4, -0.1] |
| `tgs-lcm-k4-k1.5_v0.75` | pair | both present | -28.1 [-30.3, -25.8] |
| `tgs-lcm-k4-k1.5_v0.75` | pair | duplicated | +9.5 [+8.3, +10.8] |
| `tgs-lcm-k4-k1.5_v0.75` | pair | one missing: other unrecognizable | +17.0 [+15.1, +18.9] |
| `tgs-lcm-k4-k1.5_v0.75` | pair | one missing: other not drawn | -1.4 [-2.6, -0.1] |
| `tgs-lcm-k4-k1.5_v0.75` | pair | neither | +3.0 [+2.3, +3.8] |
| `tgs-lcm-k4-k1.5_v0.75` | pair | face area | -0.8 [-0.9, -0.6] |
| `tgs-lcm-k4-k2` | pair | both present | -40.7 [-43.0, -38.3] |
| `tgs-lcm-k4-k2` | pair | merged | +1.1 [+0.3, +2.0] |
| `tgs-lcm-k4-k2` | pair | duplicated | +28.8 [+26.8, +30.8] |
| `tgs-lcm-k4-k2` | pair | one missing: other unrecognizable | +2.9 [+1.5, +4.5] |
| `tgs-lcm-k4-k2` | pair | one missing: other not drawn | +5.3 [+3.7, +6.8] |
| `tgs-lcm-k4-k2` | pair | neither | +2.3 [+1.6, +3.0] |
| `tgs-lcm-k4-k2` | pair | no face | +0.5 [+0.0, +0.9] |
| `tgs-lcm-k4-k2` | pair | face area | -0.4 [-0.6, -0.3] |
| `tgs-lcm-k4-k2_first` | pair | both present | -20.6 [-22.8, -18.5] |
| `tgs-lcm-k4-k2_first` | pair | duplicated | +5.9 [+4.8, +7.1] |
| `tgs-lcm-k4-k2_first` | pair | one missing: other unrecognizable | +6.1 [+4.5, +7.8] |
| `tgs-lcm-k4-k2_first` | pair | one missing: other not drawn | +5.3 [+3.6, +6.8] |
| `tgs-lcm-k4-k2_first` | pair | neither | +2.1 [+1.4, +2.8] |
| `tgs-lcm-k4-k2_first` | pair | no face | +0.9 [+0.4, +1.4] |
| `tgs-lcm-k4-k2_first` | pair | face area | -0.6 [-0.8, -0.4] |
| `tgs-lcm-k4-v0.5` | pair | both present | -69.3 [-71.4, -67.2] |
| `tgs-lcm-k4-v0.5` | pair | duplicated | +2.0 [+1.1, +2.8] |
| `tgs-lcm-k4-v0.5` | pair | one missing: other unrecognizable | +34.6 [+32.4, +37.0] |
| `tgs-lcm-k4-v0.5` | pair | one missing: other not drawn | -7.5 [-8.8, -6.3] |
| `tgs-lcm-k4-v0.5` | pair | neither | +40.2 [+38.1, +42.2] |
| `tgs-lcm-k4-v0.5` | pair | no face | -0.3 [-0.5, -0.1] |
| `tgs-lcm-k4-v0.5` | pair | face area | -1.1 [-1.3, -1.0] |
| `tgs-lcm-k4-v0.75` | pair | both present | -20.6 [-22.9, -18.2] |
| `tgs-lcm-k4-v0.75` | pair | duplicated | +2.0 [+1.3, +2.7] |
| `tgs-lcm-k4-v0.75` | pair | one missing: other unrecognizable | +20.1 [+18.0, +22.2] |
| `tgs-lcm-k4-v0.75` | pair | one missing: other not drawn | -5.4 [-6.7, -4.4] |
| `tgs-lcm-k4-v0.75` | pair | neither | +3.3 [+2.4, +4.1] |
| `tgs-lcm-k4-v0.75` | pair | no face | -0.2 [-0.5, -0.0] |
| `tgs-lcm-k4-v0.75` | pair | face area | -0.6 [-0.8, -0.5] |
| `tgs-lcm-k4-v1.25` | pair | both present | -18.4 [-20.5, -16.4] |
| `tgs-lcm-k4-v1.25` | pair | duplicated | +0.9 [+0.2, +1.5] |
| `tgs-lcm-k4-v1.25` | pair | one missing: other unrecognizable | +3.7 [+2.2, +5.4] |
| `tgs-lcm-k4-v1.25` | pair | one missing: other not drawn | +10.2 [+8.6, +11.9] |
| `tgs-lcm-k4-v1.25` | pair | neither | +2.1 [+1.4, +2.8] |
| `tgs-lcm-k4-v1.25` | pair | no face | +0.4 [+0.0, +0.8] |
| `tgs-lcm-k4-v1.25` | pair | safety-flagged | +1.0 [+0.5, +1.5] |
| `tgs-lcm-k4-v1.25` | pair | face area | +0.6 [+0.4, +0.8] |
| `d-lcm-k4-cfg1.5-delay1` | single | face area | -0.7 [-0.9, -0.4] |
| `tgs-lcm-k4-g0.75` | single | recognized | -16.4 [-20.2, -12.9] |
| `tgs-lcm-k4-g0.75` | single | unrecognized | +17.6 [+14.2, +21.3] |
| `tgs-lcm-k4-g0.75` | single | face area | -1.4 [-1.7, -1.1] |
| `tgs-lcm-k4-g1.25` | single | recognized | -10.4 [-13.8, -7.6] |
| `tgs-lcm-k4-g1.25` | single | duplicated | +3.1 [+1.6, +4.9] |
| `tgs-lcm-k4-g1.25` | single | unrecognized | +3.6 [+1.6, +5.8] |
| `tgs-lcm-k4-g1.25` | single | safety-flagged | +3.6 [+1.6, +5.8] |
| `tgs-lcm-k4-g1.25` | single | face area | +1.3 [+1.1, +1.5] |
| `tgs-lcm-k4-g1.5_first` | single | recognized | -7.8 [-10.9, -4.9] |
| `tgs-lcm-k4-g1.5_first` | single | duplicated | +1.6 [+0.2, +2.9] |
| `tgs-lcm-k4-g1.5_first` | single | unrecognized | +2.9 [+0.7, +5.1] |
| `tgs-lcm-k4-g1.5_first` | single | no face | +1.1 [+0.2, +2.2] |
| `tgs-lcm-k4-g1.5_first` | single | safety-flagged | +2.2 [+0.4, +4.2] |
| `tgs-lcm-k4-g1.5_first` | single | face area | +1.6 [+1.3, +1.9] |
| `tgs-lcm-k4-k1.5` | single | recognized | -4.7 [-7.1, -2.2] |
| `tgs-lcm-k4-k1.5` | single | duplicated | +5.1 [+3.1, +7.3] |
| `tgs-lcm-k4-k1.5_v0.75` | single | recognized | -8.2 [-11.3, -5.3] |
| `tgs-lcm-k4-k1.5_v0.75` | single | unrecognized | +8.7 [+5.8, +11.6] |
| `tgs-lcm-k4-k1.5_v0.75` | single | face area | -0.8 [-1.0, -0.6] |
| `tgs-lcm-k4-k2` | single | recognized | -13.8 [-17.6, -10.0] |
| `tgs-lcm-k4-k2` | single | duplicated | +14.0 [+10.9, +17.1] |
| `tgs-lcm-k4-k2` | single | safety-flagged | -1.3 [-2.4, -0.4] |
| `tgs-lcm-k4-k2_first` | single | recognized | -8.2 [-11.6, -4.9] |
| `tgs-lcm-k4-k2_first` | single | duplicated | +7.3 [+5.1, +9.8] |
| `tgs-lcm-k4-v0.5` | single | recognized | -57.3 [-62.0, -52.4] |
| `tgs-lcm-k4-v0.5` | single | unrecognized | +57.6 [+52.9, +62.2] |
| `tgs-lcm-k4-v0.5` | single | face area | -1.8 [-2.1, -1.4] |
| `tgs-lcm-k4-v0.75` | single | recognized | -8.9 [-12.0, -5.6] |
| `tgs-lcm-k4-v0.75` | single | unrecognized | +10.0 [+6.9, +13.1] |
| `tgs-lcm-k4-v0.75` | single | face area | -1.0 [-1.2, -0.8] |
| `tgs-lcm-k4-v1.25` | single | recognized | -7.6 [-10.7, -4.4] |
| `tgs-lcm-k4-v1.25` | single | duplicated | +1.6 [+0.2, +2.9] |
| `tgs-lcm-k4-v1.25` | single | unrecognized | +2.9 [+0.7, +5.1] |
| `tgs-lcm-k4-v1.25` | single | safety-flagged | +3.1 [+1.1, +5.1] |
| `tgs-lcm-k4-v1.25` | single | face area | +1.0 [+0.8, +1.2] |

