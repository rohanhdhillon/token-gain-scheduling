# Baseline evaluation results

Scored 2655 matched cases per configuration. 60 cases were safety-flagged in at least one configuration and are excluded, leaving **417 single-subject and 2178 two-subject cases** in every configuration. Intervals are 95% bootstrap intervals over cases.

![Quality versus NFE](quality_vs_nfe.png)

## Quality, single subject

| Configuration | NFE | Identity | Prompt alignment | Face detected | Identity when detected |
|---|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 0.594 [0.581, 0.607] | 0.194 [0.189, 0.198] | 100.0% | 0.594 |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 0.582 [0.568, 0.595] | 0.189 [0.185, 0.193] | 99.8% | 0.583 |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 0.591 [0.578, 0.603] | 0.191 [0.187, 0.195] | 99.8% | 0.592 |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 0.595 [0.583, 0.608] | 0.191 [0.187, 0.196] | 100.0% | 0.595 |
| `c-lcm-k4-cfg1-delay1` | 4 | 0.552 [0.537, 0.566] | 0.181 [0.176, 0.185] | 100.0% | 0.552 |
| `c-lcm-k6-cfg1-delay1` | 6 | 0.562 [0.549, 0.574] | 0.170 [0.166, 0.174] | 100.0% | 0.562 |
| `c-lcm-k8-cfg1-delay2` | 8 | 0.532 [0.518, 0.545] | 0.187 [0.182, 0.191] | 99.5% | 0.534 |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.576 [0.564, 0.589] | 0.189 [0.185, 0.193] | 100.0% | 0.576 |
| `d-lcm-k4-cfg2-delay1` | 8 | 0.560 [0.546, 0.572] | 0.193 [0.189, 0.198] | 100.0% | 0.560 |
| `d-lcm-k6-cfg1.5-delay1` | 12 | 0.583 [0.570, 0.595] | 0.177 [0.173, 0.182] | 100.0% | 0.583 |
| `d-lcm-k6-cfg2-delay1` | 12 | 0.574 [0.561, 0.587] | 0.182 [0.178, 0.186] | 99.8% | 0.575 |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.562 [0.548, 0.575] | 0.198 [0.194, 0.203] | 99.5% | 0.565 |
| `d-lcm-k8-cfg2-delay2` | 16 | 0.558 [0.545, 0.572] | 0.203 [0.199, 0.208] | 99.3% | 0.563 |

## Quality, two subjects

| Configuration | NFE | Identity | Prompt alignment | Face detected | Identity when detected |
|---|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 0.469 [0.463, 0.475] | 0.222 [0.220, 0.223] | 96.3% | 0.487 |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 0.475 [0.469, 0.480] | 0.217 [0.216, 0.219] | 97.7% | 0.486 |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 0.480 [0.474, 0.485] | 0.219 [0.218, 0.221] | 97.6% | 0.491 |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 0.480 [0.474, 0.485] | 0.219 [0.218, 0.221] | 97.4% | 0.493 |
| `c-lcm-k4-cfg1-delay1` | 4 | 0.389 [0.381, 0.396] | 0.210 [0.209, 0.212] | 89.4% | 0.434 |
| `c-lcm-k6-cfg1-delay1` | 6 | 0.354 [0.345, 0.363] | 0.201 [0.199, 0.203] | 82.1% | 0.431 |
| `c-lcm-k8-cfg1-delay2` | 8 | 0.384 [0.376, 0.391] | 0.211 [0.209, 0.212] | 90.5% | 0.424 |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 0.407 [0.399, 0.415] | 0.213 [0.211, 0.214] | 88.2% | 0.461 |
| `d-lcm-k4-cfg2-delay1` | 8 | 0.366 [0.358, 0.375] | 0.211 [0.210, 0.213] | 83.8% | 0.437 |
| `d-lcm-k6-cfg1.5-delay1` | 12 | 0.376 [0.367, 0.385] | 0.206 [0.205, 0.208] | 79.7% | 0.472 |
| `d-lcm-k6-cfg2-delay1` | 12 | 0.365 [0.355, 0.374] | 0.210 [0.208, 0.212] | 77.7% | 0.469 |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 0.411 [0.404, 0.420] | 0.216 [0.214, 0.218] | 89.0% | 0.462 |
| `d-lcm-k8-cfg2-delay2` | 16 | 0.396 [0.387, 0.404] | 0.220 [0.218, 0.221] | 85.2% | 0.464 |

