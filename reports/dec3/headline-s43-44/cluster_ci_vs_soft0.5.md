Paired differences from `tgs-lcm-k4-soft0.5`: 95% intervals resampling cases, then resampling people (subjects for one person, subject pairs for two). An interval that excludes zero is marked *.

| Configuration | Split | Metric | Cases (clusters) | Difference | Case interval | People interval |
|---|---|---|---:|---:|---:|---:|
| `tgs-lcm-k4-soft0.5_late1.1` | one person | identity | 888 (15) | +0.016 | [+0.013, +0.020]* | [+0.010, +0.023]* |
| `tgs-lcm-k4-soft0.5_late1.1` | one person | clip_text | 888 (15) | -0.002 | [-0.003, -0.002]* | [-0.003, -0.002]* |
| `tgs-lcm-k4-soft0.5_late1.1` | two people | identity | 4395 (105) | +0.015 | [+0.014, +0.017]* | [+0.012, +0.020]* |
| `tgs-lcm-k4-soft0.5_late1.1` | two people | clip_text | 4395 (105) | -0.003 | [-0.003, -0.002]* | [-0.003, -0.002]* |
| `tgs-lcm-k4-soft0.5_late1.1` | two people | both_present | 4395 (105) | +0.3 | [-0.4, +0.8] | [-0.4, +0.9] |
| `tgs-lcm-k4-learned_l1` | one person | identity | 885 (15) | +0.020 | [+0.015, +0.025]* | [+0.014, +0.025]* |
| `tgs-lcm-k4-learned_l1` | one person | clip_text | 885 (15) | -0.001 | [-0.002, +0.001] | [-0.002, +0.001] |
| `tgs-lcm-k4-learned_l1` | two people | identity | 4391 (105) | +0.014 | [+0.012, +0.017]* | [+0.011, +0.018]* |
| `tgs-lcm-k4-learned_l1` | two people | clip_text | 4391 (105) | -0.001 | [-0.001, -0.000]* | [-0.001, -0.000]* |
| `tgs-lcm-k4-learned_l1` | two people | both_present | 4391 (105) | +0.4 | [-0.4, +1.1] | [-0.4, +1.1] |

both_present is in percentage points of two-person images (τ = 0.260).
