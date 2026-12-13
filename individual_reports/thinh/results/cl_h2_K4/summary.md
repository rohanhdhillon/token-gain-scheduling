# H2 summary: `runs/cl_h2_K4`

K=4, timesteps=[999, 759, 499, 259], g0=[0.0, 1.0, 1.0, 1.0], delta=0.25, 180 units (subject × prompt × seed).

## Readout `I_lat`  (180 units)

- levels (median): zero=0.0000, base=1.0000, ref=0.6752
- ĉ_k median [IQR]: -0.1046 [-0.2348,-0.0248], 0.3717 [0.1896,0.5629], 0.0330 [0.0070,0.0610], 0.0064 [0.0018,0.0108]
- **additivity** (pair vs sum of single-step responses): n=1080, R²=-3.268, Pearson=0.079, Spearman=-0.028, median |err|=0.2069 (median |effect|=0.1731)
- **H2, finite-difference prediction of test schedules**: n=3600, R²=-17.821, Pearson=0.288, Spearman=0.341, median |err|=0.6073 (median |effect|=0.4767)
  - near g0 (max|Δg| ≤ 1): n=1980, R²=-4.825, Pearson=0.487, Spearman=0.419, median |err|=0.5361 (median |effect|=0.4613)
  - far (max|Δg| > 1): n=1620, R²=-102.830, Pearson=0.233, Spearman=0.309, median |err|=0.7974 (median |effect|=0.4904)
- ρ̂_k (late-anchored, no step-1 assumption): [0.9498, -5.8965, 0.2693, 0.8255] (valid in 46% of units)
- ρ̂_k (immediate responses, assumes ρ₁): [0.0, -4.964, 0.4948, 0.9238]
- ρ̂_k (R2 inversion of ĉ): [0.0, 0.1731, 0.9309, 0.987] (valid in 13% of units)
- **theory (R2 with measured ρ̂) prediction**: n=3600, R²=-65182554069.666, Pearson=0.096, Spearman=0.193, median |err|=0.8202 (median |effect|=0.4767)
- one-parameter Gaussian fit: w_eff=0.0692 (immediate, rms 2.53); w_eff=2.4 (ĉ shape, rms 0.487)

| test schedule | gains | actual (median) | fd-predicted (median) |
|---|---|---|---|
| delay2 | [0.0, 0.0, 1.0, 1.0] | -0.8019 | -0.3717 |
| delay3 | [0.0, 0.0, 0.0, 1.0] | -0.9774 | -0.4072 |
| last_x2 | [0.0, 1.0, 1.0, 2.0] | -0.0879 | 0.0064 |
| rand0 | [0.0, 1.91, 0.81, 0.12] | -0.4706 | 0.3275 |
| rand1 | [0.0, 0.05, 2.44, 2.74] | -0.6304 | -0.2898 |
| rand2 | [0.0, 1.82, 2.19, 1.63] | -0.4723 | 0.3478 |
| rand3 | [0.0, 2.8, 2.45, 0.01] | -0.4741 | 0.7186 |
| rand4 | [0.0, 2.57, 0.1, 2.19] | -0.4820 | 0.5655 |
| rand5 | [0.0, 0.53, 2.59, 1.62] | -0.6090 | -0.1153 |
| rand_nodelay0 | [0.6, 0.84, 0.06, 0.25] | -0.3924 | -0.1649 |
| rand_nodelay1 | [1.34, 1.29, 1.23, 0.77] | -0.3286 | -0.0314 |
| step2x1.5 | [0.0, 1.5, 1.0, 1.0] | -0.3816 | 0.1858 |
| step2x2 | [0.0, 2.0, 1.0, 1.0] | -0.4494 | 0.3717 |
| step2x3 | [0.0, 3.0, 1.0, 1.0] | -0.4513 | 0.7434 |
| theory_match_fc | [0.0, 4.22, 4.21, 5.0] | -0.4739 | 1.3493 |
| theory_r2_init_w1 | [0.0, 1.3, 1.0, 1.0] | -0.2863 | 0.1101 |
| uniform0.5 | [0.0, 0.5, 0.5, 0.5] | -0.8586 | -0.2088 |
| uniform1.5 | [0.0, 1.5, 1.5, 1.5] | -0.3956 | 0.2088 |
| uniform2 | [0.0, 2.0, 2.0, 2.0] | -0.4744 | 0.4176 |
| uniform3 | [0.0, 3.0, 3.0, 3.0] | -0.4716 | 0.8351 |