## Paired differences

Each row is configuration minus baseline on identical cases. *Lower* or *higher* means the 95% interval excludes zero.

| Configuration | Baseline | Split | Δ identity | Δ prompt alignment |
|---|---|---|---:|---:|
| `b-dpmpp-k10-cfg5-delay2` | `a-pndm-k50-cfg5-delay11` | single | -0.012 [-0.020, -0.004] (lower) | -0.005 [-0.008, -0.002] (lower) |
| `b-dpmpp-k10-cfg5-delay2` | `a-pndm-k50-cfg5-delay11` | pair | 0.006 [0.001, 0.011] (higher) | -0.004 [-0.005, -0.003] (lower) |
| `b-dpmpp-k15-cfg5-delay3` | `a-pndm-k50-cfg5-delay11` | single | -0.003 [-0.010, 0.004] (no difference) | -0.003 [-0.005, -0.000] (lower) |
| `b-dpmpp-k15-cfg5-delay3` | `a-pndm-k50-cfg5-delay11` | pair | 0.011 [0.006, 0.015] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `b-dpmpp-k20-cfg5-delay4` | `a-pndm-k50-cfg5-delay11` | single | 0.002 [-0.005, 0.008] (no difference) | -0.002 [-0.005, 0.000] (no difference) |
| `b-dpmpp-k20-cfg5-delay4` | `a-pndm-k50-cfg5-delay11` | pair | 0.011 [0.007, 0.015] (higher) | -0.002 [-0.003, -0.001] (lower) |
| `c-lcm-k4-cfg1-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.042 [-0.054, -0.030] (lower) | -0.013 [-0.017, -0.009] (lower) |
| `c-lcm-k4-cfg1-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.080 [-0.089, -0.072] (lower) | -0.011 [-0.013, -0.010] (lower) |
| `c-lcm-k6-cfg1-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.032 [-0.043, -0.020] (lower) | -0.024 [-0.028, -0.020] (lower) |
| `c-lcm-k6-cfg1-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.115 [-0.125, -0.106] (lower) | -0.020 [-0.022, -0.019] (lower) |
| `c-lcm-k8-cfg1-delay2` | `a-pndm-k50-cfg5-delay11` | single | -0.062 [-0.074, -0.050] (lower) | -0.007 [-0.011, -0.003] (lower) |
| `c-lcm-k8-cfg1-delay2` | `a-pndm-k50-cfg5-delay11` | pair | -0.085 [-0.093, -0.077] (lower) | -0.011 [-0.012, -0.009] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.018 [-0.028, -0.007] (lower) | -0.005 [-0.009, -0.001] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.062 [-0.071, -0.054] (lower) | -0.009 [-0.010, -0.007] (lower) |
| `d-lcm-k4-cfg2-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.034 [-0.045, -0.024] (lower) | -0.000 [-0.005, 0.004] (no difference) |
| `d-lcm-k4-cfg2-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.102 [-0.112, -0.093] (lower) | -0.010 [-0.012, -0.009] (lower) |
| `d-lcm-k6-cfg1.5-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.011 [-0.021, -0.000] (lower) | -0.016 [-0.020, -0.012] (lower) |
| `d-lcm-k6-cfg1.5-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.093 [-0.103, -0.083] (lower) | -0.015 [-0.017, -0.014] (lower) |
| `d-lcm-k6-cfg2-delay1` | `a-pndm-k50-cfg5-delay11` | single | -0.020 [-0.030, -0.010] (lower) | -0.012 [-0.016, -0.008] (lower) |
| `d-lcm-k6-cfg2-delay1` | `a-pndm-k50-cfg5-delay11` | pair | -0.104 [-0.114, -0.094] (lower) | -0.012 [-0.013, -0.010] (lower) |
| `d-lcm-k8-cfg1.5-delay2` | `a-pndm-k50-cfg5-delay11` | single | -0.032 [-0.044, -0.019] (lower) | 0.005 [0.000, 0.009] (higher) |
| `d-lcm-k8-cfg1.5-delay2` | `a-pndm-k50-cfg5-delay11` | pair | -0.057 [-0.066, -0.049] (lower) | -0.005 [-0.007, -0.004] (lower) |
| `d-lcm-k8-cfg2-delay2` | `a-pndm-k50-cfg5-delay11` | single | -0.035 [-0.048, -0.024] (lower) | 0.010 [0.006, 0.014] (higher) |
| `d-lcm-k8-cfg2-delay2` | `a-pndm-k50-cfg5-delay11` | pair | -0.073 [-0.082, -0.064] (lower) | -0.002 [-0.003, -0.001] (lower) |
| `d-lcm-k4-cfg1.5-delay1` | `c-lcm-k4-cfg1-delay1` | single | 0.025 [0.015, 0.034] (higher) | 0.008 [0.005, 0.011] (higher) |
| `d-lcm-k4-cfg1.5-delay1` | `c-lcm-k4-cfg1-delay1` | pair | 0.018 [0.012, 0.025] (higher) | 0.002 [0.001, 0.004] (higher) |
| `d-lcm-k4-cfg1.5-delay1` | `c-lcm-k8-cfg1-delay2` | single | 0.045 [0.034, 0.055] (higher) | 0.002 [-0.001, 0.006] (no difference) |
| `d-lcm-k4-cfg1.5-delay1` | `c-lcm-k8-cfg1-delay2` | pair | 0.023 [0.015, 0.031] (higher) | 0.002 [0.001, 0.003] (higher) |
| `d-lcm-k4-cfg2-delay1` | `c-lcm-k4-cfg1-delay1` | single | 0.008 [-0.003, 0.019] (no difference) | 0.013 [0.009, 0.016] (higher) |
| `d-lcm-k4-cfg2-delay1` | `c-lcm-k4-cfg1-delay1` | pair | -0.022 [-0.030, -0.014] (lower) | 0.001 [-0.000, 0.002] (no difference) |
| `d-lcm-k4-cfg2-delay1` | `c-lcm-k8-cfg1-delay2` | single | 0.028 [0.017, 0.039] (higher) | 0.007 [0.003, 0.011] (higher) |
| `d-lcm-k4-cfg2-delay1` | `c-lcm-k8-cfg1-delay2` | pair | -0.017 [-0.026, -0.009] (lower) | 0.001 [-0.001, 0.002] (no difference) |
| `d-lcm-k6-cfg1.5-delay1` | `c-lcm-k6-cfg1-delay1` | single | 0.021 [0.013, 0.029] (higher) | 0.008 [0.005, 0.011] (higher) |
| `d-lcm-k6-cfg1.5-delay1` | `c-lcm-k6-cfg1-delay1` | pair | 0.023 [0.015, 0.030] (higher) | 0.005 [0.004, 0.006] (higher) |
| `d-lcm-k6-cfg2-delay1` | `c-lcm-k6-cfg1-delay1` | single | 0.012 [0.002, 0.023] (higher) | 0.012 [0.009, 0.016] (higher) |
| `d-lcm-k6-cfg2-delay1` | `c-lcm-k6-cfg1-delay1` | pair | 0.011 [0.003, 0.020] (higher) | 0.009 [0.007, 0.010] (higher) |
| `d-lcm-k8-cfg1.5-delay2` | `c-lcm-k8-cfg1-delay2` | single | 0.031 [0.020, 0.041] (higher) | 0.012 [0.009, 0.015] (higher) |
| `d-lcm-k8-cfg1.5-delay2` | `c-lcm-k8-cfg1-delay2` | pair | 0.028 [0.021, 0.035] (higher) | 0.005 [0.004, 0.007] (higher) |
| `d-lcm-k8-cfg2-delay2` | `c-lcm-k8-cfg1-delay2` | single | 0.027 [0.016, 0.038] (higher) | 0.017 [0.013, 0.020] (higher) |
| `d-lcm-k8-cfg2-delay2` | `c-lcm-k8-cfg1-delay2` | pair | 0.012 [0.004, 0.020] (higher) | 0.009 [0.007, 0.010] (higher) |

