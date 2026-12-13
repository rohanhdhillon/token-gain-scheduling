# TGS (e) and H3 on Rohan's pipeline (Thinh)

## Dev search (5 dev subjects: singles and pairs among them)

Rule: max mean identity with CLIP-T ≥ 0.2130 − 0.005 (CLIP-T of `s-k4-g1_1` = baseline c).
n = 35 cases per configuration. **Selected: `s-k4-first0.5`**

| configuration | identity | CLIP-T | Δ identity vs c [95% CI] | eligible |
|---|---:|---:|---:|---|
| `s-k4-first0.5` | 0.4343 | 0.2101 | 0.056 [-0.001, 0.120] | yes |
| `s-k4-g1_1.1` | 0.3926 | 0.2091 | 0.015 [-0.012, 0.041] | yes |
| `s-k4-first0.25` | 0.3845 | 0.2106 | 0.007 [-0.019, 0.031] | yes |
| `s-k4-g1_1.05` | 0.3803 | 0.2111 | 0.002 [-0.015, 0.014] | yes |
| `s-k4-g1_1` | 0.3779 | 0.2130 | 0.000 [0.000, 0.000] | yes |
| `kv-k4-key1.1-val1` | 0.3719 | 0.2046 | -0.006 [-0.047, 0.024] | no |
| `s-k4-g1_0.95` | 0.3710 | 0.2144 | -0.007 [-0.017, 0.006] | yes |
| `s-k4-g1.1_1.1` | 0.3324 | 0.2013 | -0.045 [-0.117, 0.029] | no |
| `s-k4-g1.1_1.05` | 0.3305 | 0.2022 | -0.047 [-0.119, 0.027] | no |
| `s-k4-g1.1_0.95` | 0.3286 | 0.2027 | -0.049 [-0.114, 0.018] | no |
| `s-k4-g1.1_1` | 0.3247 | 0.2017 | -0.053 [-0.123, 0.019] | no |
| `kv-k4-key1.25-val1` | 0.3196 | 0.1923 | -0.058 [-0.112, -0.012] | no |
| `kv-k4-key1.5-val1` | 0.3122 | 0.1732 | -0.066 [-0.139, 0.012] | no |
| `s-k4-g1.2_1.1` | 0.3045 | 0.1842 | -0.073 [-0.146, 0.000] | no |
| `s-k4-g1.2_1.05` | 0.2962 | 0.1856 | -0.082 [-0.154, -0.011] | no |
| `s-k4-g1.2_1` | 0.2953 | 0.1894 | -0.083 [-0.148, -0.017] | no |
| `s-k4-g1.2_0.95` | 0.2899 | 0.1938 | -0.088 [-0.153, -0.022] | no |
| `s-k4-g1.3_1.1` | 0.2717 | 0.1761 | -0.106 [-0.189, -0.020] | no |
| `s-k4-g1.3_1` | 0.2649 | 0.1764 | -0.113 [-0.198, -0.025] | no |
| `s-k4-g1.3_1.05` | 0.2644 | 0.1761 | -0.114 [-0.199, -0.024] | no |
| `s-k4-g1.3_0.95` | 0.2553 | 0.1774 | -0.123 [-0.204, -0.039] | no |
| `kv-k4-key1-val1.25` | 0.2514 | 0.1895 | -0.127 [-0.195, -0.059] | no |
| `kv-k4-key1-val1.5late` | 0.2275 | 0.1718 | -0.150 [-0.195, -0.102] | no |
| `kv-k4-key1.1-val1.5` | 0.1111 | 0.1170 | -0.267 [-0.333, -0.198] | no |
| `kv-k4-key1-val1.5` | 0.1072 | 0.1237 | -0.271 [-0.331, -0.204] | no |
| `kv-k4-key0.9-val1.5` | 0.1055 | 0.1331 | -0.272 [-0.335, -0.205] | no |
| `kv-k4-key1-val2late` | 0.0550 | 0.1825 | -0.323 [-0.397, -0.248] | no |
| `kv-k4-key1-val2` | 0.0000 | 0.1318 | -0.378 [-0.458, -0.295] | no |
| `kv-k4-key1-val3` | 0.0000 | 0.1227 | -0.378 [-0.458, -0.295] | no |