## Readout `face_sim`  (180 units)

- levels (median): zero=0.0572, base=0.5815, ref=0.5808
- ĉ_k median [IQR]: 0.0147 [-0.0771,0.1146], 0.0323 [-0.0974,0.1429], 0.1138 [0.0076,0.1994], 0.1368 [0.0259,0.2440]
- **additivity** (pair vs sum of single-step responses): n=1080, R²=-0.168, Pearson=0.369, Spearman=0.383, median |err|=0.0584 (median |effect|=0.0551)
- **H2, finite-difference prediction of test schedules**: n=3600, R²=-7.775, Pearson=-0.184, Spearman=-0.192, median |err|=0.3857 (median |effect|=0.3566)
  - near g0 (max|Δg| ≤ 1): n=1980, R²=-2.330, Pearson=0.006, Spearman=0.063, median |err|=0.2340 (median |effect|=0.2331)
  - far (max|Δg| > 1): n=1620, R²=-16.763, Pearson=-0.140, Spearman=-0.159, median |err|=0.7102 (median |effect|=0.5281)

| test schedule | gains | actual (median) | fd-predicted (median) |
|---|---|---|---|
| delay2 | [0.0, 0.0, 1.0, 1.0] | -0.0642 | -0.0323 |
| delay3 | [0.0, 0.0, 0.0, 1.0] | -0.2582 | -0.1583 |
| last_x2 | [0.0, 1.0, 1.0, 2.0] | -0.2045 | 0.1368 |
| rand0 | [0.0, 1.91, 0.81, 0.12] | -0.3839 | -0.1272 |
| rand1 | [0.0, 0.05, 2.44, 2.74] | -0.5805 | 0.3403 |
| rand2 | [0.0, 1.82, 2.19, 1.63] | -0.5782 | 0.2532 |
| rand3 | [0.0, 2.8, 2.45, 0.01] | -0.5810 | 0.0522 |
| rand4 | [0.0, 2.57, 0.1, 2.19] | -0.5810 | 0.1160 |
| rand5 | [0.0, 0.53, 2.59, 1.62] | -0.4847 | 0.2482 |
| rand_nodelay0 | [0.6, 0.84, 0.06, 0.25] | -0.3701 | -0.1966 |
| rand_nodelay1 | [1.34, 1.29, 1.23, 0.77] | -0.0928 | 0.0291 |
| step2x1.5 | [0.0, 1.5, 1.0, 1.0] | -0.0294 | 0.0162 |
| step2x2 | [0.0, 2.0, 1.0, 1.0] | -0.0447 | 0.0323 |
| step2x3 | [0.0, 3.0, 1.0, 1.0] | -0.0497 | 0.0646 |
| theory_match_fc | [0.0, 4.22, 4.21, 5.0] | -0.5815 | 0.9392 |
| theory_r2_init_w1 | [0.0, 1.3, 1.0, 1.0] | -0.0092 | 0.0096 |
| uniform0.5 | [0.0, 0.5, 0.5, 0.5] | -0.4818 | -0.1375 |
| uniform1.5 | [0.0, 1.5, 1.5, 1.5] | -0.2666 | 0.1375 |
| uniform2 | [0.0, 2.0, 2.0, 2.0] | -0.5815 | 0.2750 |
| uniform3 | [0.0, 3.0, 3.0, 3.0] | -0.5815 | 0.5500 |

## Readout `clip_t`  (180 units)

