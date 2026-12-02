# Baseline evaluation results

Scored 2655 matched cases per configuration. 57 cases were safety-flagged in at least one configuration and are excluded, leaving **419 single-subject and 2179 two-subject cases** in every configuration. Intervals are 95% bootstrap intervals over cases.

![Quality versus NFE](quality_vs_nfe.png)

## Quality, single subject

| Configuration | NFE | Identity | Prompt alignment | Face detected | Identity when detected |
|---|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 0.595 [0.583, 0.608] | 0.194 [0.190, 0.198] | 100.0% | 0.595 |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 0.580 [0.566, 0.593] | 0.189 [0.185, 0.193] | 99.8% | 0.581 |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 0.591 [0.578, 0.604] | 0.191 [0.187, 0.195] | 99.8% | 0.592 |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 0.596 [0.584, 0.608] | 0.191 [0.187, 0.195] | 100.0% | 0.596 |
| `c-lcm-k4-cfg1-delay1` | 4 | 0.551 [0.537, 0.565] | 0.181 [0.176, 0.185] | 100.0% | 0.551 |
| `c-lcm-k6-cfg1-delay1` | 6 | 0.561 [0.549, 0.573] | 0.170 [0.166, 0.174] | 100.0% | 0.561 |
| `c-lcm-k8-cfg1-delay2` | 8 | 0.531 [0.517, 0.544] | 0.187 [0.182, 0.191] | 99.5% | 0.533 |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.573 [0.560, 0.586] | 0.188 [0.184, 0.192] | 100.0% | 0.573 |
| `d-lcm-k4-cfg2-delay1` | 8 | 0.561 [0.548, 0.574] | 0.193 [0.189, 0.197] | 100.0% | 0.561 |
| `d-lcm-k6-cfg1.5-delay1` | 12 | 0.580 [0.567, 0.593] | 0.177 [0.173, 0.181] | 100.0% | 0.580 |
| `d-lcm-k6-cfg2-delay1` | 12 | 0.572 [0.559, 0.586] | 0.183 [0.178, 0.187] | 99.5% | 0.575 |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.559 [0.546, 0.573] | 0.199 [0.195, 0.203] | 99.5% | 0.562 |
| `d-lcm-k8-cfg2-delay2` | 16 | 0.560 [0.546, 0.574] | 0.204 [0.199, 0.208] | 99.3% | 0.565 |

## Quality, two subjects

| Configuration | NFE | Identity | Prompt alignment | Face detected | Identity when detected |
|---|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 0.470 [0.464, 0.476] | 0.222 [0.220, 0.223] | 96.3% | 0.488 |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 0.475 [0.470, 0.480] | 0.217 [0.215, 0.219] | 97.6% | 0.486 |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 0.480 [0.475, 0.486] | 0.219 [0.218, 0.221] | 97.6% | 0.492 |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 0.481 [0.475, 0.486] | 0.219 [0.218, 0.221] | 97.2% | 0.494 |
| `c-lcm-k4-cfg1-delay1` | 4 | 0.388 [0.381, 0.396] | 0.210 [0.209, 0.212] | 89.4% | 0.434 |
| `c-lcm-k6-cfg1-delay1` | 6 | 0.355 [0.346, 0.364] | 0.201 [0.200, 0.203] | 82.4% | 0.432 |
| `c-lcm-k8-cfg1-delay2` | 8 | 0.384 [0.377, 0.392] | 0.211 [0.209, 0.212] | 90.7% | 0.424 |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.407 [0.398, 0.415] | 0.213 [0.211, 0.214] | 88.3% | 0.460 |
| `d-lcm-k4-cfg2-delay1` | 8 | 0.368 [0.360, 0.377] | 0.211 [0.210, 0.213] | 83.9% | 0.439 |
| `d-lcm-k6-cfg1.5-delay1` | 12 | 0.376 [0.367, 0.385] | 0.207 [0.205, 0.208] | 80.1% | 0.469 |
| `d-lcm-k6-cfg2-delay1` | 12 | 0.366 [0.356, 0.375] | 0.210 [0.208, 0.211] | 77.6% | 0.471 |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.413 [0.404, 0.421] | 0.216 [0.215, 0.218] | 89.3% | 0.462 |
| `d-lcm-k8-cfg2-delay2` | 16 | 0.395 [0.387, 0.404] | 0.220 [0.218, 0.221] | 85.3% | 0.463 |

