"""Step previews: the captured estimates end in the image, and the report follows each case's class."""
import json
from pathlib import Path
import tempfile
import unittest

import torch
from diffusers import LCMScheduler

from experiments.preview import capture_estimates, pick_pairs, summarize
from tests.test_key_value import conditioning, tiny_unet
from tgs.config import preset
from tgs.sampler import denoise


class Preview(unittest.TestCase):
    def test_one_estimate_per_step_and_the_last_is_the_image(self):
        scheduler = LCMScheduler()
        estimates = capture_estimates(scheduler)
        noise = torch.randn(1, 4, 8, 8, generator=torch.Generator().manual_seed(0))
        latents, trace = denoise(tiny_unet(), scheduler, noise, conditioning(), preset("c", steps=4),
                                 torch.Generator().manual_seed(42), [0.5, 1.0, 1.0, 1.0])
        self.assertEqual(len(estimates), 4)
        self.assertTrue(torch.equal(estimates[-1], latents))
        self.assertFalse(torch.equal(estimates[0], latents))

    def test_capture_does_not_change_the_sample(self):
        noise = torch.randn(1, 4, 8, 8, generator=torch.Generator().manual_seed(0))
        run = lambda s: denoise(tiny_unet(), s, noise, conditioning(), preset("c", steps=4),
                                torch.Generator().manual_seed(42), [0.5, 1.0, 1.0, 1.0])[0]
        plain = run(LCMScheduler())
        wrapped = LCMScheduler()
        capture_estimates(wrapped)
        self.assertTrue(torch.equal(plain, run(wrapped)))

    def test_pick_pairs_is_a_fixed_subset_of_two_person_cases(self):
        cases = [(dict(id=f"s{i}"), ["a"]) for i in range(5)] + [(dict(id=f"p{i}"), ["a", "b"]) for i in range(20)]
        a, b = pick_pairs(cases, 6), pick_pairs(cases, 6)
        self.assertEqual([c[0]["id"] for c in a], [c[0]["id"] for c in b])
        self.assertEqual(len(a), 6)
        self.assertTrue(all(len(c[1]) == 2 for c in a))
        self.assertEqual(len(pick_pairs(cases, None)), 20)

    def test_summary_follows_cases_through_the_steps(self):
        both = [[0.6, 0.1], [0.1, 0.6]]
        one = [[0.6, 0.1]]
        # Case x: two faces until step 2, then the second person is gone. Case y: both present throughout.
        plan = {"x": [both, both, one, one], "y": [both, both, both, both]}
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "references.json").write_text(json.dumps({"subjects": ["1", "2"]}))
            for s in range(1, 5):
                rows = [dict(case_id=k, seed=42, subjects=["1", "2"], safety_flag=False, step=s,
                             faces=[dict(sims=f) for f in v[s - 1]]) for k, v in plan.items()]
                (d / f"cfg@{s}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            summary = summarize(d)["cfg"]
        self.assertEqual(summary["n"], 2)
        self.assertEqual([round(s["both present"]) for s in summary["steps"]], [100, 100, 50, 50])
        self.assertEqual(summary["steps"][3]["one missing: other not drawn"], 50)
        self.assertEqual(summary["final_not_drawn"], 1)
        self.assertEqual(dict(summary["lost"]), {2: 1})
        # Identity is the weaker subject's similarity, 0 once a subject has no face: (0.6 + 0.6) / 2, then (0 + 0.6) / 2.
        self.assertAlmostEqual(summary["steps"][0]["identity"], 0.6)
        self.assertAlmostEqual(summary["steps"][3]["identity"], 0.3)


if __name__ == "__main__":
    unittest.main()