### H0: naive few-step generation (c) versus original FastComposer (a)

- `c-lcm-k4-cfg1-delay1`, single: identity lower, prompt alignment lower.
- `c-lcm-k4-cfg1-delay1`, pair: identity lower, prompt alignment lower.
- `c-lcm-k6-cfg1-delay1`, single: identity lower, prompt alignment lower.
- `c-lcm-k6-cfg1-delay1`, pair: identity lower, prompt alignment lower.
- `c-lcm-k8-cfg1-delay2`, single: identity lower, prompt alignment lower.
- `c-lcm-k8-cfg1-delay2`, pair: identity lower, prompt alignment lower.

## Efficiency

Latency, peak memory and speedup are the scored sweep's own per-image records (batch 1, FP16, NVIDIA TITAN RTX). MACs count matrix multiplications, convolutions and attention per image (evaluation/macs.py); LCM rows include the unfused LCM-LoRA, as benchmarked.

| Configuration | NFE | U-Net GMACs | Total GMACs (1 / 2 subjects) | Median latency (s) | P95 (s) | Peak GiB | Matched speedup |
|---|---:|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | 40,967 | 42,400 / 42,481 | 2.966 [2.959, 2.974] | 4.309 | 3.76 | 1.00× |
| `b-dpmpp-k10-cfg5-delay2` | 20 | 8,033 | 9,465 / 9,546 | 0.701 [0.699, 0.702] | 0.952 | 3.76 | 4.25× |
| `b-dpmpp-k15-cfg5-delay3` | 30 | 12,049 | 13,482 / 13,563 | 0.998 [0.994, 1.002] | 1.380 | 3.76 | 3.01× |
| `b-dpmpp-k20-cfg5-delay4` | 40 | 16,065 | 17,498 / 17,579 | 1.315 [1.302, 1.322] | 1.813 | 3.76 | 2.32× |
| `c-lcm-k4-cfg1-delay1` | 4 | 1,795 | 3,221 / 3,302 | 0.376 [0.375, 0.376] | 0.425 | 3.89 | 8.01× |
| `c-lcm-k6-cfg1-delay1` | 6 | 2,693 | 4,119 / 4,200 | 0.496 [0.495, 0.496] | 0.539 | 3.89 | 6.05× |
| `c-lcm-k8-cfg1-delay2` | 8 | 3,590 | 5,016 / 5,097 | 0.616 [0.615, 0.616] | 0.661 | 3.89 | 4.87× |
| `d-lcm-k4-cfg1.5-delay1` | 8 | 3,590 | 5,023 / 5,104 | 0.443 [0.442, 0.444] | 0.535 | 3.89 | 6.76× |
| `d-lcm-k4-cfg2-delay1` | 8 | 3,590 | 5,023 / 5,104 | 0.443 [0.442, 0.444] | 0.538 | 3.89 | 6.75× |
| `d-lcm-k6-cfg1.5-delay1` | 12 | 5,386 | 6,818 / 6,899 | 0.598 [0.597, 0.600] | 0.732 | 3.89 | 5.01× |
| `d-lcm-k6-cfg2-delay1` | 12 | 5,386 | 6,818 / 6,899 | 0.600 [0.599, 0.601] | 0.733 | 3.89 | 5.00× |
| `d-lcm-k8-cfg1.5-delay2` | 16 | 7,181 | 8,613 / 8,694 | 0.758 [0.756, 0.760] | 0.919 | 3.89 | 3.96× |
| `d-lcm-k8-cfg2-delay2` | 16 | 7,181 | 8,613 / 8,694 | 0.761 [0.759, 0.763] | 0.918 | 3.89 | 3.96× |

