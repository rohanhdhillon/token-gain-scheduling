# Drawing the noise again when a person is missing

Two-person cases scored unflagged in both runs by every configuration: 2185 cases, 105 subject pairs. The first run's image is kept unless it fails the check, then the second run's is used. Differences are from the reference's single draw on the same cases, with people-level 95% intervals (subject pairs resampled). "Again if not both recognized" checks with the evaluation's own recognizer, so it is an upper bound for that recognizer's scores.

Reference: `c-lcm-k4-cfg1-delay1`, one draw.

| Configuration | Policy | Second draws | U-Net passes | Both present | Identity | Prompt alignment | Δ both present (points) | Δ identity | Δ prompt alignment |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | one draw | 0.0% | 4.00 | 88.8% | 0.444 | 0.2072 | +0.0 [+0.0, +0.0] | +0.000 [+0.000, +0.000] | +0.0000 [+0.0000, +0.0000] |
| `c-lcm-k4-cfg1-delay1` | again if under two faces | 3.3% | 4.13 | 91.7% | 0.459 | 0.2071 | +2.9 [+2.1, +3.7] | +0.015 [+0.011, +0.019] | −0.0001 [−0.0004, +0.0002] |
| `c-lcm-k4-cfg1-delay1` | again if not both recognized | 11.2% | 4.45 | 98.0% | 0.473 | 0.2067 | +9.2 [+7.5, +10.9] | +0.029 [+0.024, +0.034] | −0.0004 [−0.0010, +0.0001] |
| `d-lcm-k4-cfg1.5-delay1` | one draw | 0.0% | 8.00 | 91.6% | 0.461 | 0.2090 | +2.7 [+1.4, +4.2] | +0.016 [+0.009, +0.023] | +0.0018 [+0.0006, +0.0030] |
| `d-lcm-k4-cfg1.5-delay1` | again if under two faces | 3.7% | 8.29 | 94.5% | 0.476 | 0.2092 | +5.6 [+4.2, +7.1] | +0.031 [+0.024, +0.038] | +0.0020 [+0.0008, +0.0031] |
| `d-lcm-k4-cfg1.5-delay1` | again if not both recognized | 8.4% | 8.67 | 98.1% | 0.486 | 0.2088 | +9.2 [+7.5, +11.1] | +0.041 [+0.034, +0.048] | +0.0016 [+0.0004, +0.0027] |
| `tgs-lcm-k4-soft0.5` | one draw | 0.0% | 4.00 | 90.6% | 0.449 | 0.2047 | +1.8 [+0.5, +3.1] | +0.004 [−0.002, +0.010] | −0.0025 [−0.0035, −0.0014] |
| `tgs-lcm-k4-soft0.5` | again if under two faces | 2.7% | 4.11 | 93.0% | 0.460 | 0.2049 | +4.2 [+2.8, +5.6] | +0.016 [+0.010, +0.023] | −0.0023 [−0.0034, −0.0012] |
| `tgs-lcm-k4-soft0.5` | again if not both recognized | 9.4% | 4.38 | 97.7% | 0.473 | 0.2048 | +8.9 [+7.4, +10.4] | +0.029 [+0.022, +0.035] | −0.0024 [−0.0034, −0.0013] |
| `tgs-lcm-k4-soft0.5_late1.1` | one draw | 0.0% | 4.00 | 91.0% | 0.466 | 0.2025 | +2.2 [+0.7, +3.6] | +0.021 [+0.014, +0.028] | −0.0047 [−0.0057, −0.0036] |
| `tgs-lcm-k4-soft0.5_late1.1` | again if under two faces | 2.7% | 4.11 | 93.4% | 0.478 | 0.2025 | +4.6 [+3.2, +6.0] | +0.034 [+0.027, +0.041] | −0.0047 [−0.0057, −0.0036] |
| `tgs-lcm-k4-soft0.5_late1.1` | again if not both recognized | 9.0% | 4.36 | 97.8% | 0.489 | 0.2027 | +8.9 [+7.5, +10.4] | +0.045 [+0.038, +0.052] | −0.0044 [−0.0055, −0.0034] |
| `tgs-lcm-k4-learned_l1` | one draw | 0.0% | 4.00 | 91.4% | 0.466 | 0.2040 | +2.5 [+1.1, +3.9] | +0.021 [+0.014, +0.028] | −0.0032 [−0.0044, −0.0021] |
| `tgs-lcm-k4-learned_l1` | again if under two faces | 2.5% | 4.10 | 93.6% | 0.478 | 0.2042 | +4.8 [+3.3, +6.2] | +0.033 [+0.025, +0.041] | −0.0030 [−0.0041, −0.0019] |
| `tgs-lcm-k4-learned_l1` | again if not both recognized | 8.6% | 4.35 | 97.9% | 0.488 | 0.2044 | +9.1 [+7.5, +10.7] | +0.044 [+0.037, +0.050] | −0.0027 [−0.0038, −0.0016] |