Dev winner `s-k4-first0.5` is run on the full benchmark as `e-tuned-…`.

## Method (e) — full benchmark

### Levels (all cases)

| configuration | NFE | split | n | identity | CLIP-T | face found |
|---|---:|---|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | single | 437 | 0.594 [0.581, 0.607] | 0.195 [0.191, 0.199] | 100.0% |
| `c-lcm-k4-cfg1-delay1` | 4 | single | 437 | 0.553 [0.539, 0.566] | 0.181 [0.177, 0.185] | 100.0% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | single | 437 | 0.575 [0.562, 0.587] | 0.188 [0.184, 0.193] | 100.0% |
| `c-lcm-k8-cfg1-delay2` | 8 | single | 437 | 0.533 [0.519, 0.545] | 0.188 [0.184, 0.192] | 99.5% |
| `e-lcm-k4-r2gains` | 4 | single | 437 | 0.559 [0.546, 0.572] | 0.172 [0.168, 0.175] | 100.0% |
| `e-lcm-k8-r2gains` | 8 | single | 437 | 0.560 [0.548, 0.571] | 0.161 [0.157, 0.165] | 100.0% |
| `e-tuned-lcm-k4-first0.5` | 4 | single | 437 | 0.560 [0.548, 0.572] | 0.177 [0.173, 0.181] | 100.0% |
| `a-pndm-k50-cfg5-delay11` | 102 | pair | 2180 | 0.471 [0.465, 0.477] | 0.221 [0.220, 0.223] | 96.7% |
| `c-lcm-k4-cfg1-delay1` | 4 | pair | 2180 | 0.389 [0.381, 0.397] | 0.210 [0.209, 0.212] | 89.5% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | pair | 2180 | 0.407 [0.399, 0.416] | 0.213 [0.211, 0.214] | 88.1% |
| `c-lcm-k8-cfg1-delay2` | 8 | pair | 2180 | 0.385 [0.378, 0.393] | 0.211 [0.209, 0.213] | 90.5% |
| `e-lcm-k4-r2gains` | 4 | pair | 2180 | 0.310 [0.301, 0.320] | 0.199 [0.198, 0.201] | 76.0% |
| `e-lcm-k8-r2gains` | 8 | pair | 2180 | 0.166 [0.157, 0.175] | 0.182 [0.180, 0.184] | 47.3% |
| `e-tuned-lcm-k4-first0.5` | 4 | pair | 2180 | 0.411 [0.404, 0.418] | 0.206 [0.204, 0.207] | 93.6% |

### Levels (held-out cases: no dev subject)

