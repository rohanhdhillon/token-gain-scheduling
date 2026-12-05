# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 45 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (427 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.554 [0.540, 0.568] | 0.181 [0.177, 0.185] | 100.0% | 1.3% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.573 [0.560, 0.586] | 0.188 [0.184, 0.192] | 100.0% | 0.9% |
| `tgs-lcm-k4-mid0.8` | 4 | 0.537 [0.522, 0.551] | 0.193 [0.189, 0.197] | 100.0% | 1.1% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.561 [0.548, 0.574] | 0.177 [0.173, 0.181] | 100.0% | 0.9% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.577 [0.564, 0.590] | 0.175 [0.171, 0.179] | 100.0% | 2.0% |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | 4 | 0.554 [0.539, 0.568] | 0.190 [0.185, 0.194] | 100.0% | 1.3% |
| `tgs-lcm-k4-soft0.5_mid0.8` | 4 | 0.546 [0.531, 0.560] | 0.187 [0.182, 0.191] | 100.0% | 0.7% |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | 4 | 0.565 [0.551, 0.579] | 0.184 [0.179, 0.188] | 100.0% | 0.7% |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | 4 | 0.572 [0.558, 0.585] | 0.181 [0.177, 0.185] | 100.0% | 1.3% |

## Two subjects (2183 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.389 [0.381, 0.397] | 0.210 [0.209, 0.212] | 89.3% | 0.2% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.406 [0.398, 0.414] | 0.213 [0.211, 0.214] | 88.3% | 0.1% |
| `tgs-lcm-k4-mid0.8` | 4 | 0.403 [0.396, 0.410] | 0.222 [0.221, 0.224] | 95.0% | 0.1% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.411 [0.404, 0.418] | 0.206 [0.204, 0.207] | 93.9% | 0.1% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.425 [0.418, 0.432] | 0.203 [0.202, 0.205] | 93.4% | 0.4% |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | 4 | 0.428 [0.421, 0.434] | 0.219 [0.218, 0.221] | 97.8% | 0.2% |
| `tgs-lcm-k4-soft0.5_mid0.8` | 4 | 0.424 [0.418, 0.430] | 0.217 [0.215, 0.219] | 97.7% | 0.0% |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | 4 | 0.443 [0.436, 0.449] | 0.214 [0.212, 0.216] | 97.7% | 0.1% |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | 4 | 0.438 [0.431, 0.444] | 0.209 [0.207, 0.211] | 96.1% | 0.3% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.019 [+0.010, +0.028] (higher) | +0.007 [+0.004, +0.010] (higher) |
| `tgs-lcm-k4-mid0.8` | single | -0.017 [-0.028, -0.007] (lower) | +0.012 [+0.009, +0.014] (higher) |
| `tgs-lcm-k4-soft0.5` | single | +0.007 [-0.003, +0.016] (no difference) | -0.004 [-0.007, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.023 [+0.015, +0.031] (higher) | -0.006 [-0.009, -0.003] (lower) |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | single | +0.000 [-0.011, +0.010] (no difference) | +0.009 [+0.005, +0.012] (higher) |
| `tgs-lcm-k4-soft0.5_mid0.8` | single | -0.008 [-0.019, +0.002] (no difference) | +0.005 [+0.002, +0.009] (higher) |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | single | +0.011 [+0.001, +0.021] (higher) | +0.002 [-0.001, +0.006] (no difference) |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | single | +0.017 [+0.008, +0.027] (higher) | -0.000 [-0.003, +0.003] (no difference) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.017 [+0.010, +0.024] (higher) | +0.003 [+0.001, +0.004] (higher) |
| `tgs-lcm-k4-mid0.8` | pair | +0.014 [+0.007, +0.021] (higher) | +0.012 [+0.011, +0.013] (higher) |
| `tgs-lcm-k4-soft0.5` | pair | +0.023 [+0.015, +0.030] (higher) | -0.005 [-0.006, -0.003] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.036 [+0.028, +0.044] (higher) | -0.007 [-0.008, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | pair | +0.039 [+0.031, +0.047] (higher) | +0.009 [+0.008, +0.010] (higher) |
| `tgs-lcm-k4-soft0.5_mid0.8` | pair | +0.035 [+0.027, +0.043] (higher) | +0.007 [+0.006, +0.008] (higher) |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | pair | +0.054 [+0.046, +0.062] (higher) | +0.004 [+0.002, +0.005] (higher) |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | pair | +0.049 [+0.041, +0.056] (higher) | -0.001 [-0.003, -0.000] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.019 [-0.028, -0.010] (lower) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-mid0.8` | single | -0.036 [-0.046, -0.026] (lower) | +0.005 [+0.002, +0.007] (higher) |
| `tgs-lcm-k4-soft0.5` | single | -0.012 [-0.022, -0.003] (lower) | -0.011 [-0.014, -0.008] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.004 [-0.005, +0.013] (no difference) | -0.013 [-0.016, -0.010] (lower) |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | single | -0.019 [-0.030, -0.009] (lower) | +0.001 [-0.002, +0.005] (no difference) |
| `tgs-lcm-k4-soft0.5_mid0.8` | single | -0.027 [-0.037, -0.017] (lower) | -0.002 [-0.005, +0.002] (no difference) |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | single | -0.008 [-0.018, +0.002] (no difference) | -0.005 [-0.008, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | single | -0.002 [-0.012, +0.008] (no difference) | -0.007 [-0.011, -0.004] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.017 [-0.024, -0.010] (lower) | -0.003 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-mid0.8` | pair | -0.003 [-0.011, +0.004] (no difference) | +0.009 [+0.008, +0.011] (higher) |
| `tgs-lcm-k4-soft0.5` | pair | +0.005 [-0.003, +0.014] (no difference) | -0.007 [-0.008, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.019 [+0.010, +0.028] (higher) | -0.009 [-0.011, -0.008] (lower) |
| `tgs-lcm-k4-soft0.5_mid0.7_late1.1` | pair | +0.022 [+0.013, +0.030] (higher) | +0.006 [+0.005, +0.008] (higher) |
| `tgs-lcm-k4-soft0.5_mid0.8` | pair | +0.018 [+0.009, +0.026] (higher) | +0.004 [+0.003, +0.006] (higher) |
| `tgs-lcm-k4-soft0.5_mid0.8_late1.1` | pair | +0.037 [+0.028, +0.045] (higher) | +0.001 [-0.000, +0.002] (no difference) |
| `tgs-lcm-k4-soft0.5_mid0.9_late1.1` | pair | +0.032 [+0.023, +0.040] (higher) | -0.004 [-0.005, -0.003] (lower) |

