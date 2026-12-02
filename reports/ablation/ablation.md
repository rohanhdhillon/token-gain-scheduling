# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 185 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (391 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.559 [0.544, 0.573] | 0.182 [0.178, 0.186] | 100.0% | 1.3% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.577 [0.564, 0.591] | 0.189 [0.185, 0.193] | 100.0% | 0.9% |
| `tgs-lcm-k4-g0.75` | 4 | 0.385 [0.370, 0.401] | 0.211 [0.207, 0.216] | 100.0% | 0.4% |
| `tgs-lcm-k4-g1.25` | 4 | 0.507 [0.489, 0.524] | 0.157 [0.153, 0.161] | 99.7% | 4.9% |
| `tgs-lcm-k4-g1.5_first` | 4 | 0.530 [0.514, 0.547] | 0.170 [0.167, 0.174] | 98.7% | 3.6% |
| `tgs-lcm-k4-k1.5` | 4 | 0.568 [0.554, 0.583] | 0.161 [0.157, 0.164] | 100.0% | 0.7% |
| `tgs-lcm-k4-k1.5_v0.75` | 4 | 0.424 [0.410, 0.438] | 0.172 [0.168, 0.176] | 100.0% | 0.7% |
| `tgs-lcm-k4-k2` | 4 | 0.548 [0.532, 0.564] | 0.145 [0.141, 0.148] | 99.5% | 0.0% |
| `tgs-lcm-k4-k2_first` | 4 | 0.539 [0.522, 0.555] | 0.157 [0.153, 0.161] | 99.5% | 0.9% |
| `tgs-lcm-k4-v0.5` | 4 | 0.221 [0.207, 0.235] | 0.207 [0.202, 0.211] | 100.0% | 1.3% |
| `tgs-lcm-k4-v0.75` | 4 | 0.414 [0.401, 0.428] | 0.193 [0.189, 0.197] | 100.0% | 0.4% |
| `tgs-lcm-k4-v1.25` | 4 | 0.515 [0.499, 0.531] | 0.172 [0.167, 0.176] | 100.0% | 4.4% |

