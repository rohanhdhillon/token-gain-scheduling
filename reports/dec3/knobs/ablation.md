# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 87 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (417 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.555 [0.541, 0.569] | 0.182 [0.178, 0.186] | 100.0% | 1.3% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.573 [0.559, 0.587] | 0.189 [0.185, 0.193] | 100.0% | 0.9% |
| `tgs-lcm-k4-late1.1` | 4 | 0.568 [0.553, 0.582] | 0.180 [0.176, 0.184] | 100.0% | 1.3% |
| `tgs-lcm-k4-late1.2` | 4 | 0.562 [0.548, 0.576] | 0.179 [0.175, 0.183] | 100.0% | 3.1% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.573 [0.559, 0.586] | 0.178 [0.173, 0.182] | 100.0% | 1.3% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.572 [0.558, 0.585] | 0.182 [0.178, 0.186] | 100.0% | 1.3% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.561 [0.548, 0.575] | 0.178 [0.174, 0.182] | 100.0% | 0.9% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.578 [0.565, 0.591] | 0.176 [0.172, 0.180] | 100.0% | 2.0% |
| `tgs-lcm-k4-soft0.5_late1.2` | 4 | 0.569 [0.556, 0.582] | 0.175 [0.171, 0.179] | 100.0% | 3.3% |
| `tgs-lcm-k4-soft0.5_late1.3` | 4 | 0.495 [0.479, 0.511] | 0.168 [0.164, 0.172] | 100.0% | 2.0% |
| `tgs-lcm-k4-soft0.5_latek1.2` | 4 | 0.561 [0.547, 0.575] | 0.176 [0.171, 0.180] | 100.0% | 1.8% |
| `tgs-lcm-k4-soft0.5_latev1.2` | 4 | 0.568 [0.555, 0.581] | 0.177 [0.173, 0.182] | 100.0% | 3.8% |

