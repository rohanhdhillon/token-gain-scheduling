"""Separate key and value gains (TGS-2K) on small randomly initialized diffusers modules."""
from types import SimpleNamespace
import unittest
import torch
from diffusers import LCMScheduler, UNet2DConditionModel
from diffusers.models.attention_processor import Attention
from tgs.attention import VALUES, SplitKeyValueProcessor, enable_split_key_value, split_key_value_enabled
from tgs.conditioning import Conditioning
from tgs.config import preset
from tgs.sampler import denoise


def tiny_unet():
    torch.manual_seed(0)
    unet = UNet2DConditionModel(
        sample_size=8, block_out_channels=(32, 64), layers_per_block=1, norm_num_groups=32,
        down_block_types=("CrossAttnDownBlock2D", "DownBlock2D"),
        up_block_types=("UpBlock2D", "CrossAttnUpBlock2D"),
        cross_attention_dim=32, attention_head_dim=8)
    return unet.eval().requires_grad_(False)


def conditioning(positions=(2, 5), tokens=8, dim=32, dtype=torch.float32):
    """Text context plus an identity context that differs only at the subject tokens."""
    g = torch.Generator().manual_seed(1)
    text = torch.randn(1, tokens, dim, generator=g, dtype=dtype)
    identity = text.clone()
    identity[0, list(positions)] = torch.randn(len(positions), dim, generator=g, dtype=dtype)
    negative = torch.randn(1, tokens, dim, generator=g, dtype=dtype)
    return Conditioning(text, identity, tuple(positions), negative)


def sample(unet, cond, config, gains):
    noise = torch.randn(1, 4, 8, 8, generator=torch.Generator().manual_seed(0))
    latents, _ = denoise(unet, LCMScheduler(), noise, cond, config,
                         torch.Generator().manual_seed(42), gains)
    return latents