| configuration | NFE | split | n | identity | CLIP-T | face found |
|---|---:|---|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 102 | single | 291 | 0.593 [0.578, 0.609] | 0.193 [0.187, 0.197] | 100.0% |
| `c-lcm-k4-cfg1-delay1` | 4 | single | 291 | 0.545 [0.527, 0.561] | 0.179 [0.174, 0.184] | 100.0% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | single | 291 | 0.564 [0.548, 0.580] | 0.185 [0.180, 0.190] | 100.0% |
| `c-lcm-k8-cfg1-delay2` | 8 | single | 291 | 0.529 [0.513, 0.544] | 0.183 [0.178, 0.188] | 100.0% |
| `e-lcm-k4-r2gains` | 4 | single | 291 | 0.556 [0.540, 0.571] | 0.171 [0.167, 0.176] | 100.0% |
| `e-lcm-k8-r2gains` | 8 | single | 291 | 0.555 [0.540, 0.569] | 0.158 [0.154, 0.164] | 100.0% |
| `e-tuned-lcm-k4-first0.5` | 4 | single | 291 | 0.550 [0.535, 0.565] | 0.175 [0.170, 0.180] | 100.0% |
| `a-pndm-k50-cfg5-delay11` | 102 | pair | 925 | 0.462 [0.452, 0.472] | 0.223 [0.220, 0.225] | 95.4% |
| `c-lcm-k4-cfg1-delay1` | 4 | pair | 925 | 0.391 [0.379, 0.403] | 0.208 [0.205, 0.210] | 89.6% |
| `d-lcm-k4-cfg1.5-delay1` | 8 | pair | 925 | 0.399 [0.386, 0.412] | 0.211 [0.209, 0.214] | 88.0% |
| `c-lcm-k8-cfg1-delay2` | 8 | pair | 925 | 0.387 [0.375, 0.398] | 0.208 [0.205, 0.211] | 92.0% |
| `e-lcm-k4-r2gains` | 4 | pair | 925 | 0.315 [0.300, 0.329] | 0.197 [0.195, 0.200] | 77.2% |
| `e-lcm-k8-r2gains` | 8 | pair | 925 | 0.197 [0.183, 0.212] | 0.182 [0.180, 0.185] | 52.3% |
| `e-tuned-lcm-k4-first0.5` | 4 | pair | 925 | 0.407 [0.396, 0.417] | 0.203 [0.200, 0.205] | 94.3% |

### Paired differences (all cases)

| configuration | vs | split | n | Δ identity | Δ CLIP-T |
|---|---|---|---:|---:|---:|
| `e-lcm-k4-r2gains` | `c-lcm-k4-cfg1-delay1` | single | 442 | 0.006 [-0.003, 0.016] (no difference) | -0.010 [-0.013, -0.006] (lower) |
| `e-lcm-k4-r2gains` | `c-lcm-k4-cfg1-delay1` | pair | 2195 | -0.078 [-0.086, -0.070] (lower) | -0.011 [-0.013, -0.010] (lower) |
| `e-lcm-k4-r2gains` | `d-lcm-k4-cfg1.5-delay1` | single | 444 | -0.015 [-0.025, -0.005] (lower) | -0.017 [-0.021, -0.013] (lower) |
| `e-lcm-k4-r2gains` | `d-lcm-k4-cfg1.5-delay1` | pair | 2196 | -0.096 [-0.105, -0.088] (lower) | -0.014 [-0.015, -0.012] (lower) |
| `e-lcm-k4-r2gains` | `a-pndm-k50-cfg5-delay11` | single | 447 | -0.035 [-0.047, -0.023] (lower) | -0.023 [-0.027, -0.019] (lower) |
| `e-lcm-k4-r2gains` | `a-pndm-k50-cfg5-delay11` | pair | 2196 | -0.160 [-0.170, -0.151] (lower) | -0.022 [-0.024, -0.020] (lower) |
| `e-lcm-k8-r2gains` | `c-lcm-k4-cfg1-delay1` | single | 443 | 0.007 [-0.005, 0.018] (no difference) | -0.021 [-0.025, -0.017] (lower) |
| `e-lcm-k8-r2gains` | `c-lcm-k4-cfg1-delay1` | pair | 2195 | -0.222 [-0.233, -0.212] (lower) | -0.028 [-0.030, -0.026] (lower) |
| `e-lcm-k8-r2gains` | `d-lcm-k4-cfg1.5-delay1` | single | 445 | -0.015 [-0.025, -0.005] (lower) | -0.028 [-0.032, -0.024] (lower) |
| `e-lcm-k8-r2gains` | `d-lcm-k4-cfg1.5-delay1` | pair | 2196 | -0.241 [-0.252, -0.230] (lower) | -0.031 [-0.032, -0.029] (lower) |
| `e-lcm-k8-r2gains` | `a-pndm-k50-cfg5-delay11` | single | 448 | -0.034 [-0.045, -0.023] (lower) | -0.034 [-0.039, -0.030] (lower) |
| `e-lcm-k8-r2gains` | `a-pndm-k50-cfg5-delay11` | pair | 2196 | -0.304 [-0.315, -0.294] (lower) | -0.039 [-0.041, -0.037] (lower) |
| `e-tuned-lcm-k4-first0.5` | `c-lcm-k4-cfg1-delay1` | single | 442 | 0.007 [-0.002, 0.017] (no difference) | -0.004 [-0.007, -0.001] (lower) |
| `e-tuned-lcm-k4-first0.5` | `c-lcm-k4-cfg1-delay1` | pair | 2199 | 0.023 [0.015, 0.031] (higher) | -0.005 [-0.006, -0.004] (lower) |
| `e-tuned-lcm-k4-first0.5` | `d-lcm-k4-cfg1.5-delay1` | single | 444 | -0.014 [-0.023, -0.005] (lower) | -0.011 [-0.015, -0.008] (lower) |
| `e-tuned-lcm-k4-first0.5` | `d-lcm-k4-cfg1.5-delay1` | pair | 2200 | 0.005 [-0.004, 0.013] (no difference) | -0.007 [-0.009, -0.006] (lower) |
| `e-tuned-lcm-k4-first0.5` | `a-pndm-k50-cfg5-delay11` | single | 444 | -0.034 [-0.044, -0.023] (lower) | -0.018 [-0.022, -0.013] (lower) |
| `e-tuned-lcm-k4-first0.5` | `a-pndm-k50-cfg5-delay11` | pair | 2200 | -0.060 [-0.067, -0.052] (lower) | -0.016 [-0.017, -0.014] (lower) |
| `e-lcm-k8-r2gains` | `c-lcm-k8-cfg1-delay2` | single | 447 | 0.026 [0.015, 0.037] (higher) | -0.027 [-0.031, -0.023] (lower) |
| `e-lcm-k8-r2gains` | `c-lcm-k8-cfg1-delay2` | pair | 2194 | -0.219 [-0.230, -0.208] (lower) | -0.029 [-0.030, -0.027] (lower) |

