"""The first-step dial figure reads the tables experiments.ablation and evaluation.failures write."""
import csv
from pathlib import Path
import tempfile
import unittest

from experiments.first_step import CFG, ORIGINAL, SWEEP, interval, load, plot


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def failures(config, both):
    return {"config": config, "split": "pair", "both present": both, "both present lo": both - 0.01,
            "both present hi": both + 0.01, "face area": 0.2, "face area lo": 0.19, "face area hi": 0.21}


def summary(config, clip):
    return {"config": config, "split": "pair", "clip_text": clip, "clip_text_lo": clip - 0.001,
            "clip_text_hi": clip + 0.001}


class FirstStep(unittest.TestCase):
    def test_reads_both_table_formats_and_draws(self):
        with tempfile.TemporaryDirectory() as tmp:
            delay, baselines = Path(tmp) / "delay", Path(tmp) / "baselines"
            configs = [*SWEEP, CFG]
            write(delay / "failures.csv", [failures(c, 0.8 + 0.02 * i) for i, c in enumerate(configs)])
            write(delay / "summary.csv", [summary(c, 0.21 - 0.005 * i) for i, c in enumerate(configs)])
            write(baselines / "failures.csv", [failures(ORIGINAL, 0.93)])
            write(baselines / "a6000" / "summary.csv", [summary(ORIGINAL, 0.222)])
            tables, original = load(delay, baselines)
            for got, want in zip(interval(original["failures"], "both present"), (0.93, 0.92, 0.94)):
                self.assertAlmostEqual(got, want)
            self.assertAlmostEqual(interval(tables["summary"][CFG], "clip_text")[2], 0.186)
            out = Path(tmp) / "first_step.png"
            plot(tables, original, out)
            self.assertGreater(out.stat().st_size, 10_000)

    def test_missing_configuration_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            delay, baselines = Path(tmp) / "delay", Path(tmp) / "baselines"
            write(delay / "failures.csv", [failures(CFG, 0.8)])
            write(delay / "summary.csv", [summary(CFG, 0.21)])
            write(baselines / "failures.csv", [failures(ORIGINAL, 0.93)])
            write(baselines / "a6000" / "summary.csv", [summary(ORIGINAL, 0.222)])
            with self.assertRaises(SystemExit):
                load(delay, baselines)


if __name__ == "__main__":
    unittest.main()
