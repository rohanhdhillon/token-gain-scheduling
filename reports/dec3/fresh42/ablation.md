# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 59 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (418 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.554 [0.539, 0.569] | 0.192 [0.188, 0.196] | 99.5% | 2.0% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.568 [0.553, 0.582] | 0.201 [0.197, 0.205] | 99.5% | 2.0% |
| `tgs-lcm-k4-late1.1` | 4 | 0.574 [0.559, 0.589] | 0.190 [0.185, 0.194] | 99.3% | 1.8% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.572 [0.558, 0.586] | 0.186 [0.182, 0.190] | 99.8% | 2.2% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.573 [0.559, 0.587] | 0.193 [0.188, 0.197] | 99.5% | 1.3% |
| `tgs-lcm-k4-nodelay` | 4 | 0.569 [0.557, 0.581] | 0.152 [0.148, 0.156] | 100.0% | 0.4% |
| `tgs-lcm-k4-searched` | 4 | 0.572 [0.559, 0.586] | 0.191 [0.186, 0.195] | 100.0% | 1.8% |
| `tgs-lcm-k4-slots0.5_0.75` | 4 | 0.557 [0.542, 0.571] | 0.188 [0.184, 0.192] | 99.8% | 1.8% |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 4 | 0.574 [0.560, 0.588] | 0.185 [0.181, 0.189] | 99.8% | 2.2% |
| `tgs-lcm-k4-slots0.5_1` | 4 | 0.557 [0.543, 0.571] | 0.188 [0.184, 0.192] | 99.8% | 1.8% |
| `tgs-lcm-k4-soft0.25` | 4 | 0.560 [0.546, 0.574] | 0.191 [0.187, 0.195] | 99.5% | 2.0% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.557 [0.542, 0.571] | 0.188 [0.183, 0.192] | 99.8% | 1.8% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.574 [0.560, 0.588] | 0.185 [0.181, 0.189] | 99.8% | 2.2% |
| `tgs-lcm-k4-soft0.75` | 4 | 0.573 [0.560, 0.586] | 0.172 [0.167, 0.176] | 100.0% | 1.3% |

