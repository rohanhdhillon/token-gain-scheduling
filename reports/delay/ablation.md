# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 63 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (427 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.558 [0.545, 0.572] | 0.182 [0.178, 0.186] | 100.0% | 1.3% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.577 [0.564, 0.589] | 0.189 [0.185, 0.193] | 100.0% | 0.9% |
| `tgs-lcm-k4-delay2` | 4 | 0.486 [0.471, 0.502] | 0.216 [0.212, 0.220] | 99.5% | 1.3% |
| `tgs-lcm-k4-nodelay` | 4 | 0.572 [0.559, 0.585] | 0.154 [0.150, 0.158] | 100.0% | 0.2% |
| `tgs-lcm-k4-ramp` | 4 | 0.491 [0.475, 0.506] | 0.214 [0.210, 0.218] | 99.3% | 0.9% |
| `tgs-lcm-k4-ramp_v` | 4 | 0.525 [0.510, 0.540] | 0.195 [0.191, 0.199] | 100.0% | 1.8% |
| `tgs-lcm-k4-soft0.25` | 4 | 0.560 [0.546, 0.573] | 0.179 [0.175, 0.184] | 100.0% | 1.3% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.564 [0.551, 0.576] | 0.178 [0.174, 0.182] | 100.0% | 0.9% |
| `tgs-lcm-k4-soft0.75` | 4 | 0.575 [0.561, 0.588] | 0.166 [0.162, 0.170] | 100.0% | 0.0% |
| `tgs-lcm-k4-soft_k0.5` | 4 | 0.573 [0.560, 0.585] | 0.173 [0.168, 0.177] | 100.0% | 0.0% |
| `tgs-lcm-k4-soft_v0.5` | 4 | 0.559 [0.545, 0.573] | 0.164 [0.160, 0.168] | 100.0% | 0.4% |

