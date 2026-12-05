# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 60 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (418 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.557 [0.544, 0.571] | 0.193 [0.188, 0.197] | 99.8% | 2.2% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.575 [0.561, 0.589] | 0.196 [0.192, 0.201] | 98.8% | 2.0% |
| `tgs-lcm-k4-late1.1` | 4 | 0.573 [0.560, 0.587] | 0.189 [0.185, 0.194] | 99.8% | 3.1% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.578 [0.565, 0.591] | 0.187 [0.182, 0.191] | 99.5% | 1.8% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.567 [0.553, 0.581] | 0.193 [0.188, 0.197] | 99.5% | 2.4% |
| `tgs-lcm-k4-slots0.5_0.75` | 4 | 0.561 [0.548, 0.575] | 0.187 [0.183, 0.192] | 99.3% | 1.1% |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 4 | 0.582 [0.569, 0.594] | 0.186 [0.181, 0.190] | 99.5% | 2.0% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.561 [0.548, 0.575] | 0.187 [0.183, 0.192] | 99.3% | 1.1% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.582 [0.569, 0.594] | 0.186 [0.181, 0.190] | 99.5% | 2.0% |

## Two subjects (2177 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.444 [0.438, 0.450] | 0.207 [0.206, 0.209] | 96.9% | 0.2% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.462 [0.455, 0.468] | 0.210 [0.208, 0.212] | 96.3% | 0.0% |
| `tgs-lcm-k4-late1.1` | 4 | 0.460 [0.453, 0.466] | 0.205 [0.203, 0.206] | 96.8% | 0.4% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.471 [0.464, 0.477] | 0.204 [0.203, 0.206] | 98.0% | 0.0% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.458 [0.452, 0.465] | 0.206 [0.204, 0.208] | 97.0% | 0.2% |
| `tgs-lcm-k4-slots0.5_0.75` | 4 | 0.461 [0.455, 0.467] | 0.199 [0.197, 0.201] | 97.7% | 0.0% |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | 4 | 0.477 [0.471, 0.484] | 0.197 [0.195, 0.198] | 97.6% | 0.4% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.454 [0.448, 0.460] | 0.205 [0.204, 0.207] | 97.9% | 0.2% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.470 [0.464, 0.476] | 0.203 [0.201, 0.204] | 97.9% | 0.3% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.018 [+0.007, +0.028] (higher) | +0.004 [+0.001, +0.007] (higher) |
| `tgs-lcm-k4-late1.1` | single | +0.016 [+0.010, +0.021] (higher) | -0.003 [-0.004, -0.002] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.020 [+0.010, +0.031] (higher) | -0.006 [-0.009, -0.003] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.010 [+0.003, +0.016] (higher) | -0.000 [-0.001, +0.001] (no difference) |
| `tgs-lcm-k4-slots0.5_0.75` | single | +0.004 [-0.006, +0.014] (no difference) | -0.005 [-0.008, -0.002] (lower) |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | single | +0.024 [+0.015, +0.034] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-soft0.5` | single | +0.004 [-0.006, +0.015] (no difference) | -0.005 [-0.008, -0.002] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.024 [+0.015, +0.033] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.018 [+0.012, +0.023] (higher) | +0.003 [+0.001, +0.004] (higher) |
| `tgs-lcm-k4-late1.1` | pair | +0.016 [+0.013, +0.018] (higher) | -0.003 [-0.003, -0.002] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.027 [+0.021, +0.032] (higher) | -0.003 [-0.004, -0.002] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | +0.014 [+0.010, +0.018] (higher) | -0.001 [-0.002, -0.001] (lower) |
| `tgs-lcm-k4-slots0.5_0.75` | pair | +0.017 [+0.011, +0.023] (higher) | -0.008 [-0.010, -0.007] (lower) |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | +0.033 [+0.027, +0.040] (higher) | -0.011 [-0.012, -0.009] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | +0.010 [+0.004, +0.016] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.026 [+0.020, +0.032] (higher) | -0.005 [-0.006, -0.004] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.018 [-0.028, -0.008] (lower) | -0.004 [-0.007, -0.001] (lower) |
| `tgs-lcm-k4-late1.1` | single | -0.002 [-0.013, +0.009] (no difference) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.003 [-0.009, +0.014] (no difference) | -0.010 [-0.013, -0.006] (lower) |
| `tgs-lcm-k4-learned_l2` | single | -0.008 [-0.019, +0.003] (no difference) | -0.004 [-0.007, -0.001] (lower) |
| `tgs-lcm-k4-slots0.5_0.75` | single | -0.014 [-0.025, -0.003] (lower) | -0.009 [-0.013, -0.006] (lower) |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | single | +0.006 [-0.004, +0.017] (no difference) | -0.011 [-0.014, -0.007] (lower) |
| `tgs-lcm-k4-soft0.5` | single | -0.014 [-0.024, -0.003] (lower) | -0.009 [-0.013, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.006 [-0.004, +0.017] (no difference) | -0.011 [-0.014, -0.007] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.018 [-0.023, -0.012] (lower) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-late1.1` | pair | -0.002 [-0.008, +0.004] (no difference) | -0.005 [-0.007, -0.004] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.009 [+0.002, +0.015] (higher) | -0.006 [-0.007, -0.004] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | -0.004 [-0.009, +0.002] (no difference) | -0.004 [-0.005, -0.003] (lower) |
| `tgs-lcm-k4-slots0.5_0.75` | pair | -0.000 [-0.007, +0.006] (no difference) | -0.011 [-0.012, -0.010] (lower) |
| `tgs-lcm-k4-slots0.5_0.75_late1.1` | pair | +0.016 [+0.009, +0.023] (higher) | -0.013 [-0.014, -0.012] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | -0.007 [-0.014, -0.001] (lower) | -0.005 [-0.006, -0.004] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.008 [+0.002, +0.015] (higher) | -0.007 [-0.008, -0.006] (lower) |

