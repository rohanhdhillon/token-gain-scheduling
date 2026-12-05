# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

5310 cases per configuration; 87 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (859 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.557 [0.548, 0.567] | 0.189 [0.186, 0.192] | 100.0% | 1.4% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.574 [0.565, 0.583] | 0.193 [0.190, 0.196] | 100.0% | 1.4% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.579 [0.570, 0.588] | 0.184 [0.181, 0.187] | 100.0% | 1.7% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.576 [0.567, 0.585] | 0.189 [0.186, 0.192] | 100.0% | 1.9% |
| `tgs-lcm-k4-searched` | 4 | 0.571 [0.562, 0.581] | 0.189 [0.186, 0.192] | 100.0% | 1.1% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.563 [0.554, 0.572] | 0.184 [0.181, 0.187] | 100.0% | 0.8% |

## Two subjects (4364 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.416 [0.411, 0.421] | 0.212 [0.211, 0.213] | 93.2% | 0.2% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.430 [0.425, 0.436] | 0.214 [0.213, 0.215] | 92.6% | 0.1% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.453 [0.448, 0.457] | 0.208 [0.207, 0.209] | 96.7% | 0.3% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.429 [0.424, 0.434] | 0.211 [0.210, 0.212] | 93.5% | 0.4% |
| `tgs-lcm-k4-searched` | 4 | 0.451 [0.446, 0.455] | 0.216 [0.215, 0.217] | 97.8% | 0.4% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.434 [0.430, 0.439] | 0.209 [0.208, 0.210] | 96.3% | 0.2% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.017 [+0.010, +0.023] (higher) | +0.004 [+0.003, +0.006] (higher) |
| `tgs-lcm-k4-learned_l1` | single | +0.022 [+0.015, +0.029] (higher) | -0.005 [-0.007, -0.003] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.019 [+0.014, +0.023] (higher) | +0.000 [-0.000, +0.001] (no difference) |
| `tgs-lcm-k4-searched` | single | +0.014 [+0.007, +0.021] (higher) | +0.000 [-0.002, +0.002] (no difference) |
| `tgs-lcm-k4-soft0.5` | single | +0.006 [-0.000, +0.012] (no difference) | -0.005 [-0.007, -0.003] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.015 [+0.010, +0.019] (higher) | +0.002 [+0.001, +0.003] (higher) |
| `tgs-lcm-k4-learned_l1` | pair | +0.037 [+0.032, +0.041] (higher) | -0.004 [-0.004, -0.003] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | +0.013 [+0.011, +0.016] (higher) | -0.001 [-0.001, -0.000] (lower) |
| `tgs-lcm-k4-searched` | pair | +0.035 [+0.030, +0.040] (higher) | +0.004 [+0.003, +0.005] (higher) |
| `tgs-lcm-k4-soft0.5` | pair | +0.019 [+0.014, +0.023] (higher) | -0.003 [-0.004, -0.002] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.017 [-0.023, -0.010] (lower) | -0.004 [-0.006, -0.003] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.005 [-0.002, +0.012] (no difference) | -0.009 [-0.012, -0.007] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.002 [-0.005, +0.009] (no difference) | -0.004 [-0.006, -0.002] (lower) |
| `tgs-lcm-k4-searched` | single | -0.003 [-0.010, +0.005] (no difference) | -0.004 [-0.007, -0.002] (lower) |
| `tgs-lcm-k4-soft0.5` | single | -0.011 [-0.018, -0.004] (lower) | -0.009 [-0.011, -0.007] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.015 [-0.019, -0.010] (lower) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.022 [+0.017, +0.027] (higher) | -0.006 [-0.007, -0.005] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | -0.001 [-0.006, +0.003] (no difference) | -0.003 [-0.004, -0.002] (lower) |
| `tgs-lcm-k4-searched` | pair | +0.020 [+0.015, +0.026] (higher) | +0.001 [+0.001, +0.003] (higher) |
| `tgs-lcm-k4-soft0.5` | pair | +0.004 [-0.001, +0.009] (no difference) | -0.005 [-0.006, -0.004] (lower) |

