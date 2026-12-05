# Gain-schedule ablation (K = 6, LCM-LoRA, one pass per step)

2655 cases per configuration; 23 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (439 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k6-cfg1-delay1` | 6 | 0.563 [0.551, 0.576] | 0.171 [0.167, 0.175] | 100.0% | 0.7% |
| `tgs-lcm-k6-delay2` | 6 | 0.539 [0.525, 0.553] | 0.198 [0.194, 0.202] | 100.0% | 1.3% |
| `tgs-lcm-k6-soft0.5` | 6 | 0.564 [0.551, 0.576] | 0.167 [0.163, 0.171] | 100.0% | 1.3% |
| `tgs-lcm-k6-soft0.5x2` | 6 | 0.542 [0.528, 0.555] | 0.189 [0.184, 0.193] | 100.0% | 0.0% |

## Two subjects (2193 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k6-cfg1-delay1` | 6 | 0.354 [0.345, 0.363] | 0.201 [0.199, 0.203] | 82.4% | 0.2% |
| `tgs-lcm-k6-delay2` | 6 | 0.396 [0.389, 0.402] | 0.216 [0.215, 0.218] | 94.3% | 0.2% |
| `tgs-lcm-k6-soft0.5` | 6 | 0.374 [0.366, 0.382] | 0.199 [0.197, 0.201] | 85.6% | 0.0% |
| `tgs-lcm-k6-soft0.5x2` | 6 | 0.420 [0.414, 0.426] | 0.213 [0.211, 0.214] | 97.8% | 0.2% |

## Paired differences from `c-lcm-k6-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `tgs-lcm-k6-delay2` | single | -0.024 [-0.034, -0.014] (lower) | +0.027 [+0.024, +0.031] (higher) |
| `tgs-lcm-k6-soft0.5` | single | +0.000 [-0.008, +0.009] (no difference) | -0.003 [-0.006, -0.000] (lower) |
| `tgs-lcm-k6-soft0.5x2` | single | -0.021 [-0.032, -0.011] (lower) | +0.018 [+0.014, +0.022] (higher) |
| `tgs-lcm-k6-delay2` | pair | +0.042 [+0.032, +0.050] (higher) | +0.015 [+0.014, +0.017] (higher) |
| `tgs-lcm-k6-soft0.5` | pair | +0.020 [+0.012, +0.028] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k6-soft0.5x2` | pair | +0.066 [+0.057, +0.075] (higher) | +0.012 [+0.010, +0.013] (higher) |

