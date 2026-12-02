# Gain-schedule ablation (K = 8, LCM-LoRA, one pass per step)

2655 cases per configuration; 30 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (439 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k8-cfg1-delay2` | 8 | 0.532 [0.518, 0.545] | 0.187 [0.183, 0.192] | 99.5% | 0.7% |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.561 [0.548, 0.574] | 0.199 [0.195, 0.203] | 99.5% | 0.7% |
| `tgs-lcm-k8-delay1` | 8 | 0.559 [0.547, 0.571] | 0.164 [0.160, 0.168] | 100.0% | 0.4% |
| `tgs-lcm-k8-delay3` | 8 | 0.516 [0.502, 0.529] | 0.207 [0.202, 0.211] | 100.0% | 1.1% |
| `tgs-lcm-k8-k1.5` | 8 | 0.542 [0.528, 0.555] | 0.164 [0.160, 0.168] | 99.3% | 0.2% |
| `tgs-lcm-k8-ramp` | 8 | 0.543 [0.531, 0.556] | 0.186 [0.182, 0.191] | 100.0% | 0.2% |
| `tgs-lcm-k8-soft0.5` | 8 | 0.544 [0.530, 0.556] | 0.180 [0.176, 0.185] | 100.0% | 0.0% |

## Two subjects (2186 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k8-cfg1-delay2` | 8 | 0.384 [0.377, 0.392] | 0.211 [0.209, 0.212] | 90.8% | 0.3% |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.412 [0.404, 0.420] | 0.216 [0.215, 0.218] | 89.1% | 0.1% |
| `tgs-lcm-k8-delay1` | 8 | 0.322 [0.313, 0.331] | 0.196 [0.194, 0.197] | 76.0% | 0.1% |
| `tgs-lcm-k8-delay3` | 8 | 0.389 [0.382, 0.396] | 0.220 [0.219, 0.222] | 97.3% | 0.2% |
| `tgs-lcm-k8-k1.5` | 8 | 0.324 [0.315, 0.333] | 0.189 [0.187, 0.191] | 85.5% | 0.1% |
| `tgs-lcm-k8-ramp` | 8 | 0.395 [0.388, 0.402] | 0.210 [0.209, 0.212] | 92.2% | 0.1% |
| `tgs-lcm-k8-soft0.5` | 8 | 0.409 [0.402, 0.416] | 0.205 [0.204, 0.207] | 94.4% | 0.0% |

## Paired differences from `c-lcm-k8-cfg1-delay2`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k8-cfg1.5-delay2` | single | +0.029 [+0.019, +0.040] (higher) | +0.011 [+0.009, +0.014] (higher) |
| `tgs-lcm-k8-delay1` | single | +0.027 [+0.017, +0.038] (higher) | -0.024 [-0.028, -0.020] (lower) |
| `tgs-lcm-k8-delay3` | single | -0.016 [-0.028, -0.004] (lower) | +0.019 [+0.016, +0.022] (higher) |
| `tgs-lcm-k8-k1.5` | single | +0.010 [-0.000, +0.020] (no difference) | -0.023 [-0.027, -0.019] (lower) |
| `tgs-lcm-k8-ramp` | single | +0.012 [+0.002, +0.022] (higher) | -0.001 [-0.003, +0.001] (no difference) |
| `tgs-lcm-k8-soft0.5` | single | +0.012 [+0.002, +0.023] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `d-lcm-k8-cfg1.5-delay2` | pair | +0.028 [+0.021, +0.035] (higher) | +0.006 [+0.004, +0.007] (higher) |
| `tgs-lcm-k8-delay1` | pair | -0.063 [-0.072, -0.053] (lower) | -0.015 [-0.016, -0.014] (lower) |
| `tgs-lcm-k8-delay3` | pair | +0.005 [-0.003, +0.013] (no difference) | +0.010 [+0.008, +0.011] (higher) |
| `tgs-lcm-k8-k1.5` | pair | -0.060 [-0.068, -0.052] (lower) | -0.022 [-0.023, -0.020] (lower) |
| `tgs-lcm-k8-ramp` | pair | +0.011 [+0.005, +0.017] (higher) | -0.000 [-0.001, +0.001] (no difference) |
| `tgs-lcm-k8-soft0.5` | pair | +0.025 [+0.017, +0.033] (higher) | -0.005 [-0.007, -0.004] (lower) |

## Paired differences from `d-lcm-k8-cfg1.5-delay2`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k8-cfg1-delay2` | single | -0.029 [-0.040, -0.019] (lower) | -0.011 [-0.014, -0.009] (lower) |
| `tgs-lcm-k8-delay1` | single | -0.002 [-0.013, +0.009] (no difference) | -0.035 [-0.039, -0.031] (lower) |
| `tgs-lcm-k8-delay3` | single | -0.045 [-0.058, -0.033] (lower) | +0.008 [+0.005, +0.011] (higher) |
| `tgs-lcm-k8-k1.5` | single | -0.019 [-0.031, -0.008] (lower) | -0.035 [-0.039, -0.031] (lower) |
| `tgs-lcm-k8-ramp` | single | -0.018 [-0.029, -0.007] (lower) | -0.013 [-0.016, -0.010] (lower) |
| `tgs-lcm-k8-soft0.5` | single | -0.017 [-0.028, -0.007] (lower) | -0.018 [-0.022, -0.015] (lower) |
| `c-lcm-k8-cfg1-delay2` | pair | -0.028 [-0.035, -0.021] (lower) | -0.006 [-0.007, -0.004] (lower) |
| `tgs-lcm-k8-delay1` | pair | -0.091 [-0.101, -0.080] (lower) | -0.021 [-0.022, -0.019] (lower) |
| `tgs-lcm-k8-delay3` | pair | -0.023 [-0.031, -0.015] (lower) | +0.004 [+0.003, +0.005] (higher) |
| `tgs-lcm-k8-k1.5` | pair | -0.088 [-0.097, -0.079] (lower) | -0.027 [-0.029, -0.026] (lower) |
| `tgs-lcm-k8-ramp` | pair | -0.017 [-0.024, -0.010] (lower) | -0.006 [-0.007, -0.005] (lower) |
| `tgs-lcm-k8-soft0.5` | pair | -0.003 [-0.011, +0.005] (no difference) | -0.011 [-0.012, -0.010] (lower) |

