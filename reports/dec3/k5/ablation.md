# Gain-schedule ablation (K = 5, LCM-LoRA, one pass per step)

2655 cases per configuration; 32 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (434 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k5-cfg1-delay1` | 5 | 0.558 [0.545, 0.571] | 0.175 [0.171, 0.179] | 100.0% | 0.7% |
| `tgs-lcm-k5-delay2` | 5 | 0.519 [0.504, 0.533] | 0.206 [0.202, 0.210] | 99.8% | 1.6% |
| `tgs-lcm-k5-soft0.5` | 5 | 0.558 [0.544, 0.570] | 0.172 [0.168, 0.176] | 100.0% | 1.1% |
| `tgs-lcm-k5-soft0.5x2` | 5 | 0.532 [0.517, 0.546] | 0.195 [0.191, 0.200] | 100.0% | 0.7% |

## Two subjects (2189 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k5-cfg1-delay1` | 5 | 0.379 [0.371, 0.387] | 0.207 [0.205, 0.209] | 86.5% | 0.3% |
| `tgs-lcm-k5-delay2` | 5 | 0.384 [0.376, 0.390] | 0.225 [0.224, 0.227] | 94.2% | 0.4% |
| `tgs-lcm-k5-soft0.5` | 5 | 0.396 [0.388, 0.404] | 0.202 [0.201, 0.204] | 89.9% | 0.0% |
| `tgs-lcm-k5-soft0.5x2` | 5 | 0.418 [0.412, 0.425] | 0.220 [0.219, 0.222] | 98.3% | 0.1% |

## Paired differences from `c-lcm-k5-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `tgs-lcm-k5-delay2` | single | -0.040 [-0.051, -0.028] (lower) | +0.031 [+0.027, +0.035] (higher) |
| `tgs-lcm-k5-soft0.5` | single | -0.001 [-0.010, +0.008] (no difference) | -0.003 [-0.006, -0.000] (lower) |
| `tgs-lcm-k5-soft0.5x2` | single | -0.027 [-0.037, -0.016] (lower) | +0.020 [+0.017, +0.024] (higher) |
| `tgs-lcm-k5-delay2` | pair | +0.004 [-0.005, +0.013] (no difference) | +0.018 [+0.017, +0.020] (higher) |
| `tgs-lcm-k5-soft0.5` | pair | +0.016 [+0.009, +0.024] (higher) | -0.005 [-0.006, -0.003] (lower) |
| `tgs-lcm-k5-soft0.5x2` | pair | +0.039 [+0.031, +0.048] (higher) | +0.013 [+0.012, +0.015] (higher) |

