"""Count multiply-accumulates (MACs) per generated image for every configuration.

Each network is built from the released configuration with random weights; MAC
counts depend only on shapes. Counting uses torch.utils.flop_counter, which
covers matrix multiplications, convolutions and attention (MACs = FLOPs / 2).
Normalization, activations and other elementwise operations are excluded, as is
conventional. Attention runs through explicit matmuls so every product is seen.

The LCM-LoRA adapter is attached unfused, as in the benchmark (tgs/model.py), so
its low-rank branches add MACs to every LCM U-Net call. Fusing the adapter into
the weights would remove that overhead; the `unet` entry is the fused cost.

Usage: python -m evaluation.macs --out evaluation/macs.json
"""
import argparse
import json
from pathlib import Path

import torch
from torch.utils.flop_counter import FlopCounterMode

from tgs.config import matrix
from tgs.model import BASE, CLIP, LCM


def count(fn):
    with torch.no_grad(), FlopCounterMode(display=False) as counter:
        fn()
    return counter.get_total_flops() // 2


def component_macs(size=512):
    from diffusers import AutoencoderKL, StableDiffusionPipeline, UNet2DConditionModel
    from diffusers.models.attention_processor import AttnProcessor
    from diffusers.pipelines.stable_diffusion.safety_checker import StableDiffusionSafetyChecker
    from transformers import CLIPTextConfig, CLIPTextModel, CLIPVisionConfig, CLIPVisionModelWithProjection
    from tgs.conditioning import PostFusion

    torch.manual_seed(0)
    latent = size // 8
    out = {}

    text_cfg = CLIPTextConfig.from_pretrained(BASE, subfolder="text_encoder")
    text_cfg._attn_implementation = "eager"
    text = CLIPTextModel(text_cfg).eval()
    out["text_encoder"] = count(lambda: text(torch.zeros(1, 77, dtype=torch.long)))

    vis_cfg = CLIPVisionConfig.from_pretrained(CLIP)
    vis_cfg.projection_dim = text_cfg.hidden_size
    vis_cfg._attn_implementation = "eager"
    vision = CLIPVisionModelWithProjection(vis_cfg).eval()
    out["image_encoder_per_reference"] = count(lambda: vision(pixel_values=torch.zeros(1, 3, 224, 224)))
    fusion = PostFusion(vis_cfg.projection_dim).eval()
    t = torch.zeros(1, 77, text_cfg.hidden_size)
    out["postfusion_per_reference"] = count(lambda: fusion(t, torch.zeros(1, vis_cfg.projection_dim), [1]))

    unet = UNet2DConditionModel.from_config(UNet2DConditionModel.load_config(BASE, subfolder="unet")).eval()
    unet.set_attn_processor(AttnProcessor())
    x = torch.zeros(1, unet.config.in_channels, latent, latent)
    ctx = torch.zeros(1, 77, text_cfg.hidden_size)
    call = lambda: unet(x, 999, encoder_hidden_states=ctx)
    out["unet"] = count(call)
    state, alphas = StableDiffusionPipeline.lora_state_dict(LCM, weight_name="pytorch_lora_weights.safetensors")
    StableDiffusionPipeline.load_lora_into_unet(state, alphas, unet=unet, adapter_name="lcm")
    unet.set_attn_processor(AttnProcessor())
    out["unet_lcm_lora_unfused"] = count(call)
    out["lcm_lora_parameters"] = sum(p.numel() for n, p in unet.named_parameters() if "lora_" in n)
    del unet

    vae = AutoencoderKL.from_config(AutoencoderKL.load_config(BASE, subfolder="vae")).eval()
    vae.set_attn_processor(AttnProcessor())
    out["vae_decoder"] = count(lambda: vae.decode(torch.zeros(1, 4, latent, latent)))
    del vae

    sc_cfg = StableDiffusionSafetyChecker.config_class.from_pretrained(BASE, subfolder="safety_checker")
    sc_cfg.vision_config._attn_implementation = "eager"
    checker = StableDiffusionSafetyChecker(sc_cfg).eval()
    out["safety_checker"] = count(lambda: checker(clip_input=torch.zeros(1, 3, 224, 224),
                                                  images=torch.zeros(1, 3, size, size)))
    return out


def per_image(c, config, subjects):
    """MACs for one image, mirroring tgs/run.py and tgs/sampler.py."""
    cfg = config.cfg > 1
    unet_calls = config.steps + (1 if config.scheduler == "pndm" else 0)  # PNDM repeats one timestep
    nfe = unet_calls * (2 if cfg else 1)
    per_eval = c["unet_lcm_lora_unfused"] if config.scheduler == "lcm" else c["unet"]
    parts = dict(
        text=c["text_encoder"] * (2 if cfg else 1),
        reference=(c["image_encoder_per_reference"] + c["postfusion_per_reference"]) * subjects,
        unet=per_eval * nfe,
        vae=c["vae_decoder"],
        safety=c["safety_checker"],
    )
    return dict(config=config.key, subjects=subjects, unet_calls=unet_calls, nfe=nfe,
                unet_fused_lora=c["unet"] * nfe, total=sum(parts.values()), **parts)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", type=Path, default=Path("evaluation/macs.json"))
    p.add_argument("--size", type=int, default=512)
    args = p.parse_args()
    c = component_macs(args.size)
    rows = [per_image(c, config, s) for config in matrix() for s in (1, 2)]
    args.out.write_text(json.dumps(dict(size=args.size, components=c, per_image=rows), indent=2) + "\n")
    g = lambda v: f"{v / 1e9:,.1f}"
    print("Component GMACs:", {k: (g(v) if k != "lcm_lora_parameters" else v) for k, v in c.items()})
    for r in rows:
        if r["subjects"] == 1:
            print(f"{r['config']:<26} NFE {r['nfe']:>3}  U-Net {g(r['unet']):>10}  total {g(r['total']):>10} GMACs")


if __name__ == "__main__":
    main()
