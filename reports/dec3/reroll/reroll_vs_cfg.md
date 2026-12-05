# Drawing the noise again when a person is missing

Two-person cases scored unflagged in both runs by every configuration: 2185 cases, 105 subject pairs. The first run's image is kept unless it fails the check, then the second run's is used. Differences are from the reference's single draw on the same cases, with people-level 95% intervals (subject pairs resampled). "Again if not both recognized" checks with the evaluation's own recognizer, so it is an upper bound for that recognizer's scores.

Reference: `d-lcm-k4-cfg1.5-delay1`, one draw.

| Configuration | Policy | Second draws | U-Net passes | Both present | Identity | Prompt alignment | Δ both present (points) | Δ identity | Δ prompt alignment |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | one draw | 0.0% | 4.00 | 88.8% | 0.444 | 0.2072 | −2.7 [−4.2, −1.4] | −0.016 [−0.023, −0.010] | −0.0018 [−0.0030, −0.0006] |
| `c-lcm-k4-cfg1-delay1` | again if under two faces | 3.3% | 4.13 | 91.7% | 0.459 | 0.2071 | +0.1 [−1.6, +1.7] | −0.002 [−0.009, +0.006] | −0.0019 [−0.0031, −0.0008] |
| `c-lcm-k4-cfg1-delay1` | again if not both recognized | 11.2% | 4.45 | 98.0% | 0.473 | 0.2067 | +6.4 [+5.1, +7.8] | +0.013 [+0.005, +0.020] | −0.0023 [−0.0035, −0.0010] |
| `d-lcm-k4-cfg1.5-delay1` | one draw | 0.0% | 8.00 | 91.6% | 0.461 | 0.2090 | +0.0 [+0.0, +0.0] | +0.000 [+0.000, +0.000] | +0.0000 [+0.0000, +0.0000] |
| `d-lcm-k4-cfg1.5-delay1` | again if under two faces | 3.7% | 8.29 | 94.5% | 0.476 | 0.2092 | +2.9 [+2.2, +3.7] | +0.015 [+0.011, +0.019] | +0.0001 [−0.0001, +0.0004] |
| `d-lcm-k4-cfg1.5-delay1` | again if not both recognized | 8.4% | 8.67 | 98.1% | 0.486 | 0.2088 | +6.5 [+5.2, +7.8] | +0.025 [+0.020, +0.030] | −0.0003 [−0.0008, +0.0003] |
| `tgs-lcm-k4-soft0.5` | one draw | 0.0% | 4.00 | 90.6% | 0.449 | 0.2047 | −1.0 [−2.5, +0.5] | −0.012 [−0.020, −0.004] | −0.0043 [−0.0055, −0.0031] |
| `tgs-lcm-k4-soft0.5` | again if under two faces | 2.7% | 4.11 | 93.0% | 0.460 | 0.2049 | +1.5 [−0.1, +3.0] | −0.000 [−0.008, +0.008] | −0.0041 [−0.0053, −0.0029] |
| `tgs-lcm-k4-soft0.5` | again if not both recognized | 9.4% | 4.38 | 97.7% | 0.473 | 0.2048 | +6.1 [+4.9, +7.4] | +0.012 [+0.005, +0.020] | −0.0042 [−0.0054, −0.0031] |
| `tgs-lcm-k4-soft0.5_late1.1` | one draw | 0.0% | 4.00 | 91.0% | 0.466 | 0.2025 | −0.6 [−2.4, +1.1] | +0.005 [−0.004, +0.014] | −0.0065 [−0.0078, −0.0052] |
| `tgs-lcm-k4-soft0.5_late1.1` | again if under two faces | 2.7% | 4.11 | 93.4% | 0.478 | 0.2025 | +1.8 [+0.0, +3.5] | +0.018 [+0.008, +0.028] | −0.0065 [−0.0078, −0.0052] |
| `tgs-lcm-k4-soft0.5_late1.1` | again if not both recognized | 9.0% | 4.36 | 97.8% | 0.489 | 0.2027 | +6.2 [+4.9, +7.5] | +0.029 [+0.020, +0.038] | −0.0063 [−0.0075, −0.0050] |
| `tgs-lcm-k4-learned_l1` | one draw | 0.0% | 4.00 | 91.4% | 0.466 | 0.2040 | −0.2 [−1.9, +1.4] | +0.005 [−0.005, +0.015] | −0.0051 [−0.0064, −0.0037] |
| `tgs-lcm-k4-learned_l1` | again if under two faces | 2.5% | 4.10 | 93.6% | 0.478 | 0.2042 | +2.0 [+0.3, +3.6] | +0.017 [+0.007, +0.027] | −0.0048 [−0.0062, −0.0035] |
| `tgs-lcm-k4-learned_l1` | again if not both recognized | 8.6% | 4.35 | 97.9% | 0.488 | 0.2044 | +6.4 [+5.0, +7.7] | +0.027 [+0.018, +0.037] | −0.0046 [−0.0059, −0.0033] |
