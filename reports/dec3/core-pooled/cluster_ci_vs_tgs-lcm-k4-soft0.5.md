Paired differences from `tgs-lcm-k4-soft0.5`: 95% intervals resampling cases, then resampling people (subjects for one person, subject pairs for two). An interval that excludes zero is marked *.

| Configuration | Split | Metric | Cases (clusters) | Difference | Case interval | People interval |
|---|---|---|---:|---:|---:|---:|
| `tgs-lcm-k4-late1.1` | one person | identity | 1324 (15) | +0.017 | [+0.011, +0.023]* | [+0.010, +0.024]* |
| `tgs-lcm-k4-late1.1` | one person | clip_text | 1324 (15) | +0.003 | [+0.001, +0.005]* | [+0.001, +0.005]* |
| `tgs-lcm-k4-late1.1` | two people | identity | 6587 (105) | -0.005 | [-0.009, -0.001]* | [-0.009, -0.000]* |
| `tgs-lcm-k4-late1.1` | two people | clip_text | 6587 (105) | -0.001 | [-0.001, +0.000] | [-0.001, +0.000] |
| `tgs-lcm-k4-late1.1` | two people | both_present | 6587 (105) | -3.6 | [-4.5, -2.6]* | [-4.4, -2.8]* |
| `tgs-lcm-k4-soft0.5_late1.1` | one person | identity | 1329 (15) | +0.016 | [+0.014, +0.019]* | [+0.010, +0.022]* |
| `tgs-lcm-k4-soft0.5_late1.1` | one person | clip_text | 1329 (15) | -0.002 | [-0.003, -0.002]* | [-0.003, -0.002]* |
| `tgs-lcm-k4-soft0.5_late1.1` | two people | identity | 6591 (105) | +0.015 | [+0.013, +0.016]* | [+0.011, +0.019]* |
| `tgs-lcm-k4-soft0.5_late1.1` | two people | clip_text | 6591 (105) | -0.003 | [-0.003, -0.002]* | [-0.003, -0.002]* |
| `tgs-lcm-k4-soft0.5_late1.1` | two people | both_present | 6591 (105) | +0.1 | [-0.4, +0.6] | [-0.4, +0.7] |
| `tgs-lcm-k4-learned_l1` | one person | identity | 1327 (15) | +0.017 | [+0.013, +0.021]* | [+0.012, +0.023]* |
| `tgs-lcm-k4-learned_l1` | one person | clip_text | 1327 (15) | -0.000 | [-0.001, +0.001] | [-0.002, +0.001] |
| `tgs-lcm-k4-learned_l1` | two people | identity | 6588 (105) | +0.016 | [+0.014, +0.019]* | [+0.012, +0.020]* |
| `tgs-lcm-k4-learned_l1` | two people | clip_text | 6588 (105) | -0.001 | [-0.001, -0.001]* | [-0.001, -0.000]* |
| `tgs-lcm-k4-learned_l1` | two people | both_present | 6588 (105) | +0.9 | [+0.2, +1.5]* | [+0.2, +1.5]* |
| `tgs-lcm-k4-learned_l2` | one person | identity | 1324 (15) | +0.019 | [+0.013, +0.025]* | [+0.013, +0.024]* |
| `tgs-lcm-k4-learned_l2` | one person | clip_text | 1324 (15) | +0.006 | [+0.004, +0.007]* | [+0.004, +0.008]* |
| `tgs-lcm-k4-learned_l2` | two people | identity | 6585 (105) | -0.007 | [-0.011, -0.003]* | [-0.011, -0.003]* |
| `tgs-lcm-k4-learned_l2` | two people | clip_text | 6585 (105) | +0.002 | [+0.001, +0.003]* | [+0.001, +0.003]* |
| `tgs-lcm-k4-learned_l2` | two people | both_present | 6585 (105) | -3.2 | [-4.2, -2.3]* | [-4.0, -2.5]* |

both_present is in percentage points of two-person images (τ = 0.260).