## Paired differences

Each row is configuration minus baseline on identical cases. *Lower* or *higher* means the 95% interval excludes zero.

| Configuration | Baseline | Split | Δ identity | Δ prompt alignment |
|---|---|---|---:|---:|
| `b-dpmpp-k10-cfg5-delay2` | `a-pndm-k50-cfg5-delay11` | single | -0.016 [-0.024, -0.008] (lower) | -0.005 [-0.008, -0.002] (lower) |
| `b-dpmpp-k10-cfg5-delay2` | `a-pndm-k50-cfg5-delay11` | pair | 0.005 [0.000, 0.010] (higher) | -0.004 [-0.005, -0.003] (lower) |
| `b-dpmpp-k15-cfg5-delay3` | `a-pndm-k50-cfg5-delay11` | single | -0.004 [-0.011, 0.002] (no difference) | -0.003 [-0.005, -0.000] (lower) |
| `b-dpmpp-k15-cfg5-delay3` | `a-pndm-k50-cfg5-delay11` | pair | 0.011 [0.006, 0.015] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `b-dpmpp-k20-cfg5-delay4` | `a-pndm-k50-cfg5-delay11` | single | 0.000 [-0.006, 0.007] (no difference) | -0.003 [-0.005, -0.000] (lower) |
| `b-dpmpp-k20-cfg5-delay4` | `a-pndm-k50-cfg5-delay11` | pair | 0.011 [0.007, 0.015] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `c-lcm-k4-cfg1-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.044 [-0.057, -0.032] (lower) | -0.013 [-0.017, -0.009] (lower) |
| `c-lcm-k4-cfg1-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.081 [-0.089, -0.073] (lower) | -0.011 [-0.013, -0.010] (lower) |
| `c-lcm-k6-cfg1-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.034 [-0.045, -0.023] (lower) | -0.024 [-0.028, -0.020] (lower) |
| `c-lcm-k6-cfg1-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.114 [-0.124, -0.105] (lower) | -0.020 [-0.022, -0.019] (lower) |
| `c-lcm-k8-cfg1-delay2` | `a-pndm-k50-cfg5-delay11` | single | -0.065 [-0.076, -0.053] (lower) | -0.007 [-0.012, -0.003] (lower) |
| `c-lcm-k8-cfg1-delay2` | `a-pndm-k50-cfg5-delay11` | pair | -0.085 [-0.094, -0.077] (lower) | -0.011 [-0.012, -0.009] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.022 [-0.033, -0.012] (lower) | -0.006 [-0.009, -0.002] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.063 [-0.071, -0.055] (lower) | -0.009 [-0.010, -0.007] (lower) |
| `d-lcm-k4-cfg2-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.035 [-0.045, -0.024] (lower) | -0.001 [-0.005, 0.003] (no difference) |
| `d-lcm-k4-cfg2-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.101 [-0.111, -0.092] (lower) | -0.010 [-0.012, -0.009] (lower) |
| `d-lcm-k6-cfg1.5-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.015 [-0.026, -0.005] (lower) | -0.017 [-0.021, -0.013] (lower) |
| `d-lcm-k6-cfg1.5-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.094 [-0.103, -0.084] (lower) | -0.015 [-0.017, -0.014] (lower) |
| `d-lcm-k6-cfg2-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.023 [-0.033, -0.013] (lower) | -0.011 [-0.015, -0.007] (lower) |
| `d-lcm-k6-cfg2-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.104 [-0.114, -0.094] (lower) | -0.012 [-0.013, -0.010] (lower) |
| `d-lcm-k8-cfg1.5-delay2` | `a-pndm-k50-cfg5-delay11` | single | -0.036 [-0.048, -0.024] (lower) | 0.005 [0.001, 0.009] (higher) |
| `d-lcm-k8-cfg1.5-delay2` | `a-pndm-k50-cfg5-delay11` | pair | -0.057 [-0.066, -0.049] (lower) | -0.005 [-0.007, -0.004] (lower) |
| `d-lcm-k8-cfg2-delay2` | `a-pndm-k50-cfg5-delay11` | single | -0.035 [-0.047, -0.024] (lower) | 0.010 [0.006, 0.014] (higher) |
| `d-lcm-k8-cfg2-delay2` | `a-pndm-k50-cfg5-delay11` | pair | -0.074 [-0.084, -0.066] (lower) | -0.002 [-0.003, -0.000] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | `c-lcm-k4-cfg1-delay1` | single | 0.022 [0.012, 0.032] (higher) | 0.008 [0.005, 0.011] (higher) |
| `d-lcm-k4-cfg1.5-delay1` | `c-lcm-k4-cfg1-delay1` | pair | 0.018 [0.011, 0.025] (higher) | 0.002 [0.001, 0.003] (higher) |
| `d-lcm-k4-cfg1.5-delay1` | `c-lcm-k8-cfg1-delay2` | single | 0.042 [0.031, 0.054] (higher) | 0.002 [-0.002, 0.005] (no difference) |
| `d-lcm-k4-cfg1.5-delay1` | `c-lcm-k8-cfg1-delay2` | pair | 0.022 [0.014, 0.030] (higher) | 0.002 [0.001, 0.003] (higher) |
| `d-lcm-k4-cfg2-delay1` | `c-lcm-k4-cfg1-delay1` | single | 0.010 [-0.001, 0.021] (no difference) | 0.013 [0.009, 0.016] (higher) |
| `d-lcm-k4-cfg2-delay1` | `c-lcm-k4-cfg1-delay1` | pair | -0.020 [-0.028, -0.012] (lower) | 0.001 [-0.000, 0.002] (no difference) |
| `d-lcm-k4-cfg2-delay1` | `c-lcm-k8-cfg1-delay2` | single | 0.030 [0.019, 0.041] (higher) | 0.007 [0.003, 0.010] (higher) |
| `d-lcm-k4-cfg2-delay1` | `c-lcm-k8-cfg1-delay2` | pair | -0.016 [-0.024, -0.008] (lower) | 0.001 [-0.001, 0.002] (no difference) |
| `d-lcm-k6-cfg1.5-delay1` | `c-lcm-k6-cfg1-delay1` | single | 0.019 [0.010, 0.028] (higher) | 0.008 [0.005, 0.010] (higher) |
| `d-lcm-k6-cfg1.5-delay1` | `c-lcm-k6-cfg1-delay1` | pair | 0.020 [0.013, 0.028] (higher) | 0.005 [0.004, 0.007] (higher) |
| `d-lcm-k6-cfg2-delay1` | `c-lcm-k6-cfg1-delay1` | single | 0.011 [0.001, 0.022] (higher) | 0.013 [0.009, 0.016] (higher) |
| `d-lcm-k6-cfg2-delay1` | `c-lcm-k6-cfg1-delay1` | pair | 0.010 [0.001, 0.019] (higher) | 0.009 [0.007, 0.010] (higher) |
| `d-lcm-k8-cfg1.5-delay2` | `c-lcm-k8-cfg1-delay2` | single | 0.029 [0.018, 0.039] (higher) | 0.012 [0.009, 0.015] (higher) |
| `d-lcm-k8-cfg1.5-delay2` | `c-lcm-k8-cfg1-delay2` | pair | 0.028 [0.021, 0.036] (higher) | 0.006 [0.004, 0.007] (higher) |
| `d-lcm-k8-cfg2-delay2` | `c-lcm-k8-cfg1-delay2` | single | 0.030 [0.018, 0.041] (higher) | 0.017 [0.014, 0.020] (higher) |
| `d-lcm-k8-cfg2-delay2` | `c-lcm-k8-cfg1-delay2` | pair | 0.011 [0.002, 0.019] (higher) | 0.009 [0.008, 0.010] (higher) |