## Two subjects (2165 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.389 [0.381, 0.397] | 0.210 [0.209, 0.212] | 89.4% | 0.2% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.407 [0.398, 0.415] | 0.213 [0.211, 0.214] | 88.5% | 0.1% |
| `tgs-lcm-k4-delay2` | 4 | 0.340 [0.333, 0.348] | 0.235 [0.234, 0.237] | 93.9% | 0.5% |
| `tgs-lcm-k4-nodelay` | 4 | 0.440 [0.434, 0.446] | 0.186 [0.184, 0.187] | 97.2% | 0.0% |
| `tgs-lcm-k4-ramp` | 4 | 0.367 [0.359, 0.374] | 0.234 [0.232, 0.235] | 95.7% | 0.3% |
| `tgs-lcm-k4-ramp_v` | 4 | 0.391 [0.384, 0.398] | 0.221 [0.219, 0.222] | 95.8% | 0.4% |
| `tgs-lcm-k4-soft0.25` | 4 | 0.403 [0.395, 0.410] | 0.210 [0.208, 0.211] | 91.3% | 0.3% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.412 [0.405, 0.419] | 0.206 [0.204, 0.208] | 93.9% | 0.1% |
| `tgs-lcm-k4-soft0.75` | 4 | 0.436 [0.430, 0.443] | 0.197 [0.195, 0.199] | 95.8% | 0.2% |
| `tgs-lcm-k4-soft_k0.5` | 4 | 0.396 [0.388, 0.404] | 0.198 [0.196, 0.199] | 87.3% | 0.2% |
| `tgs-lcm-k4-soft_v0.5` | 4 | 0.406 [0.400, 0.413] | 0.198 [0.196, 0.199] | 93.3% | 0.3% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.018 [+0.010, +0.027] (higher) | +0.007 [+0.004, +0.010] (higher) |
| `tgs-lcm-k4-delay2` | single | -0.072 [-0.085, -0.059] (lower) | +0.034 [+0.031, +0.038] (higher) |
| `tgs-lcm-k4-nodelay` | single | +0.014 [+0.004, +0.024] (higher) | -0.027 [-0.031, -0.024] (lower) |
| `tgs-lcm-k4-ramp` | single | -0.068 [-0.081, -0.055] (lower) | +0.032 [+0.029, +0.036] (higher) |
| `tgs-lcm-k4-ramp_v` | single | -0.033 [-0.044, -0.022] (lower) | +0.013 [+0.010, +0.016] (higher) |
| `tgs-lcm-k4-soft0.25` | single | +0.002 [-0.007, +0.009] (no difference) | -0.002 [-0.005, -0.000] (lower) |
| `tgs-lcm-k4-soft0.5` | single | +0.005 [-0.003, +0.014] (no difference) | -0.004 [-0.007, -0.001] (lower) |
| `tgs-lcm-k4-soft0.75` | single | +0.017 [+0.006, +0.027] (higher) | -0.016 [-0.019, -0.012] (lower) |
| `tgs-lcm-k4-soft_k0.5` | single | +0.014 [+0.004, +0.024] (higher) | -0.009 [-0.013, -0.006] (lower) |
| `tgs-lcm-k4-soft_v0.5` | single | +0.000 [-0.009, +0.010] (no difference) | -0.018 [-0.021, -0.014] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.018 [+0.011, +0.025] (higher) | +0.003 [+0.001, +0.004] (higher) |
| `tgs-lcm-k4-delay2` | pair | -0.049 [-0.058, -0.039] (lower) | +0.025 [+0.024, +0.027] (higher) |
| `tgs-lcm-k4-nodelay` | pair | +0.051 [+0.042, +0.060] (higher) | -0.025 [-0.026, -0.023] (lower) |
| `tgs-lcm-k4-ramp` | pair | -0.023 [-0.031, -0.014] (lower) | +0.024 [+0.022, +0.025] (higher) |
| `tgs-lcm-k4-ramp_v` | pair | +0.002 [-0.006, +0.010] (no difference) | +0.010 [+0.009, +0.012] (higher) |
| `tgs-lcm-k4-soft0.25` | pair | +0.013 [+0.008, +0.019] (higher) | -0.001 [-0.002, +0.000] (no difference) |
| `tgs-lcm-k4-soft0.5` | pair | +0.023 [+0.015, +0.030] (higher) | -0.004 [-0.006, -0.003] (lower) |
| `tgs-lcm-k4-soft0.75` | pair | +0.047 [+0.039, +0.056] (higher) | -0.013 [-0.014, -0.012] (lower) |
| `tgs-lcm-k4-soft_k0.5` | pair | +0.007 [-0.003, +0.016] (no difference) | -0.013 [-0.014, -0.011] (lower) |
| `tgs-lcm-k4-soft_v0.5` | pair | +0.017 [+0.009, +0.026] (higher) | -0.013 [-0.014, -0.011] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.018 [-0.027, -0.010] (lower) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-delay2` | single | -0.090 [-0.103, -0.078] (lower) | +0.027 [+0.024, +0.031] (higher) |
| `tgs-lcm-k4-nodelay` | single | -0.005 [-0.015, +0.006] (no difference) | -0.035 [-0.039, -0.031] (lower) |
| `tgs-lcm-k4-ramp` | single | -0.086 [-0.099, -0.074] (lower) | +0.025 [+0.022, +0.028] (higher) |
| `tgs-lcm-k4-ramp_v` | single | -0.052 [-0.063, -0.041] (lower) | +0.006 [+0.003, +0.009] (higher) |
| `tgs-lcm-k4-soft0.25` | single | -0.017 [-0.025, -0.008] (lower) | -0.010 [-0.013, -0.007] (lower) |
| `tgs-lcm-k4-soft0.5` | single | -0.013 [-0.023, -0.004] (lower) | -0.011 [-0.014, -0.008] (lower) |
| `tgs-lcm-k4-soft0.75` | single | -0.002 [-0.012, +0.009] (no difference) | -0.023 [-0.027, -0.019] (lower) |
| `tgs-lcm-k4-soft_k0.5` | single | -0.004 [-0.014, +0.005] (no difference) | -0.016 [-0.020, -0.012] (lower) |
| `tgs-lcm-k4-soft_v0.5` | single | -0.018 [-0.028, -0.008] (lower) | -0.025 [-0.029, -0.021] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.018 [-0.025, -0.011] (lower) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-delay2` | pair | -0.066 [-0.076, -0.057] (lower) | +0.023 [+0.021, +0.024] (higher) |
| `tgs-lcm-k4-nodelay` | pair | +0.033 [+0.024, +0.042] (higher) | -0.027 [-0.028, -0.026] (lower) |
| `tgs-lcm-k4-ramp` | pair | -0.040 [-0.049, -0.032] (lower) | +0.021 [+0.020, +0.023] (higher) |
| `tgs-lcm-k4-ramp_v` | pair | -0.016 [-0.024, -0.007] (lower) | +0.008 [+0.006, +0.009] (higher) |
| `tgs-lcm-k4-soft0.25` | pair | -0.004 [-0.012, +0.003] (no difference) | -0.003 [-0.004, -0.002] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | +0.005 [-0.004, +0.013] (no difference) | -0.007 [-0.008, -0.006] (lower) |
| `tgs-lcm-k4-soft0.75` | pair | +0.030 [+0.021, +0.038] (higher) | -0.016 [-0.017, -0.014] (lower) |
| `tgs-lcm-k4-soft_k0.5` | pair | -0.011 [-0.021, -0.001] (lower) | -0.015 [-0.016, -0.014] (lower) |
| `tgs-lcm-k4-soft_v0.5` | pair | -0.000 [-0.010, +0.009] (no difference) | -0.015 [-0.017, -0.014] (lower) |

