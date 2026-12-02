# Gain-schedule ablation (K = 2, LCM-LoRA, one pass per step)

2655 cases per configuration; 212 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (366 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k2-cfg1-delay0` | 2 | 0.535 [0.519, 0.551] | 0.157 [0.153, 0.161] | 100.0% | 0.9% |
| `d-lcm-k2-cfg1.5-delay0` | 4 | 0.536 [0.520, 0.553] | 0.164 [0.160, 0.168] | 99.5% | 8.4% |
| `tgs-lcm-k2-delay1` | 2 | 0.410 [0.390, 0.430] | 0.217 [0.213, 0.221] | 98.1% | 5.8% |
| `tgs-lcm-k2-soft0.5` | 2 | 0.456 [0.438, 0.473] | 0.200 [0.196, 0.205] | 99.5% | 4.4% |
| `tgs-lcm-k2-soft_v` | 2 | 0.493 [0.477, 0.509] | 0.177 [0.173, 0.181] | 100.0% | 6.2% |

## Two subjects (2077 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k2-cfg1-delay0` | 2 | 0.409 [0.403, 0.415] | 0.185 [0.183, 0.186] | 97.9% | 0.0% |
| `d-lcm-k2-cfg1.5-delay0` | 4 | 0.380 [0.373, 0.387] | 0.180 [0.179, 0.182] | 94.6% | 0.1% |
| `tgs-lcm-k2-delay1` | 2 | 0.285 [0.277, 0.293] | 0.236 [0.235, 0.238] | 92.1% | 2.3% |
| `tgs-lcm-k2-soft0.5` | 2 | 0.317 [0.310, 0.324] | 0.227 [0.225, 0.229] | 95.3% | 1.5% |
| `tgs-lcm-k2-soft_v` | 2 | 0.318 [0.311, 0.326] | 0.213 [0.211, 0.214] | 95.2% | 2.3% |

## Paired differences from `c-lcm-k2-cfg1-delay0`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k2-cfg1.5-delay0` | single | +0.001 [-0.008, +0.010] (no difference) | +0.007 [+0.004, +0.009] (higher) |
| `tgs-lcm-k2-delay1` | single | -0.125 [-0.144, -0.106] (lower) | +0.060 [+0.055, +0.064] (higher) |
| `tgs-lcm-k2-soft0.5` | single | -0.079 [-0.096, -0.063] (lower) | +0.043 [+0.039, +0.047] (higher) |
| `tgs-lcm-k2-soft_v` | single | -0.042 [-0.058, -0.026] (lower) | +0.020 [+0.016, +0.024] (higher) |
| `d-lcm-k2-cfg1.5-delay0` | pair | -0.029 [-0.035, -0.024] (lower) | -0.005 [-0.006, -0.004] (lower) |
| `tgs-lcm-k2-delay1` | pair | -0.124 [-0.133, -0.116] (lower) | +0.052 [+0.050, +0.053] (higher) |
| `tgs-lcm-k2-soft0.5` | pair | -0.092 [-0.100, -0.084] (lower) | +0.042 [+0.041, +0.044] (higher) |
| `tgs-lcm-k2-soft_v` | pair | -0.091 [-0.099, -0.083] (lower) | +0.028 [+0.027, +0.029] (higher) |

## Paired differences from `d-lcm-k2-cfg1.5-delay0`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k2-cfg1-delay0` | single | -0.001 [-0.010, +0.008] (no difference) | -0.007 [-0.009, -0.004] (lower) |
| `tgs-lcm-k2-delay1` | single | -0.126 [-0.146, -0.107] (lower) | +0.053 [+0.049, +0.057] (higher) |
| `tgs-lcm-k2-soft0.5` | single | -0.081 [-0.097, -0.064] (lower) | +0.036 [+0.032, +0.041] (higher) |
| `tgs-lcm-k2-soft_v` | single | -0.043 [-0.059, -0.028] (lower) | +0.013 [+0.009, +0.017] (higher) |
| `c-lcm-k2-cfg1-delay0` | pair | +0.029 [+0.023, +0.035] (higher) | +0.005 [+0.004, +0.006] (higher) |
| `tgs-lcm-k2-delay1` | pair | -0.095 [-0.104, -0.086] (lower) | +0.056 [+0.055, +0.058] (higher) |
| `tgs-lcm-k2-soft0.5` | pair | -0.063 [-0.071, -0.054] (lower) | +0.047 [+0.045, +0.048] (higher) |
| `tgs-lcm-k2-soft_v` | pair | -0.062 [-0.071, -0.053] (lower) | +0.033 [+0.031, +0.034] (higher) |

