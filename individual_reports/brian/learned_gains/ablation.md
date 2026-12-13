# Gain-schedule ablation (K = 4, LCM-LoRA, one pass per step)

2655 cases per configuration; 67 flagged in at least one configuration are dropped from the quality means (flag rates are over all cases). Intervals are 95% case bootstraps; differences are paired on identical cases.

![Identity against prompt alignment](identity_vs_alignment.png)

## One subject (427 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.556 [0.543, 0.570] | 0.181 [0.177, 0.185] | 100.0% | 1.3% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.576 [0.564, 0.589] | 0.188 [0.184, 0.192] | 100.0% | 0.9% |
| `tgs-lcm-k4-learned_all4_lambda_0.5` | 4 | 0.541 [0.526, 0.556] | 0.166 [0.162, 0.169] | 99.3% | 2.4% |
| `tgs-lcm-k4-learned_all4_lambda_1` | 4 | 0.575 [0.562, 0.588] | 0.177 [0.173, 0.182] | 100.0% | 1.6% |
| `tgs-lcm-k4-learned_all4_lambda_2` | 4 | 0.576 [0.563, 0.589] | 0.181 [0.177, 0.185] | 100.0% | 1.6% |

## Two subjects (2161 cases)

| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |
|---|---:|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | 0.388 [0.380, 0.396] | 0.211 [0.209, 0.212] | 89.3% | 0.1% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.407 [0.399, 0.416] | 0.213 [0.211, 0.215] | 88.3% | 0.1% |
| `tgs-lcm-k4-learned_all4_lambda_0.5` | 4 | 0.190 [0.181, 0.199] | 0.181 [0.180, 0.183] | 53.6% | 1.3% |
| `tgs-lcm-k4-learned_all4_lambda_1` | 4 | 0.431 [0.423, 0.437] | 0.204 [0.203, 0.206] | 94.3% | 0.4% |
| `tgs-lcm-k4-learned_all4_lambda_2` | 4 | 0.403 [0.395, 0.411] | 0.210 [0.208, 0.212] | 90.0% | 0.4% |

## Paired differences from `c-lcm-k4-cfg1-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `d-lcm-k4-cfg1.5-delay1` | single | +0.020 [+0.010, +0.030] (higher) | +0.007 [+0.005, +0.010] (higher) |
| `tgs-lcm-k4-learned_all4_lambda_0.5` | single | -0.015 [-0.029, -0.003] (lower) | -0.016 [-0.020, -0.012] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_1` | single | +0.018 [+0.008, +0.029] (higher) | -0.004 [-0.007, -0.001] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_2` | single | +0.020 [+0.013, +0.026] (higher) | -0.000 [-0.001, +0.001] (no difference) |
| `d-lcm-k4-cfg1.5-delay1` | pair | +0.019 [+0.012, +0.026] (higher) | +0.002 [+0.001, +0.004] (higher) |
| `tgs-lcm-k4-learned_all4_lambda_0.5` | pair | -0.199 [-0.208, -0.188] (lower) | -0.029 [-0.031, -0.028] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_1` | pair | +0.042 [+0.035, +0.050] (higher) | -0.006 [-0.007, -0.005] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_2` | pair | +0.015 [+0.010, +0.019] (higher) | -0.001 [-0.001, +0.000] (no difference) |

## Paired differences from `d-lcm-k4-cfg1.5-delay1`

| Configuration | Split | Δ identity | Δ prompt alignment |
|---|---|---:|---:|
| `c-lcm-k4-cfg1-delay1` | single | -0.020 [-0.029, -0.010] (lower) | -0.007 [-0.010, -0.005] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_0.5` | single | -0.035 [-0.048, -0.023] (lower) | -0.023 [-0.027, -0.019] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_1` | single | -0.002 [-0.011, +0.008] (no difference) | -0.011 [-0.014, -0.008] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_2` | single | -0.000 [-0.010, +0.009] (no difference) | -0.007 [-0.010, -0.005] (lower) |
| `c-lcm-k4-cfg1-delay1` | pair | -0.019 [-0.026, -0.012] (lower) | -0.002 [-0.003, -0.001] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_0.5` | pair | -0.217 [-0.228, -0.207] (lower) | -0.032 [-0.033, -0.030] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_1` | pair | +0.023 [+0.015, +0.032] (higher) | -0.009 [-0.010, -0.007] (lower) |
| `tgs-lcm-k4-learned_all4_lambda_2` | pair | -0.004 [-0.011, +0.003] (no difference) | -0.003 [-0.004, -0.002] (lower) |