## Two subjects (2151 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.390 [0.382, 0.397] | 0.210 [0.209, 0.212] | 89.3% | 0.2% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.408 [0.399, 0.416] | 0.213 [0.211, 0.214] | 88.6% | 0.1% |
| `tgs-lcm-k4-late1.1` | 4 | 0.402 [0.394, 0.411] | 0.208 [0.206, 0.209] | 89.0% | 0.4% |
| `tgs-lcm-k4-late1.2` | 4 | 0.390 [0.382, 0.399] | 0.203 [0.201, 0.205] | 88.9% | 0.9% |
| `tgs-lcm-k4-learned_l1` | 4 | 0.432 [0.424, 0.439] | 0.204 [0.203, 0.206] | 94.3% | 0.3% |
| `tgs-lcm-k4-learned_l2` | 4 | 0.402 [0.394, 0.410] | 0.210 [0.208, 0.212] | 89.9% | 0.4% |
| `tgs-lcm-k4-soft0.5` | 4 | 0.412 [0.405, 0.419] | 0.206 [0.204, 0.207] | 93.8% | 0.1% |
| `tgs-lcm-k4-soft0.5_late1.1` | 4 | 0.426 [0.418, 0.433] | 0.204 [0.202, 0.205] | 93.4% | 0.4% |
| `tgs-lcm-k4-soft0.5_late1.2` | 4 | 0.412 [0.404, 0.419] | 0.200 [0.198, 0.201] | 93.0% | 0.6% |
| `tgs-lcm-k4-soft0.5_late1.3` | 4 | 0.352 [0.344, 0.360] | 0.192 [0.191, 0.194] | 92.1% | 0.9% |
| `tgs-lcm-k4-soft0.5_latek1.2` | 4 | 0.414 [0.407, 0.421] | 0.204 [0.202, 0.205] | 93.9% | 0.1% |
| `tgs-lcm-k4-soft0.5_latev1.2` | 4 | 0.417 [0.409, 0.424] | 0.203 [0.201, 0.204] | 92.9% | 0.5% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.018 [+0.009, +0.027] (higher) | +0.007 [+0.004, +0.010] (higher) |
| `tgs-lcm-k4-late1.1` | single | +0.013 [+0.009, +0.017] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-late1.2` | single | +0.008 [+0.000, +0.015] (higher) | -0.003 [-0.005, -0.002] (lower) |
| `tgs-lcm-k4-learned_l1` | single | +0.018 [+0.008, +0.028] (higher) | -0.004 [-0.007, -0.002] (lower) |
| `tgs-lcm-k4-learned_l2` | single | +0.017 [+0.009, +0.024] (higher) | +0.000 [-0.001, +0.001] (no difference) |
| `tgs-lcm-k4-soft0.5` | single | +0.007 [-0.003, +0.016] (no difference) | -0.004 [-0.007, -0.001] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.023 [+0.014, +0.032] (higher) | -0.006 [-0.009, -0.003] (lower) |
| `tgs-lcm-k4-soft0.5_late1.2` | single | +0.015 [+0.005, +0.024] (higher) | -0.007 [-0.010, -0.004] (lower) |
| `tgs-lcm-k4-soft0.5_late1.3` | single | -0.059 [-0.072, -0.046] (lower) | -0.014 [-0.017, -0.010] (lower) |
| `tgs-lcm-k4-soft0.5_latek1.2` | single | +0.006 [-0.003, +0.015] (no difference) | -0.006 [-0.009, -0.003] (lower) |
| `tgs-lcm-k4-soft0.5_latev1.2` | single | +0.013 [+0.004, +0.023] (higher) | -0.005 [-0.008, -0.002] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.018 [+0.011, +0.025] (higher) | +0.002 [+0.001, +0.004] (higher) |
| `tgs-lcm-k4-late1.1` | pair | +0.013 [+0.010, +0.016] (higher) | -0.003 [-0.003, -0.002] (lower) |
| `tgs-lcm-k4-late1.2` | pair | +0.001 [-0.004, +0.005] (no difference) | -0.007 [-0.008, -0.007] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.042 [+0.034, +0.050] (higher) | -0.006 [-0.007, -0.005] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | +0.012 [+0.008, +0.017] (higher) | -0.001 [-0.001, +0.000] (no difference) |
| `tgs-lcm-k4-soft0.5` | pair | +0.023 [+0.015, +0.030] (higher) | -0.005 [-0.006, -0.004] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.036 [+0.028, +0.044] (higher) | -0.007 [-0.008, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | +0.022 [+0.014, +0.030] (higher) | -0.011 [-0.012, -0.010] (lower) |
| `tgs-lcm-k4-soft0.5_late1.3` | pair | -0.038 [-0.046, -0.030] (lower) | -0.018 [-0.020, -0.017] (lower) |
| `tgs-lcm-k4-soft0.5_latek1.2` | pair | +0.024 [+0.017, +0.032] (higher) | -0.007 [-0.008, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5_latev1.2` | pair | +0.027 [+0.019, +0.035] (higher) | -0.008 [-0.009, -0.007] (lower) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.018 [-0.027, -0.009] (lower) | -0.007 [-0.009, -0.004] (lower) |
| `tgs-lcm-k4-late1.1` | single | -0.005 [-0.015, +0.004] (no difference) | -0.009 [-0.012, -0.006] (lower) |
| `tgs-lcm-k4-late1.2` | single | -0.011 [-0.021, -0.001] (lower) | -0.010 [-0.013, -0.007] (lower) |
| `tgs-lcm-k4-learned_l1` | single | -0.000 [-0.011, +0.010] (no difference) | -0.011 [-0.015, -0.008] (lower) |
| `tgs-lcm-k4-learned_l2` | single | -0.002 [-0.011, +0.008] (no difference) | -0.007 [-0.009, -0.004] (lower) |
| `tgs-lcm-k4-soft0.5` | single | -0.012 [-0.022, -0.002] (lower) | -0.011 [-0.014, -0.007] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | single | +0.005 [-0.005, +0.014] (no difference) | -0.013 [-0.016, -0.009] (lower) |
| `tgs-lcm-k4-soft0.5_late1.2` | single | -0.004 [-0.014, +0.006] (no difference) | -0.014 [-0.017, -0.010] (lower) |
| `tgs-lcm-k4-soft0.5_late1.3` | single | -0.078 [-0.092, -0.064] (lower) | -0.021 [-0.024, -0.017] (lower) |
| `tgs-lcm-k4-soft0.5_latek1.2` | single | -0.012 [-0.022, -0.002] (lower) | -0.013 [-0.017, -0.010] (lower) |
| `tgs-lcm-k4-soft0.5_latev1.2` | single | -0.005 [-0.015, +0.005] (no difference) | -0.012 [-0.015, -0.008] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.018 [-0.025, -0.011] (lower) | -0.002 [-0.004, -0.001] (lower) |
| `tgs-lcm-k4-late1.1` | pair | -0.005 [-0.012, +0.002] (no difference) | -0.005 [-0.006, -0.004] (lower) |
| `tgs-lcm-k4-late1.2` | pair | -0.017 [-0.024, -0.010] (lower) | -0.010 [-0.011, -0.009] (lower) |
| `tgs-lcm-k4-learned_l1` | pair | +0.024 [+0.015, +0.033] (higher) | -0.009 [-0.010, -0.007] (lower) |
| `tgs-lcm-k4-learned_l2` | pair | -0.006 [-0.013, +0.002] (no difference) | -0.003 [-0.004, -0.002] (lower) |
| `tgs-lcm-k4-soft0.5` | pair | +0.005 [-0.004, +0.013] (no difference) | -0.007 [-0.008, -0.006] (lower) |
| `tgs-lcm-k4-soft0.5_late1.1` | pair | +0.018 [+0.010, +0.027] (higher) | -0.009 [-0.011, -0.008] (lower) |
| `tgs-lcm-k4-soft0.5_late1.2` | pair | +0.004 [-0.005, +0.012] (no difference) | -0.013 [-0.015, -0.012] (lower) |
| `tgs-lcm-k4-soft0.5_late1.3` | pair | -0.056 [-0.065, -0.047] (lower) | -0.020 [-0.022, -0.019] (lower) |
| `tgs-lcm-k4-soft0.5_latek1.2` | pair | +0.006 [-0.002, +0.015] (no difference) | -0.009 [-0.011, -0.008] (lower) |
| `tgs-lcm-k4-soft0.5_latev1.2` | pair | +0.009 [+0.000, +0.018] (higher) | -0.010 [-0.012, -0.009] (lower) |

