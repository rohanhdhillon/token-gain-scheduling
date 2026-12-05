"""The switch-timing check reads failure tables and scores each prediction by its range."""
import csv
import tempfile
import unittest
from pathlib import Path

from experiments.switch_check import NOT_DRAWN, UNRECOGNIZABLE, check, markdown, sharp


def write_table(folder, rows):
    """A minimal failures.csv: {config: (not drawn, unrecognizable)} as fractions, with narrow intervals."""
    folder.mkdir(parents=True)
    columns = ["config", "split"] + [c + s for c in (NOT_DRAWN, UNRECOGNIZABLE) for s in ("", " lo", " hi")]
    with open(folder / "failures.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for config, (nd, un) in rows.items():
            w.writerow({"config": config, "split": "single", **{c: 0 for c in columns[2:]}})
            w.writerow({"config": config, "split": "pair", **{NOT_DRAWN: nd, NOT_DRAWN + " lo": nd - 0.01,
                                                              NOT_DRAWN + " hi": nd + 0.01, UNRECOGNIZABLE: un,
                                                              UNRECOGNIZABLE + " lo": un - 0.01,
                                                              UNRECOGNIZABLE + " hi": un + 0.01}})


class SwitchCheck(unittest.TestCase):
    def test_ranges_sharp_predictions_and_missing_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_table(root / "k3", {"c-lcm-k3-cfg1-delay1": (0.05, 0.08),   # 3-7%: inside
                                      "tgs-lcm-k3-delay0": (0.035, 0.06),      # 1-3%: outside, above
                                      "tgs-lcm-k3-soft0.5": (0.04, 0.07)})     # <= 4%: inside at the edge
            write_table(root / "k5", {"tgs-lcm-k5-delay2": (0.02, 0.12)})     # 1-5% inside; unrecognizable > 10%
            write_table(root / "k6", {"tgs-lcm-k6-delay2": (0.08, 0.09)})     # 3-7%: outside
            results = check(root)
            self.assertEqual([r["hit"] for r in results], [True, False, True, True, False])
            same, late = sharp(results)
            self.assertFalse(same[2])   # 5% vs 8%: a 3-point gap
            self.assertTrue(late[2])    # 12% > 10%
            text = markdown(results, [same, late])
            self.assertIn("3 of 5 range predictions confirmed", text)
            self.assertIn("outside (+0.5 points)", text)


if __name__ == "__main__":
    unittest.main()
