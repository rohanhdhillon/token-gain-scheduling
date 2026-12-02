"""Gain schedules (method 'tgs') for tgs.run."""
import json
from pathlib import Path
import tempfile
import unittest
from tgs.config import Schedule
from tgs.run import read_schedules, same_record


class Schedules(unittest.TestCase):
    def test_shared_and_pair_forms_normalize(self):
        shared = Schedule("g1.5", [0, 1.5, 1.5, 1.5])
        pairs = Schedule("k2", [[0, 0], [2, 1], [2, 1], [2, 1]])
        self.assertEqual((shared.steps, shared.key, shared.gains[1]), (4, "tgs-lcm-k4-g1.5", 1.5))
        self.assertEqual((pairs.steps, pairs.key, pairs.gains[1]), (4, "tgs-lcm-k4-k2", (2.0, 1.0)))
        self.assertEqual((pairs.scheduler, pairs.cfg), ("lcm", 1.0))

    def test_rejects_malformed_schedules(self):
        for name, gains in (("mixed", [0, [1, 1]]), ("triple", [[0, 0, 0]]), ("empty", []),
                            ("bad/name", [0, 1]), ("nan", [0, float("nan")]), ("text", [0, "1"])):
            with self.assertRaises(ValueError, msg=name):
                Schedule(name, gains)
        with self.assertRaises(ValueError):
            Schedule("guided", [0, 1], cfg=1.5)

    def test_schedule_file_and_unique_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s.json"
            path.write_text(json.dumps([{"name": "a", "gains": [0, 1]}, {"name": "b", "gains": [[0, 0], [2, 1]]}]))
            self.assertEqual([s.key for s in read_schedules(path)], ["tgs-lcm-k2-a", "tgs-lcm-k2-b"])
            path.write_text(json.dumps([{"name": "a", "gains": [0, 1]}] * 2))
            with self.assertRaises(ValueError):
                read_schedules(path)

    def test_resume_compares_records_as_stored(self):
        identity = dict(seed=42, config=dict(name="k2", gains=((0.0, 0.0), (2.0, 1.0))))
        stored = json.loads(json.dumps(identity))  # tuples come back as lists
        self.assertTrue(same_record(stored, identity))
        stored["config"]["gains"][1][0] = 1.5
        self.assertFalse(same_record(stored, identity))

    def test_schedule_gains_drive_the_sampler(self):
        import torch
        from tests.test_key_value import conditioning, enable_split_key_value, sample, tiny_unet
        unet, cond = enable_split_key_value(tiny_unet()), conditioning()
        schedule = Schedule("k2", [[0, 0], [2, 1], [2, 1], [2, 1]])
        expected = sample(unet, cond, schedule, torch.tensor([[0., 0.], [2., 1.], [2., 1.], [2., 1.]]))
        self.assertTrue(torch.equal(expected, sample(unet, cond, schedule, schedule.gains)))


if __name__ == "__main__":
    unittest.main()
