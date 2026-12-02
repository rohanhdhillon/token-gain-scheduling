# First-named subject or identity

Each two-subject case is generated twice, naming either person first (same people, template and seed). Faces are recognized at FaceNet similarity ≥ τ = 0.260. A subject is *lost* when it is not drawn, drawn unrecognizably, merged into the other subject's face, or replaced by a second copy of the other.

| Configuration | Order | Images | Both present | Second-named lost | First-named lost | First-named drawn twice | Second-named drawn twice |
|---|---|---:|---:|---:|---:|---:|---:|
| (c) LCM K=4 | as listed | 2205 | 80.1% | 11.4% | 7.4% | 0.4% | 0.5% |
| (c) LCM K=4 | swapped | 2205 | 78.2% | 14.6% | 6.1% | 1.1% | 0.1% |
| TGS k1.5 | as listed | 2205 | 61.5% | 30.5% | 6.2% | 10.8% | 0.5% |
| TGS k1.5 | swapped | 2205 | 63.1% | 29.3% | 5.8% | 9.8% | 0.5% |
| TGS k2 | as listed | 2205 | 39.5% | 51.5% | 5.4% | 29.2% | 0.5% |
| TGS k2 | swapped | 2205 | 43.6% | 46.8% | 5.9% | 24.2% | 1.1% |
| TGS soft0.5 | as listed | 2205 | 84.9% | 8.6% | 5.6% | 1.0% | 0.4% |
| TGS soft0.5 | swapped | 2205 | 83.9% | 10.7% | 4.8% | 0.7% | 0.2% |

When a subject is lost in both orders of a case, which one is it? A pure position effect loses the same prompt slot both times; a pure identity effect loses the same person. Brackets are 95% Wilson intervals.

| Configuration | Cases losing one subject in both orders | Same prompt slot both times | Same person both times |
|---|---:|---:|---:|
| (c) LCM K=4 | 214 | 32% [26, 39] | 68% [61, 74] |
| TGS k1.5 | 369 | 61% [56, 66] | 39% [34, 44] |
| TGS k2 | 654 | 76% [73, 80] | 24% [20, 27] |
| TGS soft0.5 | 123 | 37% [29, 46] | 63% [54, 71] |