### Paired differences (held-out cases)

| configuration | vs | split | n | Δ identity | Δ CLIP-T |
|---|---|---|---:|---:|---:|
| `e-lcm-k4-r2gains` | `c-lcm-k4-cfg1-delay1` | single | 296 | 0.011 [-0.001, 0.023] (no difference) | -0.008 [-0.012, -0.004] (lower) |
| `e-lcm-k4-r2gains` | `c-lcm-k4-cfg1-delay1` | pair | 938 | -0.076 [-0.087, -0.063] (lower) | -0.010 [-0.012, -0.008] (lower) |
| `e-lcm-k4-r2gains` | `d-lcm-k4-cfg1.5-delay1` | single | 295 | -0.008 [-0.020, 0.004] (no difference) | -0.013 [-0.018, -0.009] (lower) |
| `e-lcm-k4-r2gains` | `d-lcm-k4-cfg1.5-delay1` | pair | 939 | -0.083 [-0.096, -0.070] (lower) | -0.014 [-0.016, -0.012] (lower) |
| `e-lcm-k4-r2gains` | `a-pndm-k50-cfg5-delay11` | single | 298 | -0.038 [-0.051, -0.024] (lower) | -0.021 [-0.026, -0.015] (lower) |
| `e-lcm-k4-r2gains` | `a-pndm-k50-cfg5-delay11` | pair | 939 | -0.147 [-0.161, -0.132] (lower) | -0.025 [-0.028, -0.023] (lower) |
| `e-lcm-k8-r2gains` | `c-lcm-k4-cfg1-delay1` | single | 297 | 0.011 [-0.003, 0.026] (no difference) | -0.021 [-0.026, -0.017] (lower) |
| `e-lcm-k8-r2gains` | `c-lcm-k4-cfg1-delay1` | pair | 935 | -0.193 [-0.209, -0.176] (lower) | -0.025 [-0.028, -0.023] (lower) |
| `e-lcm-k8-r2gains` | `d-lcm-k4-cfg1.5-delay1` | single | 296 | -0.008 [-0.022, 0.004] (no difference) | -0.026 [-0.031, -0.022] (lower) |
| `e-lcm-k8-r2gains` | `d-lcm-k4-cfg1.5-delay1` | pair | 936 | -0.201 [-0.218, -0.184] (lower) | -0.029 [-0.032, -0.027] (lower) |
| `e-lcm-k8-r2gains` | `a-pndm-k50-cfg5-delay11` | single | 298 | -0.038 [-0.051, -0.025] (lower) | -0.034 [-0.039, -0.029] (lower) |
| `e-lcm-k8-r2gains` | `a-pndm-k50-cfg5-delay11` | pair | 936 | -0.264 [-0.281, -0.246] (lower) | -0.040 [-0.043, -0.038] (lower) |
| `e-tuned-lcm-k4-first0.5` | `c-lcm-k4-cfg1-delay1` | single | 296 | 0.006 [-0.005, 0.016] (no difference) | -0.005 [-0.008, -0.001] (lower) |
| `e-tuned-lcm-k4-first0.5` | `c-lcm-k4-cfg1-delay1` | pair | 941 | 0.016 [0.004, 0.028] (higher) | -0.005 [-0.007, -0.003] (lower) |
| `e-tuned-lcm-k4-first0.5` | `d-lcm-k4-cfg1.5-delay1` | single | 296 | -0.014 [-0.025, -0.002] (lower) | -0.010 [-0.014, -0.006] (lower) |
| `e-tuned-lcm-k4-first0.5` | `d-lcm-k4-cfg1.5-delay1` | pair | 942 | 0.009 [-0.004, 0.023] (no difference) | -0.009 [-0.011, -0.007] (lower) |
| `e-tuned-lcm-k4-first0.5` | `a-pndm-k50-cfg5-delay11` | single | 296 | -0.043 [-0.056, -0.031] (lower) | -0.018 [-0.023, -0.012] (lower) |
| `e-tuned-lcm-k4-first0.5` | `a-pndm-k50-cfg5-delay11` | pair | 942 | -0.055 [-0.068, -0.042] (lower) | -0.020 [-0.023, -0.018] (lower) |
| `e-lcm-k8-r2gains` | `c-lcm-k8-cfg1-delay2` | single | 297 | 0.027 [0.014, 0.039] (higher) | -0.025 [-0.030, -0.019] (lower) |
| `e-lcm-k8-r2gains` | `c-lcm-k8-cfg1-delay2` | pair | 934 | -0.189 [-0.207, -0.171] (lower) | -0.026 [-0.028, -0.023] (lower) |

