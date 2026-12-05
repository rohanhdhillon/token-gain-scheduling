"""Per-case noise: each case gets its own starting latent, the same one for every configuration."""
import unittest

import torch

from tgs.run import noise_seed


class Noise(unittest.TestCase):
    def test_shared_noise_keeps_the_seed(self):
        self.assertEqual(noise_seed(42, "000001-p00"), 42)
        self.assertEqual(noise_seed(42, "000001-000612-p03", "shared"), 42)

    def test_per_case_noise_differs_by_case_and_seed_and_is_stable(self):
        a = noise_seed(42, "000001-p00", "per-case")
        self.assertEqual(a, noise_seed(42, "000001-p00", "per-case"))
        self.assertNotEqual(a, noise_seed(42, "000001-p01", "per-case"))
        self.assertNotEqual(a, noise_seed(43, "000001-p00", "per-case"))
        self.assertTrue(0 <= a < 2 ** 63)
        latents = [torch.randn(4, generator=torch.Generator().manual_seed(noise_seed(42, c, "per-case")))
                   for c in ("000001-p00", "000001-p01")]
        self.assertFalse(torch.equal(*latents))

    def test_unknown_mode_is_an_error(self):
        with self.assertRaises(ValueError):
            noise_seed(42, "x", "fresh")


if __name__ == "__main__":
    unittest.main()
