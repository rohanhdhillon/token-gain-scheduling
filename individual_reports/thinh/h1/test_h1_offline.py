"""Offline tests (CPU, no model downloads):  python thinh/h1/test_h1_offline.py

1. affinity metrics are exact on synthetic affine / quadratic responses
2. LoRA merge handles kohya and dotted key formats (Linear + Conv)
3. LCM timestep conventions agree with the theory module
4. lcm_trajectory, driven by a fake U-Net that returns the IDEAL consistency function of the Gaussian
   model, reproduces Theorem R2 (identity shift = Delta * sum_k g_k c_k) -- an end-to-end check of the
   sampler code that H2 will reuse.
"""
from __future__ import annotations

import math
import os
import sys
import tempfile
from types import SimpleNamespace

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "theory"))
import gaussian_model as gm  # noqa: E402
import h1_metrics  # noqa: E402
import tgs_fastcomposer as tgs  # noqa: E402

GRID = [0, 0.25, 0.5, 1, 1.5, 2, 3, 5, 6]


def test_metrics_affine():
    torch.manual_seed(0)
    A, B, N = (torch.randn(4, 8, 8, dtype=torch.float64) for _ in range(3))
    eps = torch.stack([A + g * B for g in GRID])
    per_g, st = h1_metrics.affinity_metrics(eps, GRID, N)
    for r in per_g:
        assert abs(r["eff_gain"] - r["g"]) < 1e-9
        if r["g"]:
            assert r["rel_err_line"] < 1e-9 and abs(r["cos_to_delta"] - 1) < 1e-9
    assert all(abs(v - 1) < 1e-9 for k, v in st.items() if k.startswith("r2_fit"))
    assert st["curvature"] < 1e-9
    assert st["cfg5_err_vs_identity_term"] < 1e-9 and st["cfg5_err_vs_guidance"] < 1e-9


def test_metrics_quadratic():
    torch.manual_seed(1)
    A, B, C = (torch.randn(4, 8, 8, dtype=torch.float64) for _ in range(3))
    k = 0.05
    eps = torch.stack([A + g * B + k * g * g * C for g in GRID])
    per_g, st = h1_metrics.affinity_metrics(eps, GRID, torch.zeros_like(A))
    D = B + k * C  # eps(1) - eps(0)
    for r in per_g:
        g = r["g"]
        if g:
            expect = abs(k * (g * g - g)) * C.norm() / (abs(g) * D.norm())
            assert abs(r["rel_err_line"] - float(expect)) < 1e-6, (g, r["rel_err_line"], float(expect))
    assert abs(st["curvature"] - float(k * C.norm() / B.norm())) < 1e-6
    # R3: one-pass error at s equals the line residual at g = s
    r5 = next(r for r in per_g if r["g"] == 5)
    assert abs(st["cfg5_err_vs_identity_term"] - r5["rel_err_line"]) < 1e-9


class TinyUNet(torch.nn.Module):
    def __init__(self):
        super().__init__()
        blk = torch.nn.Module()
        blk.attn1 = torch.nn.Module()
        blk.attn1.to_q = torch.nn.Linear(6, 5, bias=False)
        blk.attn1.to_out = torch.nn.ModuleList([torch.nn.Linear(5, 6)])
        blk.proj_in = torch.nn.Conv2d(3, 4, 3, padding=1)
        self.down_blocks = torch.nn.ModuleList([blk])


def test_lora_merge():
    from safetensors.torch import save_file

    torch.manual_seed(2)
    r = 2
    dq, uq = torch.randn(r, 6), torch.randn(5, r)
    do, uo = torch.randn(r, 5), torch.randn(6, r)
    dc, uc = torch.randn(r, 3, 3, 3), torch.randn(4, r, 1, 1)
    formats = {
        "kohya": {
            "lora_unet_down_blocks_0_attn1_to_q.lora_down.weight": dq, "lora_unet_down_blocks_0_attn1_to_q.lora_up.weight": uq,
            "lora_unet_down_blocks_0_attn1_to_q.alpha": torch.tensor(4.0),
            "lora_unet_down_blocks_0_attn1_to_out_0.lora_down.weight": do, "lora_unet_down_blocks_0_attn1_to_out_0.lora_up.weight": uo,
            "lora_unet_down_blocks_0_attn1_to_out_0.alpha": torch.tensor(4.0),
            "lora_unet_down_blocks_0_proj_in.lora_down.weight": dc, "lora_unet_down_blocks_0_proj_in.lora_up.weight": uc,
            "lora_unet_down_blocks_0_proj_in.alpha": torch.tensor(4.0),
            "lora_te_text_model_whatever.lora_down.weight": torch.randn(2, 2),
        },
        "dotted": {
            "unet.down_blocks.0.attn1.to_q.lora.down.weight": dq, "unet.down_blocks.0.attn1.to_q.lora.up.weight": uq,
            "unet.down_blocks.0.attn1.processor.to_out_lora.down.weight": do,
            "unet.down_blocks.0.attn1.processor.to_out_lora.up.weight": uo,
            "unet.down_blocks.0.proj_in.lora_A.weight": dc, "unet.down_blocks.0.proj_in.lora_B.weight": uc,
        },
    }
    for name, sd in formats.items():
        net = TinyUNet()
        W0 = {k: v.clone() for k, v in net.state_dict().items()}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "l.safetensors")
            save_file({k: v.contiguous() for k, v in sd.items()}, path)
            info = tgs.merge_lora_into_unet(net, path, scale=1.0, verbose=False)
        s = 2.0 if name == "kohya" else 1.0  # alpha/r = 4/2, or 1 without alpha
        assert info["merged"] == 3, info
        W = net.state_dict()
        assert torch.allclose(W["down_blocks.0.attn1.to_q.weight"], W0["down_blocks.0.attn1.to_q.weight"] + s * uq @ dq, atol=1e-5)
        assert torch.allclose(W["down_blocks.0.attn1.to_out.0.weight"], W0["down_blocks.0.attn1.to_out.0.weight"] + s * uo @ do, atol=1e-5)
        conv_delta = (uc.flatten(1) @ dc.flatten(1)).view(4, 3, 3, 3)
        assert torch.allclose(W["down_blocks.0.proj_in.weight"], W0["down_blocks.0.proj_in.weight"] + s * conv_delta, atol=1e-5)
    # unmatched keys must fail loudly
    net = TinyUNet()
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "bad.safetensors")
        save_file({"lora_unet_mid_block_nope.lora_down.weight": dq, "lora_unet_mid_block_nope.lora_up.weight": uq}, path)
        try:
            tgs.merge_lora_into_unet(net, path, verbose=False)
            raise AssertionError("expected failure")
        except RuntimeError:
            pass


