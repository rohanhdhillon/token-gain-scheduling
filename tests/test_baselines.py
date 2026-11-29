from types import SimpleNamespace
import unittest
from unittest.mock import Mock
import torch
from benchmark.prepare import cases
from tgs.conditioning import Conditioning, PostFusion, marked_ids, restore
from tgs.config import preset, matrix
from tgs.sampler import denoise


class Scheduler:
    init_noise_sigma = 1

    def set_timesteps(self, steps, device):
        self.timesteps = torch.arange(steps - 1, -1, -1, device=device)

    def scale_model_input(self, x, t):
        return x

    def step(self, noise, t, latents, generator=None):
        return SimpleNamespace(prev_sample=latents - noise)


class Baselines(unittest.TestCase):
    def setUp(self):
        self.cond = Conditioning(torch.tensor([[1.]]), torch.tensor([[4.]]), (0,),
                                 torch.tensor([[0.]]))

    def run_config(self, cfg, gains=None):
        batches = []
        def unet(inputs, t, encoder_hidden_states):
            batches.append(encoder_hidden_states.reshape(-1).tolist())
            return SimpleNamespace(sample=encoder_hidden_states)
        x, trace = denoise(unet, Scheduler(), torch.zeros(1,1), self.cond, cfg,
                           torch.Generator().manual_seed(42), gains)
        return x, trace, batches

    def test_original_delay(self):
        _, tr, batches = self.run_config(preset("a"))
        self.assertEqual(batches[:11], [[0., 1.]] * 11)
        self.assertEqual(batches[11:], [[0., 4.]] * 39)
        self.assertEqual(tr.nfe, 100)

    def test_guided_and_unguided(self):
        x, trace, batches = self.run_config(preset("c"))
        self.assertEqual((x.item(), trace.nfe, batches), (-13, 4, [[1],[4],[4],[4]]))
        x, trace, _ = self.run_config(preset("d"))
        self.assertEqual((x.item(), trace.nfe), (-19.5, 8))

    def test_gradients(self):
        gains = torch.tensor([0., 2., 1., 1.], requires_grad=True)
        x, _, _ = self.run_config(preset("c"), gains)
        x.sum().backward()
        self.assertTrue(torch.equal(gains.grad, torch.full((4,), -3.)))

    def test_marker_order_and_rejections(self):
        tok = Mock(model_max_length=8, bos_token_id=10, eos_token_id=11, pad_token_id=11)
        tok.encode.return_value = [2, 7, 3, 2, 7]
        self.assertEqual(marked_ids(tok,"x",7,2), ([10,2,3,2,11,11,11,11],[1,3]))
        for seq in ([7,2], [2,7,7], [2]*9+[7]):
            tok.encode.return_value=seq
            with self.assertRaises(ValueError):
                marked_ids(tok,"x",7,seq.count(7))

    def test_fusion_and_strict_loading(self):
        fusion = PostFusion(4)
        t = torch.randn(1,7,4)
        f = fusion(t,torch.randn(2,4),[1,4])
        self.assertTrue(torch.equal(t[:,[0,2,3,5,6]], f[:,[0,2,3,5,6]]))
        self.assertFalse(torch.equal(t[:,[1,4]], f[:,[1,4]]))
        state = {"postfuse_module."+k:v for k,v in fusion.state_dict().items()}
        restore(PostFusion(4),state,"postfuse_module.")
        with self.assertRaises(RuntimeError):
            restore(PostFusion(4),{},"postfuse_module.")

    def test_manifest_and_grid(self):
        rows = list(cases())
        self.assertEqual(len({r['id'] for r in rows}),2655)
        self.assertEqual(sum(len(r['subjects'])==1 for r in rows),450)
        self.assertEqual(len({tuple(r['subjects']) for r in rows if len(r['subjects'])==2}),105)
        self.assertTrue(all(r['prompt'].count("<|image|>")==len(r['references']) for r in rows))
        self.assertEqual(len({c.key for c in matrix()}),13)


if __name__ == "__main__":
    unittest.main()
