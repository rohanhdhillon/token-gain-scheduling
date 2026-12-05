"""One denoising loop for all four baselines and per-step gain experiments."""
from dataclasses import dataclass
import inspect
import torch
from .attention import VALUES, split_key_value_enabled


@dataclass
class Trace:
    timesteps: list
    unet_calls: int
    nfe: int


def as_gains(gains, steps):
    """Return shape (steps,) for one shared gain per step or (steps, 2) for a
    (key, value) pair per step. Tensors pass through with their autograd graph."""
    if len(gains) != steps:
        raise ValueError(f"Expected {steps} gains, one per actual scheduler iteration")
    if not torch.is_tensor(gains):
        gains = torch.stack([torch.as_tensor(g, dtype=torch.float32) for g in gains])
    if gains.shape not in ((steps,), (steps, 2)):
        raise ValueError(f"Gains must have shape ({steps},), or ({steps}, 2) for separate key and value gains")
    return gains


def as_subject_gains(gains, steps):
    """Return shape (steps, subjects): one gain per subject, in prompt order, at every step."""
    if len(gains) != steps:
        raise ValueError(f"Expected {steps} rows of per-subject gains, one per actual scheduler iteration")
    if not torch.is_tensor(gains):
        rows = [row if isinstance(row, (list, tuple)) else (row,) for row in gains]
        gains = torch.tensor([[float(x) for x in row] for row in rows], dtype=torch.float32)
    if gains.ndim != 2 or gains.shape[0] != steps or gains.shape[1] < 1:
        raise ValueError(f"Per-subject gains must have shape ({steps}, subjects)")
    return gains


def denoise(unet, scheduler, initial_noise, conditioning, config, generator,
            gains=None, on_step=None, backprop_steps=None, per_subject=False):
    """Accepts unscaled standard-normal noise and preserves gradients to gains.

    Gains replace the binary delay. Shape (K,) applies one gain to the subject
    token's keys and values. Shape (K, 2) holds separate key and value gains and
    needs tgs.attention.enable_split_key_value(unet), which FastComposer applies.

    With per_subject, gains have shape (K, subjects) instead: each subject token takes
    its own shared gain at each step, in prompt order.

    A hook receives (zero_based_step, timestep, scaled_conditional_input, embedding)
    immediately before the U-Net call. Under separate gains the embedding is a
    (key_embedding, value_embedding) pair. It may retain these for offline H1/H2 probes.
    Pass a fresh scheduler per call. This function does not move model weights.
    """
    scheduler.set_timesteps(config.steps, device=initial_noise.device)
    ts = scheduler.timesteps
    if backprop_steps is not None and not 1 <= backprop_steps <= len(ts):
        raise ValueError("backprop_steps must be between 1 and the number of scheduler iterations")
    first_grad_step = len(ts) - (backprop_steps or len(ts))
    if gains is not None:
        # One host-to-device copy per sample rather than a blocking one per step.
        parse = as_subject_gains if per_subject else as_gains
        gains = parse(gains, len(ts)).to(initial_noise.device)
    elif per_subject:
        raise ValueError("per_subject needs gains")
    split = gains is not None and gains.ndim == 2 and not per_subject
    if split and hasattr(unet, "attn_processors") and not split_key_value_enabled(unet):
        raise ValueError("Separate key and value gains need tgs.attention.enable_split_key_value(unet)")
    cfg = config.cfg > 1
    if cfg and conditioning.negative is None:
        raise ValueError("CFG requires an unconditional embedding")
    latents = initial_noise * scheduler.init_noise_sigma
    kwargs = {}
    if "generator" in inspect.signature(scheduler.step).parameters:
        kwargs["generator"] = generator
    nfe = 0
    for i, timestep in enumerate(ts):
        # The fixed text-only prefix needs no graph. Later steps retain gradients
        # through the frozen U-Net and scheduler to the learnable gain scalars.
        with torch.set_grad_enabled(torch.is_grad_enabled() and i >= first_grad_step):
            latents = latents.detach() if i == first_grad_step and i else latents
            latents, used = _step(unet, scheduler, latents, conditioning, config,
                                  kwargs, timestep, i, gains, split, cfg, on_step, per_subject)
        nfe += used
    return latents, Trace(ts.detach().cpu().tolist(), len(ts), nfe)


def _step(unet, scheduler, latents, conditioning, config, kwargs, timestep, i,
          gains, split, cfg, on_step, per_subject=False):
    values = None
    if gains is None:
        cond = conditioning.text if i < config.delay else conditioning.identity
    elif split:
        cond, values = conditioning.at_gain(gains[i, 0]), conditioning.at_gain(gains[i, 1])
    elif per_subject:
        cond = conditioning.at_gains(gains[i])
    else:
        cond = conditioning.at_gain(gains[i])
    inputs = torch.cat([latents, latents]) if cfg else latents
    inputs = scheduler.scale_model_input(inputs, timestep)
    embeds = torch.cat([conditioning.negative, cond]) if cfg else cond
    extra = {}
    if split:
        extra["cross_attention_kwargs"] = {
            VALUES: torch.cat([conditioning.negative, values]) if cfg else values}
    if on_step is not None:
        on_step(i, timestep, inputs[-latents.shape[0]:], (cond, values) if split else cond)
    noise = unet(inputs, timestep, encoder_hidden_states=embeds, **extra).sample
    nfe = inputs.shape[0] // latents.shape[0]
    if cfg:
        unconditional, conditional = noise.chunk(2)
        noise = unconditional + config.cfg * (conditional - unconditional)
    latents = scheduler.step(noise, timestep, latents, **kwargs).prev_sample
    return latents, nfe
