import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from evaluation.analyze import REFERENCE, analyze, load
from evaluation.score import greedy_min


class Matching(unittest.TestCase):
    def test_greedy_is_one_to_one(self):
        # Face 0 resembles both subjects; greedy gives it to subject 0 (0.9) and
        # subject 1 must take face 1, as in upstream greedy_matching.
        self.assertEqual(greedy_min([[0.9, 0.8], [0.1, 0.3]]).tolist(), [0.9, 0.3])

    def test_missing_faces_score_zero(self):
        self.assertEqual(greedy_min([[0.2, 0.7]]).tolist(), [0.0, 0.7])
        self.assertEqual(greedy_min(np.zeros((0, 2))).tolist(), [0.0, 0.0])

    def test_negative_similarity_clipped_and_extra_faces_ignored(self):
        self.assertEqual(greedy_min([[-0.2, 0.1], [0.5, -0.4], [0.0, 0.05]]).tolist(), [0.5, 0.1])


def row(config, case, subjects, identity, clip, nfe, flag=False):
    return dict(config=config, case_id=case, seed=42, subjects=["x"] * subjects, n_subjects=subjects,
                faces=subjects if identity > 0 else 0, identity=identity, identity_per_subject=[identity],
                clip_text=clip, nfe=nfe, unet_calls=nfe, elapsed_s=nfe / 50, peak_allocated_bytes=2**32,
                gpu="NVIDIA RTX A6000", safety_flag=flag)


class Analysis(unittest.TestCase):
    def test_paired_verdicts_and_flag_exclusion(self):
        rng = np.random.default_rng(1)
        few = "c-lcm-k4-cfg1-delay1"
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            scores = tmp / "scores"
            scores.mkdir()
            ref_rows, few_rows = [], []
            for i in range(60):
                s = 1 if i < 40 else 2
                base = 0.5 + 0.05 * rng.standard_normal()
                ref_rows.append(row(REFERENCE, f"k{i}", s, base, 0.25, 102))
                # Few-step identity drops by 0.1 on every case; prompt alignment is unchanged.
                few_rows.append(row(few, f"k{i}", s, base - 0.1, 0.25 + 0.001 * rng.standard_normal(), 4,
                                    flag=(i == 0)))
            for name, rows in ((REFERENCE, ref_rows), (few, few_rows)):
                (scores / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            summary, paired, eff = analyze(load(scores), None, None, tmp / "out", figures=False)

            singles = [r for r in summary if r["split"] == "single"]
            self.assertTrue(all(r["n"] == 39 for r in singles))  # flagged case dropped everywhere
            p = next(r for r in paired if r["config"] == few and r["split"] == "single")
            self.assertAlmostEqual(p["d_identity"], -0.1, places=6)
            self.assertEqual(p["identity_verdict"], "lower")
            self.assertEqual(p["clip_text_verdict"], "no difference")
            speed = next(e for e in eff if e["config"] == few)["speedup"]
            self.assertAlmostEqual(speed, 102 / 4)
            self.assertIn("H0", (tmp / "out" / "results.md").read_text())


if __name__ == "__main__":
    unittest.main()
