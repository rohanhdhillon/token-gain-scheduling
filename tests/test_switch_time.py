"""The switch-time figure places each binary schedule at the LCM timestep where identity switches on."""
import csv
from pathlib import Path
import tempfile
import unittest

from experiments.switch_time import PANELS, POINTS, TIMESTEPS, load, plot, positions

COLUMNS = [c for _, c in PANELS]


def write_tables(reports, skip=()):
    """A failures.csv per report folder: pair rows for its configurations, plus a single-subject row to ignore."""
    folders = {}
    for i, (_, folder, config, _) in enumerate(POINTS):
        if config not in skip:
            folders.setdefault(folder, []).append((i, config))
    for folder, rows in folders.items():
        path = reports / folder / "failures.csv"
        path.parent.mkdir(parents=True)
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["config", "split", "recognized"] +
                               [c + s for c in COLUMNS for s in ("", " lo", " hi")])
            w.writeheader()
            for i, config in rows:
                w.writerow({"config": config, "split": "pair",
                            **{c + s: 0.01 * (i + 1) + d for c in COLUMNS for s, d in (("", 0), (" lo", -0.005),
                                                                                        (" hi", 0.005))}})
                w.writerow({"config": config, "split": "single", "recognized": 0.9})


class SwitchTime(unittest.TestCase):
    def test_places_each_schedule_at_its_switch(self):
        with tempfile.TemporaryDirectory() as tmp:
            reports = Path(tmp)
            write_tables(reports)
            points = load(reports)
            switch = {p["config"]: p["t"] for p in points}
            self.assertEqual(switch["tgs-lcm-k8-delay1"], 879)
            self.assertEqual(switch["c-lcm-k6-cfg1-delay1"], 839)
            self.assertEqual((switch["c-lcm-k4-cfg1-delay1"], switch["c-lcm-k8-cfg1-delay2"]), (759, 759))
            self.assertEqual((switch["tgs-lcm-k4-nodelay"], switch["c-lcm-k2-cfg1-delay0"]), (999, 999))
            k8 = next(p for p in points if p["config"] == "tgs-lcm-k8-delay3")
            for got, want in zip(k8["stats"]["both present"], (9.0, 8.5, 9.5)):  # ninth point, in percent
                self.assertAlmostEqual(got, want)
            xs = dict(zip(switch, positions(points)))
            self.assertEqual(xs["c-lcm-k6-cfg1-delay1"], 839)  # alone at its timestep: not moved
            self.assertGreater(xs["c-lcm-k4-cfg1-delay1"], xs["c-lcm-k8-cfg1-delay2"])  # shared: spread by K
            self.assertEqual(xs["c-lcm-k4-cfg1-delay1"] + xs["c-lcm-k8-cfg1-delay2"], 2 * 759)
            out = reports / "switch_time.png"
            plot(points, out)
            self.assertGreater(out.stat().st_size, 10_000)

    def test_missing_configuration_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_tables(Path(tmp), skip={"tgs-lcm-k8-delay3"})
            with self.assertRaises(SystemExit):
                load(Path(tmp))

    def test_timesteps_match_the_lcm_scheduler(self):
        from diffusers import LCMScheduler
        # Stable Diffusion 1.5's scheduler settings, as recorded with every image.
        scheduler = LCMScheduler(beta_start=0.00085, beta_end=0.012, beta_schedule="scaled_linear",
                                 set_alpha_to_one=False, steps_offset=1)
        for k, timesteps in TIMESTEPS.items():
            scheduler.set_timesteps(k)
            self.assertEqual(tuple(scheduler.timesteps.tolist()), timesteps)


if __name__ == "__main__":
    unittest.main()
