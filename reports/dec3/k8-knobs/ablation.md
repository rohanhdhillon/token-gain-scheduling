# Gain-schedule ablation (K = 8, LCM-LoRA, one pass per step)

2655 cases per configuration; 28 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (443 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k8-cfg1-delay2` | 8 | 0.532 [0.519, 0.545] | 0.188 [0.184, 0.192] | 99.5% | 0.7% |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.561 [0.548, 0.574] | 0.199 [0.195, 0.203] | 99.5% | 0.7% |
| `tgs-lcm-k8-late1.1` | 8 | 0.552 [0.539, 0.566] | 0.187 [0.182, 0.191] | 99.5% | 0.9% |
| `tgs-lcm-k8-soft0.5` | 8 | 0.544 [0.531, 0.557] | 0.181 [0.177, 0.185] | 100.0% | 0.0% |
| `tgs-lcm-k8-soft0.5_late1.1` | 8 | 0.562 [0.549, 0.574] | 0.179 [0.175, 0.183] | 100.0% | 0.4% |

## Two subjects (2184 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k8-cfg1-delay2` | 8 | 0.384 [0.376, 0.392] | 0.211 [0.209, 0.212] | 90.8% | 0.3% |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.412 [0.404, 0.420] | 0.216 [0.215, 0.218] | 89.1% | 0.1% |
| `tgs-lcm-k8-late1.1` | 8 | 0.404 [0.396, 0.412] | 0.209 [0.207, 0.210] | 90.8% | 0.5% |
| `tgs-lcm-k8-soft0.5` | 8 | 0.409 [0.402, 0.416] | 0.205 [0.204, 0.207] | 94.4% | 0.0% |
| `tgs-lcm-k8-soft0.5_late1.1` | 8 | 0.429 [0.421, 0.436] | 0.204 [0.202, 0.205] | 94.3% | 0.3% |

## Paired differences from `c-lcm-k8-cfg1-delay2`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k8-cfg1.5-delay2` | single | +0.029 [+0.019, +0.039] (higher) | +0.011 [+0.008, +0.014] (higher) |
| `tgs-lcm-k8-late1.1` | single | +0.020 [+0.016, +0.024] (higher) | -0.001 [-0.002, -0.001] (lower) |
| `tgs-lcm-k8-soft0.5` | single | +0.012 [+0.001, +0.022] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k8-soft0.5_late1.1` | single | +0.029 [+0.020, +0.039] (higher) | -0.009 [-0.012, -0.006] (lower) |
| `d-lcm-k8-cfg1.5-delay2` | pair | +0.028 [+0.021, +0.035] (higher) | +0.006 [+0.004, +0.007] (higher) |
| `tgs-lcm-k8-late1.1` | pair | +0.020 [+0.018, +0.023] (higher) | -0.002 [-0.002, -0.001] (lower) |
| `tgs-lcm-k8-soft0.5` | pair | +0.025 [+0.017, +0.033] (higher) | -0.006 [-0.007, -0.004] (lower) |
| `tgs-lcm-k8-soft0.5_late1.1` | pair | +0.045 [+0.036, +0.053] (higher) | -0.007 [-0.008, -0.006] (lower) |

## Paired differences from `d-lcm-k8-cfg1.5-delay2`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k8-cfg1-delay2` | single | -0.029 [-0.039, -0.018] (lower) | -0.011 [-0.014, -0.008] (lower) |
| `tgs-lcm-k8-late1.1` | single | -0.008 [-0.019, +0.003] (no difference) | -0.012 [-0.015, -0.010] (lower) |
| `tgs-lcm-k8-soft0.5` | single | -0.017 [-0.027, -0.007] (lower) | -0.018 [-0.022, -0.015] (lower) |
| `tgs-lcm-k8-soft0.5_late1.1` | single | +0.001 [-0.010, +0.011] (no difference) | -0.020 [-0.024, -0.017] (lower) |
| `c-lcm-k8-cfg1-delay2` | pair | -0.028 [-0.035, -0.021] (lower) | -0.006 [-0.007, -0.004] (lower) |
| `tgs-lcm-k8-late1.1` | pair | -0.008 [-0.015, -0.001] (lower) | -0.008 [-0.009, -0.006] (lower) |
| `tgs-lcm-k8-soft0.5` | pair | -0.003 [-0.011, +0.006] (no difference) | -0.011 [-0.012, -0.010] (lower) |
| `tgs-lcm-k8-soft0.5_late1.1` | pair | +0.017 [+0.008, +0.025] (higher) | -0.013 [-0.014, -0.011] (lower) |