class KeyValueGains(unittest.TestCase):
    def setUp(self):
        self.x = torch.randn(1, 4, 8, 8, generator=torch.Generator().manual_seed(3))
        self.e = conditioning().identity

    def test_wrapping_is_exact_and_idempotent(self):
        unet = tiny_unet()
        before = unet(self.x, 500, encoder_hidden_states=self.e).sample
        enable_split_key_value(enable_split_key_value(unet))
        after = unet(self.x, 500, encoder_hidden_states=self.e).sample
        self.assertTrue(torch.equal(before, after))
        processors = unet.attn_processors.values()
        self.assertTrue(all(isinstance(p, SplitKeyValueProcessor)
                            and not isinstance(p.base, SplitKeyValueProcessor) for p in processors))

    def test_equal_contexts_match_shared_path_without_warnings(self):
        unet = tiny_unet()
        with self.assertLogs("diffusers", "WARNING"):  # unwrapped layers ignore value contexts
            unet(self.x, 500, encoder_hidden_states=self.e, cross_attention_kwargs={VALUES: self.e})
        enable_split_key_value(unet)
        with self.assertNoLogs("diffusers", "WARNING"):
            split = unet(self.x, 500, encoder_hidden_states=self.e,
                         cross_attention_kwargs={VALUES: self.e}).sample
        shared = unet(self.x, 500, encoder_hidden_states=self.e).sample
        self.assertTrue(torch.equal(split, shared))

    def test_equal_pairs_reproduce_shared_gains_with_and_without_cfg(self):
        unet = enable_split_key_value(tiny_unet())
        cond = conditioning()
        shared = torch.tensor([0., 2., 1.5, 1.])
        for config in (preset("c"), preset("d")):
            reference = sample(unet, cond, config, shared)
            self.assertTrue(torch.equal(reference, sample(unet, cond, config, torch.stack([shared, shared], 1))))
            values_at_one = torch.stack([shared, torch.ones(4)], 1)
            self.assertFalse(torch.allclose(reference, sample(unet, cond, config, values_at_one)))

    def test_delay_written_as_gains_reproduces_baselines_exactly(self):
        unet = enable_split_key_value(tiny_unet())
        cond = conditioning()
        for config in (preset("c"), preset("d")):
            baseline = sample(unet, cond, config, None)
            delay = torch.tensor([0.] * config.delay + [1.] * (config.steps - config.delay))
            self.assertTrue(torch.equal(baseline, sample(unet, cond, config, delay)))
            self.assertTrue(torch.equal(baseline, sample(unet, cond, config, torch.stack([delay, delay], 1))))

    def test_sampler_sends_first_column_to_keys_and_second_to_values(self):
        cond = conditioning()
        gains = torch.tensor([[0., 1.], [2., .5], [1., 3.], [1.5, 1.]])
        for config in (preset("c"), preset("d")):
            calls = []

            def unet(inputs, t, encoder_hidden_states, cross_attention_kwargs):
                calls.append((encoder_hidden_states, cross_attention_kwargs[VALUES]))
                return SimpleNamespace(sample=torch.zeros_like(inputs))

            denoise(unet, LCMScheduler(), torch.zeros(1, 4, 8, 8), cond, config,
                    torch.Generator().manual_seed(0), gains)
            for (keys, values), (key_gain, value_gain) in zip(calls, gains):
                expected_keys, expected_values = cond.at_gain(key_gain), cond.at_gain(value_gain)
                if config.cfg > 1:  # the unconditional branch never sees a gained token
                    expected_keys = torch.cat([cond.negative, expected_keys])
                    expected_values = torch.cat([cond.negative, expected_values])
                self.assertTrue(torch.equal(keys, expected_keys))
                self.assertTrue(torch.equal(values, expected_values))
            self.assertEqual(len(calls), 4)

    def test_value_gain_is_affine_within_one_layer(self):
        torch.manual_seed(0)
        attn = Attention(query_dim=16, cross_attention_dim=8, heads=2, dim_head=8).double()
        attn.set_processor(SplitKeyValueProcessor(attn.processor))
        cond = conditioning(positions=(2,), tokens=6, dim=8, dtype=torch.float64)
        x = torch.randn(1, 10, 16, dtype=torch.float64)

        def out(key_gain, value_gain):
            return attn(x, encoder_hidden_states=cond.at_gain(key_gain),
                        value_hidden_states=cond.at_gain(value_gain))

        curvature_in_value = out(1., 0.) - 2 * out(1., 1.) + out(1., 2.)
        curvature_in_key = out(0., 1.) - 2 * out(1., 1.) + out(2., 1.)
        self.assertLess(curvature_in_value.abs().max().item(), 1e-12)
        self.assertGreater(curvature_in_key.abs().max().item(), 1e-4)

    def test_gradients_reach_key_and_value_gains(self):
        unet = enable_split_key_value(tiny_unet())
        gains = torch.tensor([[0., 0.], [2., 1.], [1., 1.], [1., 1.]], requires_grad=True)
        sample(unet, conditioning(), preset("c"), gains).square().mean().backward()
        self.assertTrue(torch.isfinite(gains.grad).all())
        self.assertTrue((gains.grad.abs().sum(0) > 0).all())
        self.assertFalse(torch.equal(gains.grad[:, 0], gains.grad[:, 1]))

    def test_rejects_bad_gains_and_unprepared_unets(self):
        unet, cond = enable_split_key_value(tiny_unet()), conditioning()
        for gains in (torch.ones(4, 3), torch.ones(5), [[1., 1.]] * 3, [1., [1., 1.], 1., 1.]):
            with self.assertRaises((ValueError, RuntimeError)):
                sample(unet, cond, preset("c"), gains)
        with self.assertRaisesRegex(ValueError, "enable_split_key_value"):
            sample(tiny_unet(), cond, preset("c"), torch.ones(4, 2))

    def test_lora_loaded_after_wrapping_keeps_routing(self):
        from peft import LoraConfig
        unet = enable_split_key_value(tiny_unet())
        plain = unet(self.x, 500, encoder_hidden_states=self.e).sample
        unet.add_adapter(LoraConfig(r=4, lora_alpha=4, init_lora_weights=False,
                                    target_modules=["to_q", "to_k", "to_v", "to_out.0"]))
        self.assertTrue(split_key_value_enabled(unet))
        shared = unet(self.x, 500, encoder_hidden_states=self.e).sample
        split = unet(self.x, 500, encoder_hidden_states=self.e, cross_attention_kwargs={VALUES: self.e}).sample
        self.assertFalse(torch.allclose(plain, shared))
        self.assertTrue(torch.equal(shared, split))


if __name__ == "__main__":
    unittest.main()
