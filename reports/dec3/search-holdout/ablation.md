# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2490 cases per configuration; 62 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (573 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.546 [0.534, 0.558] | 0.187 [0.184, 0.191] | 100.0% | 1.0% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.564 [0.552, 0.575] | 0.190 [0.187, 0.194] | 100.0% | 1.3% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.565 [0.553, 0.577] | 0.181 [0.178, 0.185] | 100.0% | 1.3% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.563 [0.551, 0.575] | 0.187 [0.183, 0.191] | 100.0% | 1.7% |
| `tgs-lcm-k4-searched` | 4 | 0.553 [0.540, 0.565] | 0.186 [0.182, 0.190] | 100.0% | 1.2% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.552 [0.541, 0.564] | 0.182 [0.179, 0.186] | 100.0% | 0.5% |

## Two subjects (1855 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.411 [0.403, 0.418] | 0.211 [0.209, 0.213] | 93.5% | 0.3% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.423 [0.415, 0.431] | 0.214 [0.212, 0.215] | 93.1% | 0.3% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.446 [0.439, 0.453] | 0.206 [0.204, 0.208] | 97.3% | 0.7% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.419 [0.411, 0.427] | 0.210 [0.208, 0.212] | 94.0% | 0.8% |
| `tgs-lcm-k4-searched` | 4 | 0.438 [0.431, 0.445] | 0.212 [0.210, 0.214] | 98.0% | 0.7% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.427 [0.420, 0.434] | 0.207 [0.205, 0.209] | 96.8% | 0.3% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.018 [+0.009, +0.026] (higher) | +0.003 [+0.001, +0.005] (higher) |
| `tgs-lcm-k4-learned_l1` | single | +0.019 [+0.011, +0.027] (higher) | -0.006 [-0.008, -0.004] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.017 [+0.012, +0.023] (higher) | -0.000 [-0.001, +0.001] (no difference) |
| `tgs-lcm-k4-searched` | single | +0.006 [-0.002, +0.015] (no difference) | -0.001 [-0.004, +0.001] (no difference) |
| `tgs-lcm-k4-soft0.5` | single | +0.006 [-0.002, +0.014] (no difference) | -0.005 [-0.007, -0.003] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.013 [+0.006, +0.019] (higher) | +0.003 [+0.001, +0.004] (higher) |
| `tgs-lcm-k4-learned_l1` | pair | +0.035 [+0.028, +0.043] (higher) | -0.005 [-0.006, -0.003] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | +0.009 [+0.004, +0.013] (higher) | -0.001 [-0.001, +0.000] (no difference) |
| `tgs-lcm-k4-searched` | pair | +0.027 [+0.020, +0.035] (higher) | +0.001 [-0.000, +0.003] (no difference) |
| `tgs-lcm-k4-soft0.5` | pair | +0.016 [+0.009, +0.024] (higher) | -0.004 [-0.005, -0.003] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.018 [-0.026, -0.009] (lower) | -0.003 [-0.005, -0.001] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.001 [-0.008, +0.011] (no difference) | -0.009 [-0.012, -0.006] (lower) |
| `tgs-lcm-k4-learned_l2` | single | -0.000 [-0.009, +0.008] (no difference) | -0.003 [-0.005, -0.001] (lower) |
| `tgs-lcm-k4-searched` | single | -0.011 [-0.021, -0.001] (lower) | -0.004 [-0.007, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5` | single | -0.011 [-0.020, -0.002] (lower) | -0.008 [-0.011, -0.005] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.013 [-0.019, -0.006] (lower) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.023 [+0.014, +0.031] (higher) | -0.007 [-0.009, -0.006] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | -0.004 [-0.011, +0.003] (no difference) | -0.003 [-0.005, -0.002] (lower) |
| `tgs-lcm-k4-searched` | pair | +0.015 [+0.006, +0.023] (higher) | -0.002 [-0.003, -0.000] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | +0.003 [-0.005, +0.011] (no difference) | -0.007 [-0.008, -0.005] (lower) |