### H0: naive few-step generation (c) versus original FastComposer (a)

- `c-lcm-k4-cfg1-delay1`, single: identity lower, prompt alignment lower.
- `c-lcm-k4-cfg1-delay1`, pair: identity lower, prompt alignment lower.
- `c-lcm-k6-cfg1-delay1`, single: identity lower, prompt alignment lower.
- `c-lcm-k6-cfg1-delay1`, pair: identity lower, prompt alignment lower.
- `c-lcm-k8-cfg1-delay2`, single: identity lower, prompt alignment lower.
- `c-lcm-k8-cfg1-delay2`, pair: identity lower, prompt alignment lower.

## Efficiency

Latency, peak memory and speedup are the scored sweep's own per-image records (batch 1, FP16, NVIDIA RTX A6000). MACs count matrix multiplications, convolutions and attention per image (evaluation/macs.py); LCM rows include the unfused LCM-LoRA, as benchmarked.

| Configuration | NFE | U-Net GMACs | Total GMACs (1 / 2 subjects) | Median latency (s) | P95 (s) | Peak GiB | Matched speedup |
|---|---:|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 40,967 | 42,400 / 42,481 | 1.948 [1.947, 1.949] | 2.198 | 3.76 | 1.00× |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 8,033 | 9,465 / 9,546 | 0.457 [0.456, 0.457] | 0.528 | 3.76 | 4.26× |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 12,049 | 13,482 / 13,563 | 0.637 [0.637, 0.638] | 0.683 | 3.76 | 3.06× |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 16,065 | 17,498 / 17,579 | 0.819 [0.819, 0.820] | 0.884 | 3.76 | 2.38× |
| `c-lcm-k4-cfg1-delay1` | 4 | 1,795 | 3,221 / 3,302 | 0.301 [0.301, 0.301] | 0.453 | 3.89 | 6.44× |
| `c-lcm-k6-cfg1-delay1` | 6 | 2,693 | 4,119 / 4,200 | 0.405 [0.404, 0.405] | 0.599 | 3.89 | 4.78× |
| `c-lcm-k8-cfg1-delay2` | 8 | 3,590 | 5,016 / 5,097 | 0.509 [0.508, 0.510] | 0.761 | 3.89 | 3.81× |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 3,590 | 5,023 / 5,104 | 0.323 [0.322, 0.323] | 0.466 | 3.89 | 6.01× |
| `d-lcm-k4-cfg2-delay1` | 8 | 3,590 | 5,023 / 5,104 | 0.323 [0.323, 0.323] | 0.425 | 3.89 | 6.01× |
| `d-lcm-k6-cfg1.5-delay1` | 12 | 5,386 | 6,818 / 6,899 | 0.435 [0.435, 0.436] | 0.581 | 3.89 | 4.46× |
| `d-lcm-k6-cfg2-delay1` | 12 | 5,386 | 6,818 / 6,899 | 0.435 [0.435, 0.436] | 0.600 | 3.89 | 4.45× |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 7,181 | 8,613 / 8,694 | 0.549 [0.548, 0.549] | 0.761 | 3.89 | 3.53× |
| `d-lcm-k8-cfg2-delay2` | 16 | 7,181 | 8,613 / 8,694 | 0.548 [0.548, 0.549] | 0.747 | 3.89 | 3.53× |

Per-call GMACs: text encoder 6.6, image encoder per reference 81.0, postfusion per reference 0.0, unet 401.6, unet lcm lora unfused 448.8, vae decoder 1,257.3, safety checker 81.0. The LCM-LoRA adds 67.3M parameters.
