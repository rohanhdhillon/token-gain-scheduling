"""Failure-mode classes from per-face similarity records (evaluation.failures)."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from evaluation.failures import analyze, calibrate, classify, face_area, load

INDEX = {"A": 0, "B": 1, "C": 2}


def row(sims, subjects=("A", "B"), flag=False, case="k0"):
    return dict(config="x", case_id=case, seed=42, subjects=list(subjects), safety_flag=flag,
                faces=[dict(box=[0, 0, 1, 1], prob=0.99, area=0.1, sims=list(s) + [0.0]) for s in sims])


class Classes(unittest.TestCase):
    def check(self, sims, expected, subjects=("A", "B"), **kw):
        cls, details = classify(row(sims, subjects, **kw), INDEX, tau=0.5)
        self.assertEqual(cls, expected, msg=f"{sims}")
        return details

    def test_two_subject_classes(self):
        details = self.check([(0.7, 0.1), (0.2, 0.6)], "both present")
        self.assertAlmostEqual(details["leakage"], 0.15)
        self.assertEqual(self.check([(0.6, 0.55)], "merged")["missing_slot"], 1)
        self.assertEqual(self.check([(0.7, 0.1), (0.65, 0.2)], "duplicated")["missing_slot"], 1)
        self.check([(0.7, 0.1), (0.1, 0.3)], "one missing: other unrecognizable")
        self.check([(0.7, 0.1)], "one missing: other not drawn")
        self.assertEqual(self.check([(0.1, 0.8)], "one missing: other not drawn")["missing_slot"], 0)
        self.check([(0.2, 0.1)], "neither")
        self.check([], "no face")
        self.check([(0.7, 0.1), (0.2, 0.6)], "safety-flagged", flag=True)

    def test_matching_is_one_to_one(self):
        # One face resembles both strongly; the second face is the only candidate left for B.
        self.check([(0.9, 0.8), (0.3, 0.55)], "both present")
        self.check([(0.9, 0.8), (0.3, 0.45)], "merged")

    def test_face_area_counts_the_largest_faces_per_subject(self):
        faces = [dict(area=a) for a in (0.05, 0.3, 0.1)]
        self.assertAlmostEqual(face_area(dict(faces=faces), 2), 0.4)
        self.assertAlmostEqual(face_area(dict(faces=faces), 1), 0.3)
        self.assertEqual(face_area(dict(faces=[]), 2), 0.0)

    def test_single_subject_classes(self):
        self.check([(0.7, 0.0)], "recognized", subjects=("A",))
        self.check([(0.7, 0.0), (0.6, 0.0)], "duplicated", subjects=("A",))
        self.check([(0.3, 0.0)], "unrecognized", subjects=("A",))


class Calibration(unittest.TestCase):
    def test_equal_error_threshold_separates_genuine_from_impostor(self):
        rng = np.random.default_rng(0)
        rows = []
        for i in range(400):
            own = 0.7 + 0.08 * rng.standard_normal()
            others = 0.1 + 0.08 * rng.standard_normal(2)
            rows.append(row([(own, others[0])], subjects=("A",), case=f"s{i}"))
            rows[-1]["faces"][0]["sims"][2] = float(others[1])
        tau, eer, n = calibrate(rows, INDEX)
        self.assertEqual(n, 400)
        self.assertTrue(0.3 < tau < 0.5, tau)
        self.assertLess(eer, 0.01)


class EndToEnd(unittest.TestCase):
    def test_paired_difference_and_flag_handling(self):
        with tempfile.TemporaryDirectory() as tmp:
            faces = Path(tmp) / "faces"
            faces.mkdir()
            (faces / "references.json").write_text(json.dumps(dict(subjects=["A", "B", "C"])))
            base, few = [], []
            for i in range(60):
                base.append(row([(0.7, 0.1), (0.1, 0.7)], case=f"p{i}"))
                # The few-step configuration loses the second subject in every third case.
                few.append(row([(0.7, 0.1)] if i % 3 == 0 else [(0.7, 0.1), (0.1, 0.7)], case=f"p{i}",
                               flag=(i == 1)))
            for i in range(40):  # singles for calibration
                for rows in (base, few):
                    rows.append(row([(0.75, 0.05)], subjects=("A",), case=f"s{i}"))
            for name, rows in (("base", base), ("few", few)):
                (faces / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            data, index = load(faces)
            summary, paired, tau = analyze(data, index, Path(tmp) / "out", reference="base", figures=False)
            few_pairs = next(r for r in summary if r["config"] == "few" and r["split"] == "pair")
            self.assertAlmostEqual(few_pairs["one missing: other not drawn"], 20 / 60)
            self.assertAlmostEqual(few_pairs["safety-flagged"], 1 / 60)
            d = next(p for p in paired if p["config"] == "few" and p["cls"] == "both present")
            self.assertAlmostEqual(d["diff"], -21 / 60)
            self.assertLess(d["hi"], 0)
            # Face area skips the case flagged in "few" (in both configurations): 20 of the other 59
            # images draw one face of 0.1 instead of two.
            self.assertEqual(few_pairs["face area n"], 59)
            self.assertAlmostEqual(few_pairs["face area"], (20 * 0.1 + 39 * 0.2) / 59)
            d = next(p for p in paired if p["config"] == "few" and p["cls"] == "face area")
            self.assertAlmostEqual(d["diff"], -2 / 59)
            self.assertLess(d["hi"], 0)
            summary, _, _ = analyze(data, index, Path(tmp) / "out2", reference="base", drop_flagged=True,
                                    figures=False)
            self.assertEqual(next(r for r in summary if r["split"] == "pair")["n"], 59)
            self.assertIn("τ =", (Path(tmp) / "out" / "failures.md").read_text())
            # A fixed threshold skips calibration: at 0.8 no face is recognized.
            summary, _, tau = analyze(data, index, Path(tmp) / "out3", tau=0.8, figures=False)
            self.assertEqual(tau, 0.8)
            self.assertAlmostEqual(next(r for r in summary if r["config"] == "base" and r["split"] == "pair")
                                   ["neither"], 1.0)
            self.assertIn("fixed in advance", (Path(tmp) / "out3" / "failures.md").read_text())


if __name__ == "__main__":
    unittest.main()