## H3 — noise-reinjecting minus deterministic, matched steps and delay

Positive Δ identity = the noise-reinjecting sampler preserves identity better (H3 holds).

### Levels

| configuration | NFE | split | n | identity | CLIP-T | face found |
|---|---:|---|---:|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | 4 | single | 425 | 0.554 [0.540, 0.567] | 0.181 [0.177, 0.186] | 100.0% |
| `c-lcm-k8-cfg1-delay2` | 8 | single | 425 | 0.536 [0.522, 0.549] | 0.188 [0.184, 0.192] | 99.5% |
| `h3-ddim-k20-eta0-delay4` | 40 | single | 425 | 0.590 [0.577, 0.603] | 0.195 [0.192, 0.199] | 100.0% |
| `h3-ddim-k20-eta1-delay4` | 40 | single | 425 | 0.587 [0.573, 0.600] | 0.201 [0.198, 0.205] | 99.3% |
| `h3-tcd-k4-gamma0-delay1` | 4 | single | 425 | 0.527 [0.512, 0.539] | 0.197 [0.193, 0.201] | 100.0% |
| `h3-tcd-k4-gamma0.5-delay1` | 4 | single | 425 | 0.535 [0.519, 0.549] | 0.187 [0.183, 0.192] | 100.0% |
| `h3-tcd-k4-gamma1-delay1` | 4 | single | 425 | 0.554 [0.540, 0.566] | 0.181 [0.177, 0.185] | 100.0% |
| `h3-tcd-k8-gamma0-delay2` | 8 | single | 425 | 0.503 [0.488, 0.517] | 0.202 [0.198, 0.206] | 100.0% |
| `c-lcm-k4-cfg1-delay1` | 4 | pair | 2172 | 0.388 [0.380, 0.396] | 0.211 [0.209, 0.212] | 89.4% |
| `c-lcm-k8-cfg1-delay2` | 8 | pair | 2172 | 0.385 [0.378, 0.393] | 0.211 [0.209, 0.213] | 90.4% |
| `h3-ddim-k20-eta0-delay4` | 40 | pair | 2172 | 0.468 [0.462, 0.474] | 0.224 [0.222, 0.225] | 95.6% |
| `h3-ddim-k20-eta1-delay4` | 40 | pair | 2172 | 0.398 [0.389, 0.407] | 0.221 [0.220, 0.223] | 84.8% |
| `h3-tcd-k4-gamma0-delay1` | 4 | pair | 2172 | 0.366 [0.359, 0.373] | 0.224 [0.222, 0.225] | 94.8% |
| `h3-tcd-k4-gamma0.5-delay1` | 4 | pair | 2172 | 0.368 [0.360, 0.375] | 0.217 [0.215, 0.218] | 90.5% |
| `h3-tcd-k4-gamma1-delay1` | 4 | pair | 2172 | 0.382 [0.374, 0.390] | 0.211 [0.209, 0.212] | 89.5% |
| `h3-tcd-k8-gamma0-delay2` | 8 | pair | 2172 | 0.339 [0.332, 0.347] | 0.227 [0.225, 0.228] | 93.6% |