Per-call GMACs: text encoder 6.6, image encoder per reference 81.0, postfusion per reference 0.0, unet 401.6, unet lcm lora unfused 448.8, vae decoder 1,257.3, safety checker 81.0. The LCM-LoRA adds 67.3M parameters.

## Latency by stage

Median seconds per image on NVIDIA L40S (evaluation/profile.py). Encoding preprocesses and embeds one reference per subject, and the preprocessing is CPU work, so rows are split by subject count: starved of CPU it scales with the reference count, and given enough it is roughly flat.

| Configuration | LoRA | Subjects | Encode | Denoise | Per U-Net call | VAE decode | Safety + PIL | Total |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | none | 1 | 0.015 | 1.040 | 20.4 ms | 0.031 | 0.016 | 1.102 |
| `a-pndm-k50-cfg5-delay11` | none | 2 | 0.136 | 1.044 | 20.5 ms | 0.031 | 0.022 | 1.230 |
| `b-dpmpp-k10-cfg5-delay2` | none | 1 | 0.045 | 0.201 | 20.1 ms | 0.031 | 0.017 | 0.294 |
| `b-dpmpp-k10-cfg5-delay2` | none | 2 | 0.015 | 0.201 | 20.1 ms | 0.031 | 0.015 | 0.263 |
| `b-dpmpp-k15-cfg5-delay3` | none | 1 | 0.014 | 0.302 | 20.1 ms | 0.031 | 0.015 | 0.363 |
| `b-dpmpp-k15-cfg5-delay3` | none | 2 | 0.015 | 0.302 | 20.1 ms | 0.031 | 0.015 | 0.364 |
| `b-dpmpp-k20-cfg5-delay4` | none | 1 | 0.014 | 0.404 | 20.2 ms | 0.031 | 0.017 | 0.466 |
| `b-dpmpp-k20-cfg5-delay4` | none | 2 | 0.015 | 0.405 | 20.2 ms | 0.031 | 0.016 | 0.468 |
| `c-lcm-k4-cfg1-delay1` | unfused | 1 | 0.011 | 0.139 | 34.7 ms | 0.030 | 0.015 | 0.196 |
| `c-lcm-k4-cfg1-delay1` | unfused | 2 | 0.094 | 0.140 | 34.9 ms | 0.030 | 0.016 | 0.285 |
| `c-lcm-k6-cfg1-delay1` | unfused | 1 | 0.011 | 0.209 | 34.8 ms | 0.030 | 0.016 | 0.266 |
| `c-lcm-k6-cfg1-delay1` | unfused | 2 | 0.012 | 0.209 | 34.8 ms | 0.030 | 0.016 | 0.266 |
| `c-lcm-k8-cfg1-delay2` | unfused | 1 | 0.011 | 0.278 | 34.7 ms | 0.030 | 0.015 | 0.334 |
| `c-lcm-k8-cfg1-delay2` | unfused | 2 | 0.012 | 0.278 | 34.7 ms | 0.030 | 0.015 | 0.336 |
| `d-lcm-k4-cfg1.5-delay1` | unfused | 1 | 0.014 | 0.146 | 36.5 ms | 0.030 | 0.016 | 0.206 |
| `d-lcm-k4-cfg1.5-delay1` | unfused | 2 | 0.015 | 0.146 | 36.5 ms | 0.030 | 0.015 | 0.207 |
| `d-lcm-k4-cfg2-delay1` | unfused | 1 | 0.014 | 0.147 | 36.6 ms | 0.030 | 0.016 | 0.207 |
| `d-lcm-k4-cfg2-delay1` | unfused | 2 | 0.015 | 0.147 | 36.6 ms | 0.030 | 0.016 | 0.208 |
| `d-lcm-k6-cfg1.5-delay1` | unfused | 1 | 0.014 | 0.219 | 36.5 ms | 0.030 | 0.015 | 0.279 |
| `d-lcm-k6-cfg1.5-delay1` | unfused | 2 | 0.015 | 0.219 | 36.5 ms | 0.030 | 0.016 | 0.280 |
| `d-lcm-k6-cfg2-delay1` | unfused | 1 | 0.014 | 0.219 | 36.5 ms | 0.030 | 0.015 | 0.279 |
| `d-lcm-k6-cfg2-delay1` | unfused | 2 | 0.015 | 0.218 | 36.4 ms | 0.030 | 0.015 | 0.279 |
| `d-lcm-k8-cfg1.5-delay2` | unfused | 1 | 0.014 | 0.290 | 36.3 ms | 0.030 | 0.016 | 0.350 |
| `d-lcm-k8-cfg1.5-delay2` | unfused | 2 | 0.015 | 0.291 | 36.3 ms | 0.030 | 0.016 | 0.352 |
| `d-lcm-k8-cfg2-delay2` | unfused | 1 | 0.076 | 0.289 | 36.1 ms | 0.030 | 0.021 | 0.417 |
| `d-lcm-k8-cfg2-delay2` | unfused | 2 | 0.015 | 0.289 | 36.1 ms | 0.030 | 0.015 | 0.349 |
| `c-lcm-k4-cfg1-delay1` | fused | 1 | 0.011 | 0.075 | 18.6 ms | 0.030 | 0.016 | 0.132 |
| `c-lcm-k4-cfg1-delay1` | fused | 2 | 0.013 | 0.075 | 18.6 ms | 0.030 | 0.016 | 0.134 |
| `c-lcm-k6-cfg1-delay1` | fused | 1 | 0.011 | 0.111 | 18.5 ms | 0.030 | 0.016 | 0.168 |
| `c-lcm-k6-cfg1-delay1` | fused | 2 | 0.131 | 0.111 | 18.5 ms | 0.030 | 0.020 | 0.292 |
| `c-lcm-k8-cfg1-delay2` | fused | 1 | 0.072 | 0.148 | 18.4 ms | 0.030 | 0.022 | 0.272 |
| `c-lcm-k8-cfg1-delay2` | fused | 2 | 0.133 | 0.147 | 18.4 ms | 0.030 | 0.021 | 0.333 |
| `d-lcm-k4-cfg1.5-delay1` | fused | 1 | 0.014 | 0.084 | 21.1 ms | 0.031 | 0.016 | 0.145 |
| `d-lcm-k4-cfg1.5-delay1` | fused | 2 | 0.015 | 0.084 | 21.1 ms | 0.031 | 0.016 | 0.146 |
| `d-lcm-k4-cfg2-delay1` | fused | 1 | 0.014 | 0.084 | 21.1 ms | 0.031 | 0.016 | 0.145 |
| `d-lcm-k4-cfg2-delay1` | fused | 2 | 0.015 | 0.084 | 21.1 ms | 0.031 | 0.016 | 0.146 |
| `d-lcm-k6-cfg1.5-delay1` | fused | 1 | 0.014 | 0.126 | 21.1 ms | 0.031 | 0.016 | 0.187 |
| `d-lcm-k6-cfg1.5-delay1` | fused | 2 | 0.015 | 0.126 | 21.1 ms | 0.031 | 0.016 | 0.188 |
| `d-lcm-k6-cfg2-delay1` | fused | 1 | 0.014 | 0.127 | 21.1 ms | 0.031 | 0.017 | 0.188 |
| `d-lcm-k6-cfg2-delay1` | fused | 2 | 0.015 | 0.127 | 21.2 ms | 0.031 | 0.017 | 0.190 |
| `d-lcm-k8-cfg1.5-delay2` | fused | 1 | 0.076 | 0.170 | 21.2 ms | 0.031 | 0.022 | 0.299 |
| `d-lcm-k8-cfg1.5-delay2` | fused | 2 | 0.136 | 0.170 | 21.2 ms | 0.031 | 0.022 | 0.360 |
| `d-lcm-k8-cfg2-delay2` | fused | 1 | 0.076 | 0.169 | 21.2 ms | 0.031 | 0.022 | 0.299 |
| `d-lcm-k8-cfg2-delay2` | fused | 2 | 0.133 | 0.169 | 21.1 ms | 0.031 | 0.022 | 0.353 |
