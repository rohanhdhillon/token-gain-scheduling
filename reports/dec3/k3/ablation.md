# Gain-schedule ablation (K = 3, LCM-LoRA, one pass per step)

2655 cases per configuration; 39 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (433 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k3-cfg1-delay1` | 3 | 0.529 [0.514, 0.544] | 0.196 [0.192, 0.200] | 100.0% | 2.2% |
| `tgs-lcm-k3-delay0` | 3 | 0.570 [0.556, 0.584] | 0.155 [0.151, 0.159] | 100.0% | 0.2% |
| `tgs-lcm-k3-soft0.5` | 3 | 0.543 [0.529, 0.557] | 0.189 [0.184, 0.193] | 100.0% | 2.0% |

## Two subjects (2183 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k3-cfg1-delay1` | 3 | 0.388 [0.380, 0.395] | 0.218 [0.216, 0.220] | 94.2% | 0.5% |
| `tgs-lcm-k3-delay0` | 3 | 0.442 [0.437, 0.448] | 0.184 [0.182, 0.185] | 97.7% | 0.1% |
| `tgs-lcm-k3-soft0.5` | 3 | 0.410 [0.403, 0.416] | 0.212 [0.210, 0.214] | 96.7% | 0.4% |

## Paired differences from `c-lcm-k3-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `tgs-lcm-k3-delay0` | single | +0.040 [+0.030, +0.051] (higher) | -0.041 [-0.045, -0.037] (lower) |
| `tgs-lcm-k3-soft0.5` | single | +0.013 [+0.003, +0.023] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k3-delay0` | pair | +0.054 [+0.046, +0.063] (higher) | -0.034 [-0.036, -0.033] (lower) |
| `tgs-lcm-k3-soft0.5` | pair | +0.022 [+0.015, +0.029] (higher) | -0.006 [-0.007, -0.005] (lower) |