### Paired differences

| configuration | vs | split | n | Δ identity | Δ CLIP-T |
|---|---|---|---:|---:|---:|
| `c-lcm-k4-cfg1-delay1` | `h3-tcd-k4-gamma0-delay1` | single | 439 | 0.028 [0.016, 0.040] (higher) | -0.016 [-0.019, -0.012] (lower) |
| `c-lcm-k4-cfg1-delay1` | `h3-tcd-k4-gamma0-delay1` | pair | 2196 | 0.023 [0.014, 0.031] (higher) | -0.013 [-0.015, -0.012] (lower) |
| `h3-tcd-k4-gamma0.5-delay1` | `h3-tcd-k4-gamma0-delay1` | single | 444 | 0.009 [-0.003, 0.022] (no difference) | -0.010 [-0.013, -0.007] (lower) |
| `h3-tcd-k4-gamma0.5-delay1` | `h3-tcd-k4-gamma0-delay1` | pair | 2193 | 0.001 [-0.006, 0.009] (no difference) | -0.007 [-0.009, -0.006] (lower) |
| `h3-tcd-k4-gamma1-delay1` | `h3-tcd-k4-gamma0-delay1` | single | 439 | 0.027 [0.015, 0.040] (higher) | -0.016 [-0.019, -0.013] (lower) |
| `h3-tcd-k4-gamma1-delay1` | `h3-tcd-k4-gamma0-delay1` | pair | 2192 | 0.016 [0.008, 0.025] (higher) | -0.013 [-0.015, -0.012] (lower) |
| `c-lcm-k8-cfg1-delay2` | `h3-tcd-k8-gamma0-delay2` | single | 444 | 0.033 [0.020, 0.047] (higher) | -0.014 [-0.018, -0.011] (lower) |
| `c-lcm-k8-cfg1-delay2` | `h3-tcd-k8-gamma0-delay2` | pair | 2201 | 0.046 [0.038, 0.055] (higher) | -0.016 [-0.017, -0.014] (lower) |
| `h3-ddim-k20-eta1-delay4` | `h3-ddim-k20-eta0-delay4` | single | 440 | -0.003 [-0.013, 0.008] (no difference) | 0.006 [0.003, 0.010] (higher) |
| `h3-ddim-k20-eta1-delay4` | `h3-ddim-k20-eta0-delay4` | pair | 2194 | -0.069 [-0.078, -0.060] (lower) | -0.003 [-0.004, -0.001] (lower) |

