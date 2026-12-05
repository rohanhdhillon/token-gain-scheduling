# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 55 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (421 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.558 [0.545, 0.571] | 0.196 [0.192, 0.201] | 100.0% | 1.6% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.574 [0.561, 0.586] | 0.198 [0.194, 0.202] | 100.0% | 2.0% |
| `tgs-lcm-k4-late1.1` | 4 | 0.578 [0.565, 0.591] | 0.194 [0.189, 0.198] | 100.0% | 1.6% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.585 [0.572, 0.598] | 0.191 [0.186, 0.195] | 100.0% | 2.0% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.579 [0.566, 0.592] | 0.197 [0.193, 0.201] | 100.0% | 2.4% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.565 [0.552, 0.578] | 0.191 [0.186, 0.195] | 100.0% | 0.7% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.580 [0.567, 0.593] | 0.188 [0.184, 0.193] | 100.0% | 0.9% |
| `tgs-lcm-k4-soft0.5_late1.2` | 4 | 0.571 [0.558, 0.585] | 0.186 [0.182, 0.190] | 100.0% | 2.9% |

## Two subjects (2179 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.443 [0.436, 0.449] | 0.214 [0.212, 0.215] | 97.1% | 0.1% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.455 [0.448, 0.461] | 0.216 [0.214, 0.217] | 96.7% | 0.2% |
| `tgs-lcm-k4-late1.1` | 4 | 0.461 [0.454, 0.467] | 0.210 [0.209, 0.212] | 97.1% | 0.4% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.475 [0.468, 0.480] | 0.212 [0.211, 0.214] | 99.0% | 0.4% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.457 [0.450, 0.464] | 0.213 [0.211, 0.214] | 97.1% | 0.4% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.457 [0.452, 0.463] | 0.213 [0.211, 0.214] | 98.8% | 0.2% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.472 [0.466, 0.478] | 0.210 [0.208, 0.212] | 98.9% | 0.3% |
| `tgs-lcm-k4-soft0.5_late1.2` | 4 | 0.463 [0.457, 0.469] | 0.206 [0.204, 0.207] | 98.9% | 0.5% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.015 [+0.006, +0.025] (higher) | +0.002 [-0.001, +0.004] (no difference) |
| `tgs-lcm-k4-late1.1` | single | +0.020 [+0.016, +0.024] (higher) | -0.003 [-0.004, -0.002] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.027 [+0.018, +0.036] (higher) | -0.005 [-0.008, -0.003] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.021 [+0.015, +0.026] (higher) | +0.001 [-0.000, +0.002] (no difference) |
| `tgs-lcm-k4-soft0.5` | single | +0.007 [-0.002, +0.016] (no difference) | -0.005 [-0.008, -0.003] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.022 [+0.013, +0.031] (higher) | -0.008 [-0.011, -0.005] (lower) |
| `tgs-lcm-k4-soft0.5_late1.2` | single | +0.013 [+0.003, +0.023] (higher) | -0.010 [-0.013, -0.007] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.012 [+0.007, +0.017] (higher) | +0.002 [+0.001, +0.003] (higher) |
| `tgs-lcm-k4-late1.1` | pair | +0.018 [+0.015, +0.020] (higher) | -0.003 [-0.004, -0.003] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.032 [+0.026, +0.038] (higher) | -0.001 [-0.002, -0.000] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | +0.014 [+0.011, +0.018] (higher) | -0.001 [-0.001, -0.000] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | +0.014 [+0.009, +0.020] (higher) | -0.001 [-0.002, +0.000] (no difference) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.029 [+0.024, +0.035] (higher) | -0.004 [-0.005, -0.002] (lower) |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | +0.020 [+0.014, +0.026] (higher) | -0.008 [-0.009, -0.007] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.015 [-0.025, -0.006] (lower) | -0.002 [-0.004, +0.001] (no difference) |
| `tgs-lcm-k4-late1.1` | single | +0.004 [-0.005, +0.015] (no difference) | -0.004 [-0.007, -0.002] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.012 [+0.001, +0.022] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.005 [-0.005, +0.015] (no difference) | -0.001 [-0.003, +0.002] (no difference) |
| `tgs-lcm-k4-soft0.5` | single | -0.008 [-0.018, +0.002] (no difference) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.007 [-0.004, +0.017] (no difference) | -0.010 [-0.013, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5_late1.2` | single | -0.002 [-0.014, +0.009] (no difference) | -0.012 [-0.015, -0.009] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.012 [-0.017, -0.007] (lower) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-late1.1` | pair | +0.006 [+0.001, +0.012] (higher) | -0.005 [-0.007, -0.004] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.020 [+0.013, +0.026] (higher) | -0.003 [-0.005, -0.002] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | +0.002 [-0.003, +0.008] (no difference) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | +0.003 [-0.004, +0.009] (no difference) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.017 [+0.011, +0.024] (higher) | -0.006 [-0.007, -0.004] (lower) |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | +0.008 [+0.002, +0.015] (higher) | -0.010 [-0.011, -0.008] (lower) |

