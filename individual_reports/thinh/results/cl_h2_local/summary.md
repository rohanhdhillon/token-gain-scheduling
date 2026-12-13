# H2 summary: `runs/cl_h2_local`

K=4, timesteps=[999, 759, 499, 259], g0=[0.0, 1.0, 1.0, 1.0], delta=0.05, 120 units (subject × prompt × seed).

## Readout `I_lat`  (120 units)

- levels (median): zero=0.0000, base=1.0000, ref=0.6922
- ĉ_k median [IQR]: -0.0083 [-0.0944,0.0563], 0.4100 [0.1338,0.6736], 0.0596 [0.0320,0.1037], 0.0113 [0.0078,0.0167]
- **additivity** (pair vs sum of single-step responses): n=720, R²=-0.378, Pearson=0.376, Spearman=0.042, median |err|=0.0273 (median |effect|=0.0120)
- **H2, finite-difference prediction of test schedules**: n=1440, R²=-0.725, Pearson=0.333, Spearman=0.194, median |err|=0.0518 (median |effect|=0.0423)
  - near g0 (max|Δg| ≤ 1): n=1440, R²=-0.725, Pearson=0.333, Spearman=0.194, median |err|=0.0518 (median |effect|=0.0423)
  - far (max|Δg| > 1): n=0
- ρ̂_k (late-anchored, no step-1 assumption): [0.9445, -1.8214, 0.4233, 0.8366] (valid in 43% of units)
- ρ̂_k (immediate responses, assumes ρ₁): [0.0, -4.612, 0.2362, 0.8508]
- ρ̂_k (R2 inversion of ĉ): [0.0, 0.1399, 0.9065, 0.9814] (valid in 37% of units)
- **theory (R2 with measured ρ̂) prediction**: n=1440, R²=-3105353036.360, Pearson=0.065, Spearman=0.062, median |err|=0.0727 (median |effect|=0.0423)
- one-parameter Gaussian fit: w_eff=0.0389 (immediate, rms 2.34); w_eff=2.88 (ĉ shape, rms 0.259)

| test schedule | gains | actual (median) | fd-predicted (median) |
|---|---|---|---|
| all+0.05 | [0.0, 1.05, 1.05, 1.05] | -0.0408 | 0.0242 |
| all+0.1 | [0.0, 1.1, 1.1, 1.1] | -0.0991 | 0.0484 |
| all-0.05 | [0.0, 0.95, 0.95, 0.95] | -0.0925 | -0.0242 |
| s1+0.1 | [0.1, 1.0, 1.0, 1.0] | -0.0253 | -0.0008 |
| s2+0.1 | [0.0, 1.1, 1.0, 1.0] | -0.0942 | 0.0410 |
| s2+0.1_s4-0.1 | [0.0, 1.1, 1.0, 0.9] | -0.0958 | 0.0400 |
| s2-0.05_s3+0.1 | [0.0, 0.95, 1.1, 1.0] | -0.0686 | -0.0135 |
| s2-0.1 | [0.0, 0.9, 1.0, 1.0] | -0.1950 | -0.0410 |
| s3+0.1 | [0.0, 1.0, 1.1, 1.0] | -0.0033 | 0.0060 |
| s3-0.1 | [0.0, 1.0, 0.9, 1.0] | -0.0152 | -0.0060 |
| s4+0.1 | [0.0, 1.0, 1.0, 1.1] | 0.0003 | 0.0011 |
| s4-0.1 | [0.0, 1.0, 1.0, 0.9] | -0.0019 | -0.0011 |

## Readout `face_sim`  (120 units)

- levels (median): zero=0.0564, base=0.5881, ref=0.5696
- ĉ_k median [IQR]: 0.0007 [-0.3207,0.2589], 0.0728 [-0.4005,0.5799], 0.0885 [-0.0384,0.2462], 0.1448 [-0.0020,0.2866]
- **additivity** (pair vs sum of single-step responses): n=720, R²=0.221, Pearson=0.522, Spearman=0.499, median |err|=0.0215 (median |effect|=0.0242)
- **H2, finite-difference prediction of test schedules**: n=1440, R²=-0.580, Pearson=0.368, Spearman=0.406, median |err|=0.0280 (median |effect|=0.0297)
  - near g0 (max|Δg| ≤ 1): n=1440, R²=-0.580, Pearson=0.368, Spearman=0.406, median |err|=0.0280 (median |effect|=0.0297)
  - far (max|Δg| > 1): n=0

