"""Thin wrapper around the ORIGINAL FastComposer repo (external/fastcomposer, diffusers 0.16.1)
exposing what H1/H2 need:

  * load_fastcomposer(...)              -> FC pipeline exactly as fastcomposer/inference.py builds it
  * encode_conditions(...)              -> e_null, e_txt, e_id for (prompt, subject)
  * gain_embeds(e_txt, e_id, g)         -> e(g) = e_txt + g (e_id - e_txt)       (TGS conditioning)
  * fastcomposer_trajectory(...)        -> original sampler (PNDM 50, CFG 5, delayed conditioning),
                                           recording the (x_t, t) states fed to the U-Net
  * lcm_trajectory(...)                 -> K-step LCM sampler with per-step token gains (needs LCM-LoRA)
  * merge_lora_into_unet(...)           -> merges an LCM-LoRA .safetensors into a U-Net (no peft needed)

Nothing in the FastComposer repo is modified; we import it from --fc_repo.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import torch

IMAGE_TOKEN = "<|image|>"
SD15_DEFAULT = "stable-diffusion-v1-5/stable-diffusion-v1-5"  # runwayml/... was removed from the HF hub


def add_fc_repo_to_path(fc_repo: str) -> None:
    fc_repo = str(Path(fc_repo).resolve())
    if fc_repo not in sys.path:
        sys.path.insert(0, fc_repo)
    # fastcomposer/model.py calls torch.cuda.is_bf16_supported() at import time, which raises on
    # machines without CUDA (Apple MPS / CPU). The value is unused by our code paths.
    if not torch.cuda.is_available():
        torch.cuda.is_bf16_supported = lambda *a, **k: False


def resolve_device(device: str = "auto") -> str:
    if device != "auto":
        return device
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


# -----------------------------------------------------------------------------
# Loading (mirrors fastcomposer/inference.py)
# -----------------------------------------------------------------------------

@dataclass
class FC:
    pipe: object
    tokenizer: object
    object_transforms: object
    args: object
    device: torch.device
    dtype: torch.dtype


def load_fastcomposer(
    fc_repo: str,
    finetuned_model_path: str,
    pretrained: str = SD15_DEFAULT,
    device: str = "cuda",
    dtype: torch.dtype = torch.float32,
    object_resolution: int = 224,
    max_num_objects: int = 2,
) -> FC:
    add_fc_repo_to_path(fc_repo)
    from diffusers import StableDiffusionPipeline
    from transformers import CLIPTokenizer
    from fastcomposer.model import FastComposerModel
    from fastcomposer.transforms import get_object_transforms
    from fastcomposer.utils import parse_args

    args = parse_args(default=True)
    args.pretrained_model_name_or_path = pretrained
    args.finetuned_model_path = finetuned_model_path
    args.image_encoder_type = "clip"
    args.image_encoder_name_or_path = "openai/clip-vit-large-patch14"
    args.num_image_tokens = 1
    args.max_num_objects = max_num_objects
    args.object_resolution = object_resolution
    args.no_object_augmentation = True  # deterministic reference preprocessing

    # Memory-frugal version of fastcomposer/inference.py (Colab has ~12.7 GB of CPU RAM):
    # build the FC model, load its checkpoint memory-mapped, move it to the GPU, and only then build the
    # pipeline AROUND its modules, so SD1.5's U-Net/text encoder/VAE are not loaded a second time and the
    # unused safety checker is never loaded. Same weights and modules as inference.py.
    import gc

    model = FastComposerModel.from_pretrained(args)
    ckpt = Path(finetuned_model_path)
    if ckpt.is_dir():
        ckpt = ckpt / "pytorch_model.bin"
    try:
        state = torch.load(ckpt, map_location="cpu", mmap=True)
    except Exception:  # old (non-zip) checkpoint format or older torch: plain load
        state = torch.load(ckpt, map_location="cpu")
    model.load_state_dict(state)
    del state
    gc.collect()
    model = model.to(device=device, dtype=dtype)
    gc.collect()

    pipe = StableDiffusionPipeline.from_pretrained(
        pretrained, unet=model.unet, text_encoder=model.text_encoder, vae=model.vae,
        safety_checker=None, requires_safety_checker=False, torch_dtype=dtype)
    pipe.image_encoder = model.image_encoder
    pipe.postfuse_module = model.postfuse_module
    del model
    gc.collect()
    pipe = pipe.to(device)
    pipe.set_progress_bar_config(disable=True)
    for m in (pipe.unet, pipe.text_encoder, pipe.image_encoder, pipe.postfuse_module, pipe.vae):
        m.eval()
        m.requires_grad_(False)

    tokenizer = CLIPTokenizer.from_pretrained(pretrained, subfolder="tokenizer")
    return FC(pipe, tokenizer, get_object_transforms(args), args, torch.device(device), dtype)


# -----------------------------------------------------------------------------
# Conditioning
# -----------------------------------------------------------------------------

@torch.no_grad()
def encode_conditions(fc: FC, prompt: str, reference_folder: str, subject_ids: Sequence[str]) -> Dict[str, torch.Tensor]:
    """prompt contains IMAGE_TOKEN after each subject word, e.g. 'a man <|image|> riding a horse'.
    Returns e_null, e_txt, e_id ([1, 77, 768]) and the subject-token mask ([1, 77]).
    Follows fastcomposer/inference.py exactly (same text encoder for e_txt and e_id)."""
    from fastcomposer.data import DemoDataset

    pipe, dev = fc.pipe, fc.device
    ds = DemoDataset(
        test_caption=prompt,
        test_reference_folder=reference_folder,
        tokenizer=fc.tokenizer,
        object_transforms=fc.object_transforms,
        device=dev,
        max_num_objects=fc.args.max_num_objects,
    )
    ds.set_image_ids(list(subject_ids))
    batch = ds.get_data()

    input_ids = batch["input_ids"].to(dev)
    image_token_mask = batch["image_token_mask"].to(dev)
    object_pixel_values = batch["object_pixel_values"].unsqueeze(0).to(device=dev, dtype=fc.dtype)
    num_objects = batch["num_objects"].unsqueeze(0).to(dev)

    object_embeds = pipe.image_encoder(object_pixel_values)
    hs = pipe.text_encoder(input_ids, image_token_mask, object_embeds, num_objects)[0]
    e_id = pipe.postfuse_module(hs.clone(), object_embeds, image_token_mask, num_objects)

    prompt_text_only = prompt.replace(IMAGE_TOKEN, "")
    e_txt = pipe._encode_prompt(prompt_text_only, dev, 1, do_classifier_free_guidance=False)
    e_null = pipe._encode_prompt("", dev, 1, do_classifier_free_guidance=False)

    # Sanity: e_txt and e_id must differ ONLY at the subject token(s); otherwise the gain
    # interpolation would also move other tokens.
    off = (~image_token_mask[0]).nonzero().squeeze(-1)
    max_off = (e_id[0, off] - e_txt[0, off]).abs().max().item()
    on_norm = (e_id[0][image_token_mask[0]] - e_txt[0][image_token_mask[0]]).norm(dim=-1)
    return {
        "e_null": e_null.to(fc.dtype),
        "e_txt": e_txt.to(fc.dtype),
        "e_id": e_id.to(fc.dtype),
        "subject_mask": image_token_mask,
        "max_offtoken_diff": max_off,
        "subject_token_delta_norm": on_norm.tolist(),
    }


def gain_embeds(e_txt: torch.Tensor, e_id: torch.Tensor, g) -> torch.Tensor:
    """e(g) = e_txt + g (e_id - e_txt). g: float or 1-D tensor/list -> batch of embeddings."""
    if isinstance(g, (int, float)):
        return e_txt + g * (e_id - e_txt)
    g = torch.as_tensor(g, dtype=e_txt.dtype, device=e_txt.device).view(-1, 1, 1)
    return e_txt + g * (e_id - e_txt)


# -----------------------------------------------------------------------------
# Separate key / value gains in cross-attention (diagnostic for H1, basis of TGS-2K)
# -----------------------------------------------------------------------------

class KVSplitProcessor:
    """Cross-attention processor identical to diffusers' AttnProcessor2_0, except that when the
    conditioning has 2x77 tokens, keys come from the first 77 and values from the last 77.
    With ordinary 77-token conditioning the output is unchanged."""

    def __call__(self, attn, hidden_states, encoder_hidden_states=None, attention_mask=None):
        import torch.nn.functional as F
        assert attention_mask is None
        if encoder_hidden_states is None:
            enc_k = enc_v = hidden_states
        elif encoder_hidden_states.shape[1] == 154:
            enc_k, enc_v = encoder_hidden_states[:, :77], encoder_hidden_states[:, 77:]
        else:
            enc_k = enc_v = encoder_hidden_states
        if attn.norm_cross and encoder_hidden_states is not None:
            enc_k, enc_v = attn.norm_encoder_hidden_states(enc_k), attn.norm_encoder_hidden_states(enc_v)
        B = hidden_states.shape[0]
        inner = hidden_states.shape[-1] if encoder_hidden_states is None else attn.to_q.out_features
        query, key, value = attn.to_q(hidden_states), attn.to_k(enc_k), attn.to_v(enc_v)
        hd = query.shape[-1] // attn.heads
        q, k, v = (t.view(B, -1, attn.heads, hd).transpose(1, 2) for t in (query, key, value))
        out = F.scaled_dot_product_attention(q, k, v, dropout_p=0.0, is_causal=False)
        out = out.transpose(1, 2).reshape(B, -1, attn.heads * hd).to(query.dtype)
        return attn.to_out[1](attn.to_out[0](out))


def install_kv_split(unet) -> int:
    n = 0
    for name, m in unet.named_modules():
        if name.endswith("attn2") and hasattr(m, "set_processor"):
            m.set_processor(KVSplitProcessor())
            n += 1
    return n


def target_embeds(e_txt: torch.Tensor, e_id: torch.Tensor, g, target: str = "both") -> torch.Tensor:
    """Conditioning for a gain applied to both K and V ('both', 77 tokens), only the keys ('key'), or only
    the values ('value'); the other side is held at FastComposer's token (g = 1). 'key'/'value' return
    154-token conditioning for KVSplitProcessor."""
    eg = gain_embeds(e_txt, e_id, g)
    if target == "both":
        return eg
    e1 = e_id.expand_as(eg)
    return torch.cat([eg, e1], 1) if target == "key" else torch.cat([e1, eg], 1)


# -----------------------------------------------------------------------------
# U-Net evaluation
# -----------------------------------------------------------------------------

@torch.no_grad()
def unet_eps(unet, x: torch.Tensor, t, cond: torch.Tensor, chunk: int = 16) -> torch.Tensor:
    """eps_theta(x, t, cond_b) for every conditioning in the batch `cond` [B,77,768].
    x is [1,4,h,w] (broadcast) or [B,4,h,w]. Returns float32 [B,4,h,w]."""
    B = cond.shape[0]
    outs = []
    for i in range(0, B, chunk):
        c = cond[i:i + chunk]
        xi = x.expand(c.shape[0], *x.shape[1:]) if x.shape[0] == 1 else x[i:i + chunk]
        outs.append(unet(xi, t, encoder_hidden_states=c).sample.float())
    return torch.cat(outs)


# -----------------------------------------------------------------------------
# Samplers
# -----------------------------------------------------------------------------

@dataclass
class State:
    traj: str        # "fc" or "lcm"
    it: int          # sampler iteration index
    t: int           # timestep fed to the U-Net
    phase: str       # "text" or "identity"
    x: torch.Tensor  # latent fed to the U-Net (after scale_model_input), [1,4,64,64]


def initial_latents(fc: FC, seed: int, height: int = 512, width: int = 512) -> torch.Tensor:
    """Noise is drawn on the CPU so a seed gives identical latents on CUDA, MPS and CPU."""
    gen = torch.Generator(device="cpu").manual_seed(seed)
    shape = (1, fc.pipe.unet.config.in_channels, height // 8, width // 8)
    return torch.randn(shape, generator=gen, dtype=torch.float32).to(device=fc.device, dtype=fc.dtype)


@torch.no_grad()
def fastcomposer_trajectory(
    fc: FC,
    conds: Dict[str, torch.Tensor],
    seed: int,
    num_inference_steps: int = 50,
    guidance_scale: float = 5.0,
    start_merge_step: int = 10,
    record_iters: Optional[Sequence[int]] = None,
):
    """Re-implementation of fastcomposer.pipeline.stable_diffusion_call_with_references_delayed_conditioning
    (same scheduler, same CFG, same `i <= start_merge_step` switch) that also records states.
    Returns (final_latents, [State])."""
    pipe = fc.pipe
    sched = pipe.scheduler
    sched.set_timesteps(num_inference_steps, device=fc.device)
    latents = initial_latents(fc, seed) * sched.init_noise_sigma
    e_null, e_txt, e_id = conds["e_null"], conds["e_txt"], conds["e_id"]
    record = set(record_iters) if record_iters is not None else None
    states: List[State] = []
    for i, t in enumerate(sched.timesteps):
        x_in = sched.scale_model_input(latents, t)
        text_phase = i <= start_merge_step
        if record is None or i in record:
            states.append(State("fc", i, int(t), "text" if text_phase else "identity", x_in.clone()))
        cond = torch.cat([e_null, e_txt if text_phase else e_id])
        eps_u, eps_c = pipe.unet(torch.cat([x_in] * 2), t, encoder_hidden_states=cond).sample.chunk(2)
        eps = eps_u + guidance_scale * (eps_c - eps_u)
        latents = sched.step(eps, t, latents).prev_sample
    return latents, states


def lcm_timesteps(K: int, convention: str = "linspace", original_steps: int = 50, T: int = 1000) -> List[int]:
    """Same as thinh/theory/gaussian_model.lcm_timesteps (kept dependency-free here)."""
    k = T // original_steps
    origin = [(i + 1) * k - 1 for i in range(original_steps)]
    if convention == "skip":
        skip = len(origin) // K
        return origin[::-skip][:K]
    rev = origin[::-1]
    return [rev[int(math.floor(j * len(origin) / K))] for j in range(K)]


def lcm_boundary(t: int, sigma_data: float = 0.5, timestep_scaling: float = 10.0):
    st = t * timestep_scaling
    c_skip = sigma_data ** 2 / (st ** 2 + sigma_data ** 2)
    c_out = st / (st ** 2 + sigma_data ** 2) ** 0.5
    return c_skip, c_out


@torch.no_grad()
def lcm_denoise(unet, x: torch.Tensor, t: int, cond: torch.Tensor, abar: torch.Tensor, dtype, chunk: int = 8):
    """One LCM consistency evaluation (diffusers LCMScheduler, eps-prediction): x [B,...] float32,
    cond [B,77,768] -> denoised x0 [B,...] float32. Affine in eps for fixed x."""
    eps = unet_eps(unet, x.to(dtype), t, cond.to(dtype), chunk=chunk)
    a, s = abar[t].sqrt(), (1 - abar[t]).sqrt()
    x0_pred = (x - s * eps) / a
    c_skip, c_out = lcm_boundary(int(t))
    return c_out * x0_pred + c_skip * x


@torch.no_grad()
def lcm_sample_batch(
    fc: FC,
    unet_lcm,
    conds: Dict[str, torch.Tensor],
    seed: int,
    gains: torch.Tensor,
    timesteps: Sequence[int],
    chunk: int = 8,
    return_steps: bool = False,
):
    """K-step LCM sampling for S gain schedules at once (gains: [S,K]), one U-Net pass per step, no CFG.
    All rows share the SAME initial noise and the SAME re-noising noise (common random numbers), so
    differences between rows are caused by the gains only -- this is what makes H2's finite
    differences noise-free. Row s with seed `seed` is bit-identical to lcm_trajectory(seed, gains[s]).
    Returns (x0 [S,...], states [K x [S,...]] or None, x0_hat per step [K x [S,...]] or None)."""
    gains = torch.as_tensor(gains, dtype=torch.float32)
    if gains.dim() == 1:
        gains = gains[None]
    S, K = gains.shape
    assert K == len(timesteps)
    abar = fc.pipe.scheduler.alphas_cumprod.to(fc.device, torch.float32)
    x = initial_latents(fc, seed).float().expand(S, -1, -1, -1).clone()
    gen = torch.Generator(device="cpu").manual_seed(seed + 10_000)  # CPU: device-independent noise
    states, x0s = ([], []) if return_steps else (None, None)
    denoised = None
    for k, t in enumerate(timesteps):
        cond = gain_embeds(conds["e_txt"].float(), conds["e_id"].float(), gains[:, k].to(fc.device))
        if return_steps:
            states.append(x.clone())
        denoised = lcm_denoise(unet_lcm, x, int(t), cond, abar, fc.dtype, chunk)
        if return_steps:
            x0s.append(denoised)
        if k + 1 < K:
            tn = timesteps[k + 1]
            noise = torch.randn((1,) + tuple(x.shape[1:]), generator=gen).to(fc.device)
            x = abar[tn].sqrt() * denoised + (1 - abar[tn]).sqrt() * noise
    return denoised, states, x0s


@torch.no_grad()
def lcm_trajectory(
    fc: FC,
    unet_lcm,
    conds: Dict[str, torch.Tensor],
    seed: int,
    gains: Sequence[float],
    timesteps: Sequence[int],
):
    """Single K-step LCM trajectory with token gains g_k (see lcm_sample_batch).
    Returns (final x0 latents [1,...], [State], [x0_hat per step])."""
    x0, xs, x0s = lcm_sample_batch(fc, unet_lcm, conds, seed, torch.tensor([list(gains)]), timesteps,
                                   return_steps=True)
    states = [State("lcm", k, int(t), "text" if float(gains[k]) == 0 else "identity", xs[k].to(fc.dtype))
              for k, t in enumerate(timesteps)]
    return x0, states, x0s


@torch.no_grad()
def decode(fc: FC, latents: torch.Tensor, chunk: int = 4):
    out = []
    for i in range(0, latents.shape[0], chunk):
        img = fc.pipe.decode_latents(latents[i:i + chunk].to(fc.dtype))
        out += fc.pipe.numpy_to_pil(img)
    return out


# -----------------------------------------------------------------------------
# LCM-LoRA merge (diffusers 0.16 cannot load it; merge weights by hand)
# -----------------------------------------------------------------------------

_PREFIXES = ("base_model.model.", "unet.", "lora_unet_")
_SUFFIXES = {
    ".lora_down.weight": "down", ".lora_up.weight": "up",
    ".lora.down.weight": "down", ".lora.up.weight": "up",
    ".lora_A.weight": "down", ".lora_B.weight": "up",
    ".alpha": "alpha",
    # old diffusers attn-processor format ('...attn1.processor.to_q_lora.down.weight'); keep these last
    ".down.weight": "down", ".up.weight": "up",
}


def _split_lora_key(key: str):
    if key.startswith("lora_te") or key.startswith("text_encoder"):
        return None, None
    for p in _PREFIXES:
        if key.startswith(p):
            key = key[len(p):]
    for suf, kind in _SUFFIXES.items():
        if key.endswith(suf):
            base = key[: -len(suf)]
            # old diffusers attn-processor format: attn1.processor.to_q_lora -> attn1.to_q
            base = base.replace(".processor.to_out_lora", ".to_out.0").replace(".processor.to_", ".to_")
            base = base.replace("_lora", "") if base.endswith("_lora") else base
            return base, kind
    return None, None


@torch.no_grad()
def merge_lora_into_unet(unet, lora_path: str, scale: float = 1.0, verbose: bool = True) -> Dict[str, int]:
    """W <- W + scale * (alpha/r) * up @ down for every LoRA pair. Handles kohya
    ('lora_unet_down_blocks_0_..._to_q.lora_down.weight'), diffusers/peft dotted names.
    Raises if any U-Net LoRA tensor cannot be matched to a module."""
    from safetensors.torch import load_file

    sd = load_file(lora_path) if lora_path.endswith(".safetensors") else torch.load(lora_path, map_location="cpu")
    by_flat = {name.replace(".", "_"): mod for name, mod in unet.named_modules()}
    groups: Dict[str, Dict[str, torch.Tensor]] = {}
    skipped = 0
    for k, v in sd.items():
        base, kind = _split_lora_key(k)
        if base is None:
            skipped += 1
            continue
        groups.setdefault(base.replace(".", "_"), {})[kind] = v
    unmatched, merged, no_alpha = [], 0, 0
    for flat, parts in groups.items():
        mod = by_flat.get(flat)
        if mod is None or not hasattr(mod, "weight") or "up" not in parts or "down" not in parts:
            unmatched.append(flat)
            continue
        W = mod.weight
        up, down = parts["up"].float(), parts["down"].float()
        r = down.shape[0]
        if "alpha" in parts:
            s = float(parts["alpha"]) / r
        else:
            s, no_alpha = 1.0, no_alpha + 1
        # Linear: [out,r]@[r,in]. Conv kxk: up [out,r,1,1], down [r,in,k,k] -> [out, in*k*k]. Same formula.
        delta = (up.flatten(1) @ down.flatten(1)).view(W.shape)
        W.add_((scale * s * delta).to(device=W.device, dtype=W.dtype))
        merged += 1
    if unmatched:
        raise RuntimeError(f"{len(unmatched)} LoRA groups did not match U-Net modules, e.g. {unmatched[:5]}")
    info = {"merged": merged, "skipped_non_unet": skipped, "groups_without_alpha": no_alpha}
    if verbose:
        print(f"[lora] {info}" + ("  (no alpha stored: used alpha/r = 1; override with --lora_scale)" if no_alpha else ""))
    return info