## Two subjects (2079 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.393 [0.385, 0.401] | 0.211 [0.209, 0.212] | 89.6% | 0.2% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.410 [0.402, 0.419] | 0.213 [0.211, 0.215] | 88.4% | 0.1% |
| `tgs-lcm-k4-g0.75` | 4 | 0.186 [0.179, 0.192] | 0.239 [0.238, 0.241] | 95.2% | 0.3% |
| `tgs-lcm-k4-g1.25` | 4 | 0.262 [0.253, 0.272] | 0.179 [0.178, 0.181] | 71.5% | 1.2% |
| `tgs-lcm-k4-g1.5_first` | 4 | 0.174 [0.165, 0.183] | 0.194 [0.192, 0.195] | 50.6% | 2.0% |
| `tgs-lcm-k4-k1.5` | 4 | 0.310 [0.300, 0.319] | 0.191 [0.189, 0.193] | 83.6% | 0.1% |
| `tgs-lcm-k4-k1.5_v0.75` | 4 | 0.253 [0.245, 0.260] | 0.205 [0.203, 0.207] | 90.6% | 0.1% |
| `tgs-lcm-k4-k2` | 4 | 0.209 [0.199, 0.218] | 0.169 [0.167, 0.171] | 83.5% | 0.0% |
| `tgs-lcm-k4-k2_first` | 4 | 0.298 [0.289, 0.307] | 0.193 [0.192, 0.195] | 82.1% | 0.2% |
| `tgs-lcm-k4-v0.5` | 4 | 0.111 [0.106, 0.116] | 0.231 [0.229, 0.232] | 94.8% | 0.5% |
| `tgs-lcm-k4-v0.75` | 4 | 0.282 [0.275, 0.288] | 0.222 [0.221, 0.224] | 94.9% | 0.3% |
| `tgs-lcm-k4-v1.25` | 4 | 0.302 [0.292, 0.311] | 0.192 [0.191, 0.194] | 76.2% | 1.2% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.018 [+0.009, +0.028] (higher) | +0.007 [+0.004, +0.010] (higher) |
| `tgs-lcm-k4-g0.75` | single | -0.173 [-0.187, -0.161] (lower) | +0.029 [+0.026, +0.033] (higher) |
| `tgs-lcm-k4-g1.25` | single | -0.052 [-0.066, -0.038] (lower) | -0.025 [-0.030, -0.021] (lower) |
| `tgs-lcm-k4-g1.5_first` | single | -0.028 [-0.041, -0.016] (lower) | -0.012 [-0.015, -0.007] (lower) |
| `tgs-lcm-k4-k1.5` | single | +0.009 [+0.001, +0.018] (higher) | -0.021 [-0.025, -0.018] (lower) |
| `tgs-lcm-k4-k1.5_v0.75` | single | -0.135 [-0.148, -0.123] (lower) | -0.010 [-0.014, -0.006] (lower) |
| `tgs-lcm-k4-k2` | single | -0.011 [-0.022, +0.000] (no difference) | -0.037 [-0.042, -0.033] (lower) |
| `tgs-lcm-k4-k2_first` | single | -0.020 [-0.033, -0.008] (lower) | -0.025 [-0.029, -0.021] (lower) |
| `tgs-lcm-k4-v0.5` | single | -0.338 [-0.353, -0.322] (lower) | +0.025 [+0.021, +0.029] (higher) |
| `tgs-lcm-k4-v0.75` | single | -0.145 [-0.157, -0.133] (lower) | +0.011 [+0.008, +0.014] (higher) |
| `tgs-lcm-k4-v1.25` | single | -0.044 [-0.057, -0.030] (lower) | -0.010 [-0.014, -0.007] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.017 [+0.010, +0.024] (higher) | +0.002 [+0.001, +0.004] (higher) |
| `tgs-lcm-k4-g0.75` | pair | -0.207 [-0.216, -0.199] (lower) | +0.029 [+0.027, +0.031] (higher) |
| `tgs-lcm-k4-g1.25` | pair | -0.131 [-0.140, -0.122] (lower) | -0.031 [-0.033, -0.029] (lower) |
| `tgs-lcm-k4-g1.5_first` | pair | -0.219 [-0.230, -0.209] (lower) | -0.017 [-0.019, -0.015] (lower) |
| `tgs-lcm-k4-k1.5` | pair | -0.083 [-0.093, -0.074] (lower) | -0.020 [-0.021, -0.018] (lower) |
| `tgs-lcm-k4-k1.5_v0.75` | pair | -0.140 [-0.148, -0.133] (lower) | -0.006 [-0.007, -0.004] (lower) |
| `tgs-lcm-k4-k2` | pair | -0.184 [-0.195, -0.174] (lower) | -0.042 [-0.044, -0.040] (lower) |
| `tgs-lcm-k4-k2_first` | pair | -0.094 [-0.104, -0.085] (lower) | -0.017 [-0.019, -0.016] (lower) |
| `tgs-lcm-k4-v0.5` | pair | -0.282 [-0.290, -0.273] (lower) | +0.020 [+0.018, +0.022] (higher) |
| `tgs-lcm-k4-v0.75` | pair | -0.111 [-0.118, -0.103] (lower) | +0.012 [+0.010, +0.013] (higher) |
| `tgs-lcm-k4-v1.25` | pair | -0.091 [-0.100, -0.083] (lower) | -0.018 [-0.020, -0.017] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.018 [-0.028, -0.009] (lower) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-g0.75` | single | -0.192 [-0.204, -0.180] (lower) | +0.022 [+0.019, +0.026] (higher) |
| `tgs-lcm-k4-g1.25` | single | -0.071 [-0.085, -0.057] (lower) | -0.032 [-0.037, -0.028] (lower) |
| `tgs-lcm-k4-g1.5_first` | single | -0.047 [-0.059, -0.035] (lower) | -0.019 [-0.022, -0.015] (lower) |
| `tgs-lcm-k4-k1.5` | single | -0.009 [-0.020, +0.001] (no difference) | -0.028 [-0.032, -0.024] (lower) |
| `tgs-lcm-k4-k1.5_v0.75` | single | -0.154 [-0.166, -0.142] (lower) | -0.017 [-0.021, -0.013] (lower) |
| `tgs-lcm-k4-k2` | single | -0.030 [-0.042, -0.017] (lower) | -0.044 [-0.049, -0.040] (lower) |
| `tgs-lcm-k4-k2_first` | single | -0.039 [-0.053, -0.025] (lower) | -0.032 [-0.036, -0.028] (lower) |
| `tgs-lcm-k4-v0.5` | single | -0.356 [-0.371, -0.341] (lower) | +0.018 [+0.014, +0.022] (higher) |
| `tgs-lcm-k4-v0.75` | single | -0.163 [-0.175, -0.152] (lower) | +0.004 [+0.000, +0.007] (higher) |
| `tgs-lcm-k4-v1.25` | single | -0.062 [-0.076, -0.049] (lower) | -0.017 [-0.021, -0.013] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.017 [-0.024, -0.010] (lower) | -0.002 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-g0.75` | pair | -0.225 [-0.234, -0.215] (lower) | +0.026 [+0.025, +0.028] (higher) |
| `tgs-lcm-k4-g1.25` | pair | -0.148 [-0.158, -0.139] (lower) | -0.033 [-0.035, -0.032] (lower) |
| `tgs-lcm-k4-g1.5_first` | pair | -0.236 [-0.247, -0.226] (lower) | -0.019 [-0.021, -0.017] (lower) |
| `tgs-lcm-k4-k1.5` | pair | -0.100 [-0.110, -0.091] (lower) | -0.022 [-0.024, -0.021] (lower) |
| `tgs-lcm-k4-k1.5_v0.75` | pair | -0.157 [-0.166, -0.149] (lower) | -0.008 [-0.010, -0.006] (lower) |
| `tgs-lcm-k4-k2` | pair | -0.202 [-0.212, -0.191] (lower) | -0.044 [-0.046, -0.042] (lower) |
| `tgs-lcm-k4-k2_first` | pair | -0.112 [-0.121, -0.102] (lower) | -0.020 [-0.021, -0.018] (lower) |
| `tgs-lcm-k4-v0.5` | pair | -0.299 [-0.308, -0.291] (lower) | +0.018 [+0.016, +0.020] (higher) |
| `tgs-lcm-k4-v0.75` | pair | -0.128 [-0.136, -0.120] (lower) | +0.009 [+0.008, +0.011] (higher) |
| `tgs-lcm-k4-v1.25` | pair | -0.109 [-0.118, -0.100] (lower) | -0.021 [-0.022, -0.019] (lower) |