def test_lcm_timesteps():
    for conv in ("linspace", "skip"):
        for K in (2, 4, 8):
            assert tgs.lcm_timesteps(K, conv) == gm.lcm_timesteps(K, conv).tolist()
    assert tgs.lcm_timesteps(4, "linspace") == [999, 759, 499, 259]
    assert tgs.lcm_timesteps(4, "skip") == [999, 759, 519, 279]


def test_lcm_trajectory_reproduces_R2():
    w, mu_txt, delta = 0.3, 0.0, 1.0
    abar = torch.tensor(gm.ABAR, dtype=torch.float32)

    def fake_unet(x, t, encoder_hidden_states):
        # ideal consistency function f_t(x; mu) of the Gaussian model, expressed as an eps prediction
        mu = encoder_hidden_states[:, 0, 0].view(-1, 1, 1, 1).float()
        a, s = abar[t].sqrt(), (1 - abar[t]).sqrt()
        sig = (abar[t] * w + 1 - abar[t]).sqrt()
        f = mu + (math.sqrt(w) / sig) * (x.float() - a * mu)
        return SimpleNamespace(sample=(x.float() - a * f) / s)

    fc = SimpleNamespace(device=torch.device("cpu"), dtype=torch.float32,
                         pipe=SimpleNamespace(scheduler=SimpleNamespace(alphas_cumprod=abar),
                                              unet=SimpleNamespace(config=SimpleNamespace(in_channels=4))))
    e_txt = torch.zeros(1, 77, 768); e_txt[0, 0, 0] = mu_txt
    e_id = torch.zeros(1, 77, 768); e_id[0, 0, 0] = mu_txt + delta
    conds = {"e_txt": e_txt, "e_id": e_id}
    ts = tgs.lcm_timesteps(4)
    for gains in ([0, 1, 1, 1], [0, 2.5, 1, 0.5], [1, 1, 1, 1]):
        outs = [tgs.lcm_trajectory(fc, fake_unet, conds, seed, gains, ts)[0] for seed in range(8)]
        x0 = torch.cat(outs).flatten()  # 8 * 16384 independent features
        sim = float(x0.mean() - mu_txt) / delta
        th = gm.transfer(gains, ts, w)
        # note: c_skip(t) ~ 1e-7 for t >= 259, so LCM's boundary parameterisation is ~ the ideal map
        assert abs(sim - th) < 0.01, (gains, sim, th)
        assert abs(float(x0.var()) / w - 1) < 0.03, float(x0.var()) / w
        print(f"   R2 via lcm_trajectory: gains={gains} sim={sim:.4f} theory={th:.4f} Var/w={float(x0.var())/w:.3f}")


def test_kv_split_processor():
    try:
        from diffusers.models.attention_processor import Attention, AttnProcessor2_0
    except Exception:
        print("   (diffusers not installed: skipped)")
        return
    torch.manual_seed(3)
    attn = Attention(query_dim=32, cross_attention_dim=24, heads=4, dim_head=8).eval()
    h = torch.randn(2, 10, 32)
    ek, ev = torch.randn(2, 77, 24), torch.randn(2, 77, 24)
    ref_same = AttnProcessor2_0()(attn, h, ek)
    p = tgs.KVSplitProcessor()
    assert torch.allclose(p(attn, h, ek), ref_same, atol=1e-5)                      # 77 tokens: unchanged
    assert torch.allclose(p(attn, h, torch.cat([ek, ek], 1)), ref_same, atol=1e-5)  # same K and V source
    out = p(attn, h, torch.cat([ek, ev], 1))
    import torch.nn.functional as F
    q = attn.to_q(h).view(2, -1, 4, 8).transpose(1, 2)
    k = attn.to_k(ek).view(2, -1, 4, 8).transpose(1, 2)
    v = attn.to_v(ev).view(2, -1, 4, 8).transpose(1, 2)
    manual = attn.to_out[0](F.scaled_dot_product_attention(q, k, v).transpose(1, 2).reshape(2, -1, 32))
    assert torch.allclose(out, manual, atol=1e-5)
    e_txt, e_id = torch.zeros(1, 77, 4), torch.ones(1, 77, 4)
    kv = tgs.target_embeds(e_txt, e_id, [0.0, 0.5], "value")
    assert kv.shape == (2, 154, 4) and torch.all(kv[:, :77] == 1) and torch.allclose(kv[1, 77:], torch.full((77, 4), 0.5))


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print(f"ok  {t.__name__}")
    print(f"{len(tests)} tests passed")