| test schedule | gains | actual (median) | fd-predicted (median) |
|---|---|---|---|
| all+0.05 | [0.0, 1.05, 1.05, 1.05] | 0.0104 | 0.0126 |
| all+0.1 | [0.0, 1.1, 1.1, 1.1] | 0.0182 | 0.0252 |
| all-0.05 | [0.0, 0.95, 0.95, 0.95] | -0.0213 | -0.0126 |
| s1+0.1 | [0.1, 1.0, 1.0, 1.0] | -0.0019 | 0.0001 |
| s2+0.1 | [0.0, 1.1, 1.0, 1.0] | 0.0079 | 0.0073 |
| s2+0.1_s4-0.1 | [0.0, 1.1, 1.0, 0.9] | -0.0102 | -0.0065 |
| s2-0.05_s3+0.1 | [0.0, 0.95, 1.1, 1.0] | 0.0048 | 0.0056 |
| s2-0.1 | [0.0, 0.9, 1.0, 1.0] | -0.0169 | -0.0073 |
| s3+0.1 | [0.0, 1.0, 1.1, 1.0] | 0.0088 | 0.0089 |
| s3-0.1 | [0.0, 1.0, 0.9, 1.0] | -0.0148 | -0.0089 |
| s4+0.1 | [0.0, 1.0, 1.0, 1.1] | 0.0116 | 0.0145 |
| s4-0.1 | [0.0, 1.0, 1.0, 0.9] | -0.0207 | -0.0145 |

## Readout `clip_t`  (120 units)

- levels (median): zero=0.2102, base=0.1998, ref=0.1620
- ĉ_k median [IQR]: -0.0056 [-0.0370,0.0290], -0.0179 [-0.1461,0.0456], -0.0136 [-0.0476,0.0205], -0.0037 [-0.0256,0.0120]
- **additivity** (pair vs sum of single-step responses): n=720, R²=0.386, Pearson=0.638, Spearman=0.627, median |err|=0.0031 (median |effect|=0.0042)
- **H2, finite-difference prediction of test schedules**: n=1440, R²=-0.035, Pearson=0.446, Spearman=0.508, median |err|=0.0044 (median |effect|=0.0052)
  - near g0 (max|Δg| ≤ 1): n=1440, R²=-0.035, Pearson=0.446, Spearman=0.508, median |err|=0.0044 (median |effect|=0.0052)
  - far (max|Δg| > 1): n=0

| test schedule | gains | actual (median) | fd-predicted (median) |
|---|---|---|---|
| all+0.05 | [0.0, 1.05, 1.05, 1.05] | -0.0038 | -0.0029 |
| all+0.1 | [0.0, 1.1, 1.1, 1.1] | -0.0068 | -0.0059 |
| all-0.05 | [0.0, 0.95, 0.95, 0.95] | 0.0030 | 0.0029 |
| s1+0.1 | [0.1, 1.0, 1.0, 1.0] | -0.0001 | -0.0006 |
| s2+0.1 | [0.0, 1.1, 1.0, 1.0] | -0.0044 | -0.0018 |
| s2+0.1_s4-0.1 | [0.0, 1.1, 1.0, 0.9] | -0.0026 | -0.0013 |
| s2-0.05_s3+0.1 | [0.0, 0.95, 1.1, 1.0] | -0.0006 | 0.0002 |
| s2-0.1 | [0.0, 0.9, 1.0, 1.0] | 0.0033 | 0.0018 |
| s3+0.1 | [0.0, 1.0, 1.1, 1.0] | -0.0010 | -0.0014 |
| s3-0.1 | [0.0, 1.0, 0.9, 1.0] | 0.0012 | 0.0014 |
| s4+0.1 | [0.0, 1.0, 1.0, 1.1] | -0.0004 | -0.0004 |
| s4-0.1 | [0.0, 1.0, 1.0, 0.9] | 0.0007 | 0.0004 |

## Method (e) gains

Estimator used: `fd_inversion` → `{"K": 4, "timesteps": [999, 759, 499, 259], "gains": [0.0, 1.1626068386704975, 1.0, 1.0]}`

| estimator | ρ̂₂ | 95% CI | valid | gains |
|---|---|---|---|---|
| late_anchored | -1.8214 | [-3.8994, 0.2911] | False | None |
| immediate | -4.6120 | [-7.1623, 1.9761] | False | None |
| fd_inversion | 0.1399 |  | True | [0.0, 1.163, 1.0, 1.0] |

c_K / r_K (median, should be 1): 1.001584953851614

