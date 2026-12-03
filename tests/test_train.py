"""CPU checks for gain training through the actual TGS denoising loop."""
from types import SimpleNamespace
import tempfile
from pathlib import Path
import unittest

import torch
from torch import nn

from tgs.conditioning import Conditioning
from tgs.config import preset
from tgs.sampler import denoise
from tgs.train import GainTrainer, TrainCase, TrainableGains


class TinyScheduler:
    init_noise_sigma = 1.

    def set_timesteps(self, steps, device):
        self.timesteps = torch.arange(steps - 1, -1, -1, device=device)

    def scale_model_input(self, latents, timestep):
        return latents

    def step(self, noise, timestep, latents):
        return SimpleNamespace(prev_sample=latents - .1 * noise)


class TinyModel:
    device = torch.device("cpu")

    def __init__(self):
        self.unet = nn.Linear(3, 3, bias=False).eval().requires_grad_(False)
        self.unet.weight.data.copy_(torch.eye(3))

    def configure(self, config):
        return TinyScheduler()

    def sample(self, cond, scheduler, config, seed, size=512, gains=None, backprop_steps=None):
        def unet(latents, timestep, encoder_hidden_states):
            return SimpleNamespace(sample=self.unet(encoder_hidden_states[:, 1, :]))
        return denoise(unet, scheduler, torch.tensor([[.1, .1, .3]]), cond, config,
                       torch.Generator().manual_seed(seed), gains, backprop_steps=backprop_steps)

    def decode(self, latents):
        return latents


class Train(unittest.TestCase):
    def test_gains_update_through_repository_sampler(self):
        model = TinyModel()
        text = torch.zeros(1, 2, 3)
        identity = text.clone()
        identity[:, 1] = torch.tensor([.8, .2, 0.])
        cond = Conditioning(text, identity, (1,))
        target = torch.tensor([[-1., 0., 0.]])
        gains = TrainableGains()
        trainer = GainTrainer(model, gains, nn.Identity(), nn.Identity(),
                              clip_weight=.25, learning_rate=.05, backprop_steps=4)
        case = TrainCase(cond, target, target, 42)
        before = model.unet.weight.detach().clone()
        losses = [trainer.step(case)["loss"] for _ in range(20)]
        self.assertLess(losses[-1], losses[0])
        self.assertNotEqual(gains()[0].item(), 0.)
        self.assertGreater(gains.learned.grad.abs().min().item(), 0.)
        self.assertTrue(torch.equal(before, model.unet.weight.detach()))
        self.assertTrue(all(p.grad is None for p in model.unet.parameters()))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "learned.json"
            gains.export(path)
            self.assertIn('"name": "learned"', path.read_text())

    def test_rejects_truncating_trainable_step(self):
        with self.assertRaises(ValueError):
            GainTrainer(TinyModel(), TrainableGains(), nn.Identity(), nn.Identity(), backprop_steps=2)

    def test_default_sampler_preserves_binary_delay(self):
        model = TinyModel()
        text = torch.zeros(1, 2, 3)
        identity = text.clone()
        identity[:, 1] = torch.tensor([1., 0., 0.])
        cond = Conditioning(text, identity, (1,))
        config = preset("c", steps=4)
        original, _ = model.sample(cond, model.configure(config), config, 42)
        gained, _ = model.sample(cond, model.configure(config), config, 42,
                                 gains=torch.tensor([0., 1., 1., 1.]))
        self.assertTrue(torch.equal(original, gained))


if __name__ == "__main__":
    unittest.main()
