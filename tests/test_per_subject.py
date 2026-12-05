"""Per-subject gains: each subject token of a two-subject prompt follows its own schedule."""
import unittest

import torch

from tests.test_key_value import conditioning, sample, tiny_unet
from tgs.config import Schedule, preset
from tgs.run import read_schedules, record_config
from tgs.sampler import as_subject_gains, denoise


class PerSubjectGains(unittest.TestCase):
    def setUp(self):
        self.cond = conditioning()  # subjects at token positions 2 and 5

    def test_equal_gains_match_the_shared_gain_exactly(self):
        for g in (0.0, 0.3, 1.0, 1.4):
            self.assertTrue(torch.equal(self.cond.at_gains([g, g]), self.cond.at_gain(g)))

    def test_each_subject_token_takes_its_own_gain(self):
        mixed = self.cond.at_gains([0.0, 1.0])
        self.assertTrue(torch.equal(mixed[0, 2], self.cond.text[0, 2]))
        self.assertTrue(torch.equal(mixed[0, 5], self.cond.identity[0, 5]))
        half = self.cond.at_gains(torch.tensor([0.5, 0.25]))
        self.assertTrue(torch.equal(half[0, 2], self.cond.at_gain(0.5)[0, 2]))
        self.assertTrue(torch.equal(half[0, 5], self.cond.at_gain(0.25)[0, 5]))

    def test_one_subject_prompt_uses_the_first_gain(self):
        single = conditioning(positions=(3,))
        self.assertTrue(torch.equal(single.at_gains([0.5, 0.9]), single.at_gain(0.5)))
        with self.assertRaises(ValueError):
            self.cond.at_gains([0.5])

    def test_sampler_matches_shared_gains_when_subjects_agree(self):
        unet = tiny_unet()
        config = preset("c", steps=4)
        shared = [0.5, 1.0, 1.0, 1.0]
        noise = torch.randn(1, 4, 8, 8, generator=torch.Generator().manual_seed(0))
        from diffusers import LCMScheduler
        per, _ = denoise(unet, LCMScheduler(), noise, self.cond, config, torch.Generator().manual_seed(42),
                         [[g, g] for g in shared], per_subject=True)
        self.assertTrue(torch.equal(per, sample(unet, self.cond, config, shared)))
        apart, _ = denoise(unet, LCMScheduler(), noise, self.cond, config, torch.Generator().manual_seed(42),
                           [[0.5, 1.0], [1, 1], [1, 1], [1, 1]], per_subject=True)
        self.assertFalse(torch.equal(per, apart))

    def test_parsing_and_records(self):
        self.assertEqual(tuple(as_subject_gains([[0.5, 0.75], [1, 1]], 2).shape), (2, 2))
        self.assertEqual(tuple(as_subject_gains([0.5, 1.0], 2).shape), (2, 1))
        with self.assertRaises(ValueError):
            as_subject_gains([[0.5, 1]], 2)
        plain = Schedule("soft", (0.5, 1, 1, 1))
        self.assertNotIn("per_subject", record_config(plain))  # records match those written before
        slots = Schedule("slots", ([0.5, 0.75], [1, 1], [1, 1], [1, 1]), per_subject=True)
        self.assertTrue(record_config(slots)["per_subject"])
        self.assertEqual(slots.key, "tgs-lcm-k4-slots")

    def test_schedule_files_accept_per_subject(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s.json"
            path.write_text(json.dumps([{"name": "a", "gains": [[0.5, 0.75], [1, 1]], "per_subject": True},
                                        {"name": "b", "gains": [0.5, 1]}]))
            a, b = read_schedules(path)
        self.assertTrue(a.per_subject)
        self.assertFalse(b.per_subject)


if __name__ == "__main__":
    unittest.main()
