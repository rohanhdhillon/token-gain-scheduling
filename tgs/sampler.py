"""One denoising loop for all four baselines and per-step gain experiments."""
from dataclasses import dataclass
import inspect
import torch


@dataclass
class Trace:
    timesteps: list
    unet_calls: int
    nfe: int


def denoise(unet, scheduler, initial_noise, conditioning, config, generator,
            gains=None, on_step=None):
    """Accepts unscaled standard-normal noise and preserves gradients to gains.

    A hook receives (zero_based_step, timestep, scaled_conditional_input, embedding)
    immediately before the U-Net call. It may retain these for offline H1/H2 probes.
    Pass a fresh scheduler per call. This function does not move model weights.
    """
    scheduler.set_timesteps(config.steps, device=initial_noise.device)
    ts = scheduler.timesteps
    if gains is not None and len(gains) != len(ts):
        raise ValueError(f"Expected {len(ts)} gains, one per actual scheduler iteration")
    cfg = config.cfg > 1
    if cfg and conditioning.negative is None:
        raise ValueError("CFG requires an unconditional embedding")
    latents = initial_noise * scheduler.init_noise_sigma
    kwargs = {}
    if "generator" in inspect.signature(scheduler.step).parameters:
        kwargs["generator"] = generator
    nfe = 0
    for i, timestep in enumerate(ts):
        cond = (conditioning.at_gain(gains[i]) if gains is not None else
                conditioning.text if i < config.delay else conditioning.identity)
        inputs = torch.cat([latents, latents]) if cfg else latents
        inputs = scheduler.scale_model_input(inputs, timestep)
        embeds = torch.cat([conditioning.negative, cond]) if cfg else cond
        if on_step is not None:
            on_step(i, timestep, inputs[-latents.shape[0]:], cond)
        noise = unet(inputs, timestep, encoder_hidden_states=embeds).sample
        nfe += inputs.shape[0] // latents.shape[0]
        if cfg:
            unconditional, conditional = noise.chunk(2)
            noise = unconditional + config.cfg * (conditional - unconditional)
        latents = scheduler.step(noise, timestep, latents, **kwargs).prev_sample
    return latents, Trace(ts.detach().cpu().tolist(), len(ts), nfe)
