# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 44 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (430 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.546 [0.532, 0.560] | 0.186 [0.182, 0.190] | 99.8% | 0.9% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.555 [0.541, 0.569] | 0.197 [0.193, 0.201] | 99.5% | 0.7% |
| `tgs-lcm-k4-late1.1` | 4 | 0.567 [0.553, 0.582] | 0.184 [0.179, 0.188] | 99.3% | 2.0% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.557 [0.543, 0.571] | 0.179 [0.175, 0.183] | 99.8% | 1.1% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.568 [0.554, 0.582] | 0.186 [0.182, 0.190] | 99.8% | 1.3% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.537 [0.522, 0.551] | 0.180 [0.176, 0.184] | 99.5% | 0.4% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.553 [0.538, 0.567] | 0.178 [0.174, 0.182] | 99.5% | 1.3% |

## Two subjects (2181 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.435 [0.428, 0.441] | 0.208 [0.206, 0.209] | 95.0% | 0.3% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.452 [0.446, 0.459] | 0.213 [0.212, 0.215] | 96.1% | 0.0% |
| `tgs-lcm-k4-late1.1` | 4 | 0.448 [0.441, 0.455] | 0.205 [0.203, 0.206] | 94.9% | 0.2% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.467 [0.461, 0.473] | 0.205 [0.203, 0.207] | 98.0% | 0.3% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.445 [0.438, 0.452] | 0.208 [0.206, 0.209] | 94.4% | 0.3% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.456 [0.450, 0.462] | 0.206 [0.204, 0.207] | 97.8% | 0.1% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.472 [0.465, 0.478] | 0.203 [0.202, 0.205] | 97.8% | 0.2% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.009 [-0.002, +0.020] (no difference) | +0.010 [+0.007, +0.013] (higher) |
| `tgs-lcm-k4-late1.1` | single | +0.021 [+0.015, +0.027] (higher) | -0.003 [-0.004, -0.002] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.010 [-0.001, +0.021] (no difference) | -0.007 [-0.011, -0.004] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.022 [+0.014, +0.029] (higher) | -0.000 [-0.002, +0.001] (no difference) |
| `tgs-lcm-k4-soft0.5` | single | -0.009 [-0.021, +0.002] (no difference) | -0.006 [-0.009, -0.003] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.007 [-0.005, +0.018] (no difference) | -0.008 [-0.011, -0.005] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.018 [+0.012, +0.024] (higher) | +0.005 [+0.004, +0.007] (higher) |
| `tgs-lcm-k4-late1.1` | pair | +0.013 [+0.010, +0.017] (higher) | -0.003 [-0.003, -0.002] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.033 [+0.026, +0.039] (higher) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | +0.010 [+0.006, +0.015] (higher) | +0.000 [-0.001, +0.001] (no difference) |
| `tgs-lcm-k4-soft0.5` | pair | +0.021 [+0.015, +0.027] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.037 [+0.031, +0.043] (higher) | -0.005 [-0.006, -0.003] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.009 [-0.020, +0.003] (no difference) | -0.010 [-0.014, -0.008] (lower) |
| `tgs-lcm-k4-late1.1` | single | +0.012 [+0.001, +0.024] (higher) | -0.013 [-0.016, -0.010] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.002 [-0.011, +0.014] (no difference) | -0.018 [-0.021, -0.014] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.013 [+0.002, +0.024] (higher) | -0.011 [-0.014, -0.008] (lower) |
| `tgs-lcm-k4-soft0.5` | single | -0.018 [-0.031, -0.005] (lower) | -0.017 [-0.020, -0.013] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | -0.002 [-0.015, +0.011] (no difference) | -0.019 [-0.023, -0.015] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.018 [-0.024, -0.012] (lower) | -0.005 [-0.007, -0.004] (lower) |
| `tgs-lcm-k4-late1.1` | pair | -0.004 [-0.011, +0.002] (no difference) | -0.008 [-0.009, -0.007] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.015 [+0.008, +0.022] (higher) | -0.008 [-0.009, -0.007] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | -0.007 [-0.014, -0.001] (lower) | -0.005 [-0.007, -0.004] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | +0.003 [-0.003, +0.010] (no difference) | -0.007 [-0.008, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.019 [+0.013, +0.026] (higher) | -0.010 [-0.011, -0.009] (lower) |