- levels (median): zero=0.2148, base=0.1932, ref=0.1600
- ĉ_k median [IQR]: -0.0017 [-0.0197,0.0155], -0.0266 [-0.0781,0.0018], -0.0094 [-0.0339,0.0096], -0.0049 [-0.0235,0.0062]
- **additivity** (pair vs sum of single-step responses): n=1080, R²=0.279, Pearson=0.546, Spearman=0.510, median |err|=0.0097 (median |effect|=0.0125)
- **H2, finite-difference prediction of test schedules**: n=3600, R²=-8.917, Pearson=0.141, Spearman=0.221, median |err|=0.0492 (median |effect|=0.0293)
  - near g0 (max|Δg| ≤ 1): n=1980, R²=-1.484, Pearson=0.380, Spearman=0.367, median |err|=0.0346 (median |effect|=0.0262)
  - far (max|Δg| > 1): n=1620, R²=-19.675, Pearson=-0.051, Spearman=-0.006, median |err|=0.0749 (median |effect|=0.0333)

| test schedule | gains | actual (median) | fd-predicted (median) |
|---|---|---|---|
| delay2 | [0.0, 0.0, 1.0, 1.0] | 0.0152 | 0.0266 |
| delay3 | [0.0, 0.0, 0.0, 1.0] | 0.0257 | 0.0424 |
| last_x2 | [0.0, 1.0, 1.0, 2.0] | 0.0022 | -0.0049 |
| rand0 | [0.0, 1.91, 0.81, 0.12] | 0.0202 | -0.0143 |
| rand1 | [0.0, 0.05, 2.44, 2.74] | 0.0083 | -0.0022 |
| rand2 | [0.0, 1.82, 2.19, 1.63] | -0.0381 | -0.0410 |
| rand3 | [0.0, 2.8, 2.45, 0.01] | -0.0305 | -0.0582 |
| rand4 | [0.0, 2.57, 0.1, 2.19] | -0.0123 | -0.0451 |
| rand5 | [0.0, 0.53, 2.59, 1.62] | -0.0126 | -0.0077 |
| rand_nodelay0 | [0.6, 0.84, 0.06, 0.25] | 0.0101 | 0.0161 |
| rand_nodelay1 | [1.34, 1.29, 1.23, 0.77] | -0.0443 | -0.0134 |
| step2x1.5 | [0.0, 1.5, 1.0, 1.0] | -0.0039 | -0.0133 |
| step2x2 | [0.0, 2.0, 1.0, 1.0] | 0.0047 | -0.0266 |
| step2x3 | [0.0, 3.0, 1.0, 1.0] | -0.0079 | -0.0531 |
| theory_match_fc | [0.0, 4.22, 4.21, 5.0] | -0.0125 | -0.1642 |
| theory_r2_init_w1 | [0.0, 1.3, 1.0, 1.0] | -0.0100 | -0.0079 |
| uniform0.5 | [0.0, 0.5, 0.5, 0.5] | 0.0176 | 0.0236 |
| uniform1.5 | [0.0, 1.5, 1.5, 1.5] | -0.0544 | -0.0236 |
| uniform2 | [0.0, 2.0, 2.0, 2.0] | -0.0344 | -0.0473 |
| uniform3 | [0.0, 3.0, 3.0, 3.0] | -0.0323 | -0.0945 |

## FastComposer reference (100 NFE)

- FaceNet sim: FastComposer 0.6116 vs LCM base 0.5815; CLIP-T FastComposer 0.2070
- uniform gain on steps ≥2 that would match FastComposer's FaceNet score, by LINEAR extrapolation of ĉ: 1.07 [1.01, 1.14] (only trustworthy if H1/H2 show linearity out that far)

## Method (e) gains

Estimator used: `fd_inversion` → `{"K": 4, "timesteps": [999, 759, 499, 259], "gains": [0.0, 1.20933814995713, 1.0, 1.0]}`

| estimator | ρ̂₂ | 95% CI | valid | gains |
|---|---|---|---|---|
| late_anchored | -5.8965 | [-7.5340, -2.7701] | False | None |
| immediate | -4.9640 | [-7.4819, -2.0625] | False | None |
| fd_inversion | 0.1731 |  | True | [0.0, 1.209, 1.0, 1.0] |

c_K / r_K (median, should be 1): 0.9987599929844516