## Two subjects (2178 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.445 [0.438, 0.451] | 0.207 [0.206, 0.209] | 96.7% | 0.0% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.461 [0.454, 0.467] | 0.209 [0.207, 0.210] | 96.4% | 0.1% |
| `tgs-lcm-k4-late1.1` | 4 | 0.461 [0.455, 0.468] | 0.204 [0.203, 0.206] | 96.5% | 0.1% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.466 [0.460, 0.472] | 0.204 [0.202, 0.205] | 97.5% | 0.2% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.460 [0.453, 0.466] | 0.206 [0.205, 0.208] | 96.8% | 0.2% |
| `tgs-lcm-k4-nodelay` | 4 | 0.430 [0.423, 0.436] | 0.183 [0.181, 0.185] | 94.3% | 0.1% |
| `tgs-lcm-k4-searched` | 4 | 0.466 [0.460, 0.472] | 0.209 [0.207, 0.210] | 98.4% | 0.4% |
| `tgs-lcm-k4-slots0.5_0.75` | 4 | 0.456 [0.450, 0.462] | 0.199 [0.198, 0.201] | 97.6% | 0.1% |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 4 | 0.471 [0.464, 0.477] | 0.197 [0.196, 0.199] | 97.6% | 0.1% |
| `tgs-lcm-k4-slots0.5_1` | 4 | 0.419 [0.412, 0.426] | 0.186 [0.184, 0.187] | 92.2% | 0.1% |
| `tgs-lcm-k4-soft0.25` | 4 | 0.446 [0.440, 0.452] | 0.207 [0.206, 0.209] | 97.1% | 0.0% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.449 [0.443, 0.455] | 0.205 [0.203, 0.206] | 97.4% | 0.1% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.466 [0.460, 0.472] | 0.202 [0.201, 0.204] | 97.3% | 0.1% |
| `tgs-lcm-k4-soft0.75` | 4 | 0.458 [0.452, 0.464] | 0.195 [0.193, 0.197] | 97.6% | 0.1% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.014 [+0.004, +0.023] (higher) | +0.009 [+0.005, +0.012] (higher) |
| `tgs-lcm-k4-late1.1` | single | +0.020 [+0.015, +0.025] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.018 [+0.006, +0.030] (higher) | -0.006 [-0.009, -0.003] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.019 [+0.012, +0.026] (higher) | +0.001 [-0.001, +0.002] (no difference) |
| `tgs-lcm-k4-nodelay` | single | +0.015 [+0.004, +0.027] (higher) | -0.040 [-0.044, -0.036] (lower) |
| `tgs-lcm-k4-searched` | single | +0.018 [+0.007, +0.030] (higher) | -0.002 [-0.005, +0.002] (no difference) |
| `tgs-lcm-k4-slots0.5_0.75` | single | +0.003 [-0.008, +0.013] (no difference) | -0.004 [-0.007, -0.002] (lower) |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | single | +0.020 [+0.010, +0.031] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-slots0.5_1` | single | +0.003 [-0.008, +0.013] (no difference) | -0.004 [-0.007, -0.001] (lower) |
| `tgs-lcm-k4-soft0.25` | single | +0.006 [-0.003, +0.015] (no difference) | -0.001 [-0.003, +0.001] (no difference) |
| `tgs-lcm-k4-soft0.5` | single | +0.003 [-0.008, +0.013] (no difference) | -0.004 [-0.007, -0.002] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.020 [+0.009, +0.031] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-soft0.75` | single | +0.019 [+0.007, +0.031] (higher) | -0.020 [-0.024, -0.017] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.016 [+0.011, +0.022] (higher) | +0.002 [+0.001, +0.003] (higher) |
| `tgs-lcm-k4-late1.1` | pair | +0.017 [+0.014, +0.019] (higher) | -0.003 [-0.003, -0.002] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.022 [+0.016, +0.028] (higher) | -0.003 [-0.004, -0.002] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | +0.015 [+0.011, +0.019] (higher) | -0.001 [-0.002, -0.000] (lower) |
| `tgs-lcm-k4-nodelay` | pair | -0.015 [-0.023, -0.008] (lower) | -0.024 [-0.026, -0.023] (lower) |
| `tgs-lcm-k4-searched` | pair | +0.021 [+0.015, +0.027] (higher) | +0.002 [+0.000, +0.003] (higher) |
| `tgs-lcm-k4-slots0.5_0.75` | pair | +0.011 [+0.005, +0.017] (higher) | -0.008 [-0.009, -0.007] (lower) |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | +0.026 [+0.020, +0.032] (higher) | -0.010 [-0.011, -0.009] (lower) |
| `tgs-lcm-k4-slots0.5_1` | pair | -0.026 [-0.034, -0.018] (lower) | -0.022 [-0.023, -0.020] (lower) |
| `tgs-lcm-k4-soft0.25` | pair | +0.002 [-0.003, +0.006] (no difference) | -0.000 [-0.001, +0.001] (no difference) |
| `tgs-lcm-k4-soft0.5` | pair | +0.004 [-0.002, +0.010] (no difference) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.021 [+0.015, +0.027] (higher) | -0.005 [-0.006, -0.004] (lower) |
| `tgs-lcm-k4-soft0.75` | pair | +0.014 [+0.007, +0.020] (higher) | -0.012 [-0.014, -0.011] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.014 [-0.023, -0.004] (lower) | -0.009 [-0.012, -0.006] (lower) |
| `tgs-lcm-k4-late1.1` | single | +0.007 [-0.003, +0.016] (no difference) | -0.011 [-0.014, -0.008] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.004 [-0.007, +0.017] (no difference) | -0.015 [-0.018, -0.011] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.005 [-0.004, +0.014] (no difference) | -0.008 [-0.011, -0.005] (lower) |
| `tgs-lcm-k4-nodelay` | single | +0.001 [-0.010, +0.013] (no difference) | -0.049 [-0.053, -0.044] (lower) |
| `tgs-lcm-k4-searched` | single | +0.004 [-0.008, +0.017] (no difference) | -0.010 [-0.014, -0.006] (lower) |
| `tgs-lcm-k4-slots0.5_0.75` | single | -0.011 [-0.022, +0.001] (no difference) | -0.013 [-0.016, -0.009] (lower) |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | single | +0.007 [-0.005, +0.018] (no difference) | -0.015 [-0.019, -0.012] (lower) |
| `tgs-lcm-k4-slots0.5_1` | single | -0.011 [-0.023, +0.001] (no difference) | -0.013 [-0.016, -0.009] (lower) |
| `tgs-lcm-k4-soft0.25` | single | -0.008 [-0.018, +0.002] (no difference) | -0.009 [-0.013, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5` | single | -0.011 [-0.022, +0.001] (no difference) | -0.013 [-0.016, -0.010] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.007 [-0.005, +0.018] (no difference) | -0.015 [-0.019, -0.012] (lower) |
| `tgs-lcm-k4-soft0.75` | single | +0.005 [-0.006, +0.017] (no difference) | -0.029 [-0.033, -0.025] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.016 [-0.022, -0.011] (lower) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-late1.1` | pair | +0.000 [-0.005, +0.006] (no difference) | -0.005 [-0.006, -0.003] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.005 [-0.001, +0.012] (no difference) | -0.005 [-0.006, -0.004] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | -0.001 [-0.007, +0.004] (no difference) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-nodelay` | pair | -0.031 [-0.039, -0.023] (lower) | -0.026 [-0.027, -0.025] (lower) |
| `tgs-lcm-k4-searched` | pair | +0.005 [-0.001, +0.011] (no difference) | -0.000 [-0.001, +0.001] (no difference) |
| `tgs-lcm-k4-slots0.5_0.75` | pair | -0.005 [-0.012, +0.001] (no difference) | -0.010 [-0.011, -0.008] (lower) |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | +0.010 [+0.003, +0.016] (higher) | -0.012 [-0.013, -0.010] (lower) |
| `tgs-lcm-k4-slots0.5_1` | pair | -0.042 [-0.050, -0.033] (lower) | -0.023 [-0.025, -0.022] (lower) |
| `tgs-lcm-k4-soft0.25` | pair | -0.015 [-0.021, -0.009] (lower) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | -0.012 [-0.018, -0.006] (lower) | -0.004 [-0.005, -0.003] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.005 [-0.001, +0.012] (no difference) | -0.006 [-0.008, -0.005] (lower) |
| `tgs-lcm-k4-soft0.75` | pair | -0.003 [-0.009, +0.004] (no difference) | -0.014 [-0.015, -0.013] (lower) |

