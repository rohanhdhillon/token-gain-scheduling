Paired differences from `tgs-lcm-k4-soft0.5`: 95% intervals resampling cases, then resampling people (subjects for one person, subject pairs for two). An interval that excludes zero is marked *.

| Configuration | Split | Metric | Cases (clusters) | Difference | Case interval | People interval |
|---|---|---|---:|---:|---:|---:|
| `tgs-lcm-k4-searched` | one person | identity | 591 (10) | -0.001 | [-0.009, +0.007] | [-0.012, +0.011] |
| `tgs-lcm-k4-searched` | one person | clip_text | 591 (10) | +0.004 | [+0.002, +0.006]* | [+0.002, +0.006]* |
| `tgs-lcm-k4-searched` | two people | identity | 1875 (45) | +0.011 | [+0.005, +0.018]* | [+0.001, +0.022]* |
| `tgs-lcm-k4-searched` | two people | clip_text | 1875 (45) | +0.005 | [+0.004, +0.006]* | [+0.003, +0.006]* |
| `tgs-lcm-k4-learned_l1` | one person | identity | 591 (10) | +0.014 | [+0.008, +0.019]* | [+0.006, +0.022]* |
| `tgs-lcm-k4-learned_l1` | one person | clip_text | 591 (10) | -0.001 | [-0.002, +0.000] | [-0.002, +0.000] |
| `tgs-lcm-k4-learned_l1` | two people | identity | 1876 (45) | +0.019 | [+0.014, +0.024]* | [+0.012, +0.027]* |
| `tgs-lcm-k4-learned_l1` | two people | clip_text | 1876 (45) | -0.001 | [-0.002, -0.000]* | [-0.002, -0.000]* |
