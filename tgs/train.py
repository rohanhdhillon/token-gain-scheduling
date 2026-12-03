"""Learn TGS-K gains through FastComposer's frozen LCM-LoRA sampler.

The caller supplies differentiable ArcFace and CLIP image encoders. Their
reference-face and prompt-text targets are precomputed outside this module.
No model checkpoint is downloaded or changed by the trainer.
"""
from dataclasses import dataclass
import json
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

from .config import Schedule, preset


class TrainableGains(nn.Module):
    """K scalar gains, optionally with a fixed text-only prefix."""

    def __init__(self, initial=(0., 1., 1., 1.), fixed_prefix=0):
        super().__init__()
        initial = torch.as_tensor(initial, dtype=torch.float32)
        if initial.ndim != 1 or len(initial) < 2 or not 0 <= fixed_prefix < len(initial):
            raise ValueError("initial must be a vector of at least two gains")
        if not torch.isfinite(initial).all():
            raise ValueError("Initial gains must be finite")
        if fixed_prefix and not torch.equal(initial[:fixed_prefix], torch.zeros_like(initial[:fixed_prefix])):
            raise ValueError("Fixed prefix gains must be zero")
        self.register_buffer("prefix", initial[:fixed_prefix].clone())
        self.learned = nn.Parameter(initial[fixed_prefix:].clone())

    @property
    def steps(self):
        return len(self.prefix) + len(self.learned)

    def forward(self):
        return torch.cat((self.prefix, self.learned))

    def export(self, path, name="learned"):
        """Write a schedule accepted by ``python -m tgs.run --method tgs``."""
        schedule = Schedule(name, self().detach().cpu().tolist())
        Path(path).write_text(json.dumps([{"name": schedule.name, "gains": schedule.gains}], indent=2) + "\n")


@dataclass
class TrainCase:
    conditioning: object                 # FastComposer.encode(..., cfg=False)
    reference_face_features: torch.Tensor  # ArcFace(reference face), detached
    prompt_text_features: torch.Tensor     # CLIP text(prompt without markers), detached
    seed: int


class GainTrainer:
    """Optimize only the gains using identity and prompt cosine losses."""

    def __init__(self, model, gains, arcface_image_encoder, clip_image_encoder,
                 clip_weight=1., learning_rate=1e-2, backprop_steps=None, size=512):
        if clip_weight < 0 or learning_rate <= 0:
            raise ValueError("CLIP weight must be nonnegative and learning rate positive")
        if backprop_steps is not None and (
            not 1 <= backprop_steps <= gains.steps
            or gains.steps - backprop_steps > len(gains.prefix)
        ):
            raise ValueError("Truncation would exclude a learnable gain")
        self.model = model
        self.gains = gains.to(model.device)
        self.arcface_image_encoder = arcface_image_encoder.to(model.device).eval().requires_grad_(False)
        self.clip_image_encoder = clip_image_encoder.to(model.device).eval().requires_grad_(False)
        self.clip_weight = clip_weight
        self.backprop_steps = backprop_steps
        self.size = size
        self.config = preset("c", steps=gains.steps)
        self.optimizer = torch.optim.Adam([self.gains.learned], lr=learning_rate)

    def step(self, case):
        self.optimizer.zero_grad(set_to_none=True)
        scheduler = self.model.configure(self.config)  # fresh scheduler each sample
        latents, trace = self.model.sample(
            case.conditioning, scheduler, self.config, case.seed, self.size,
            gains=self.gains(), backprop_steps=self.backprop_steps,
        )
        if trace.nfe != self.gains.steps:
            raise RuntimeError("Expected one U-Net evaluation per gain")
        image = self.model.decode(latents)
        face = self.arcface_image_encoder(image).float()
        clip = self.clip_image_encoder(image).float()
        identity = (1 - F.cosine_similarity(face, case.reference_face_features.to(face).detach(), dim=-1)).mean()
        alignment = (1 - F.cosine_similarity(clip, case.prompt_text_features.to(clip).detach(), dim=-1)).mean()
        loss = identity + self.clip_weight * alignment
        if not torch.isfinite(loss):
            raise FloatingPointError("Nonfinite TGS loss")
        loss.backward()
        gradient = self.gains.learned.grad
        if gradient is None or not torch.isfinite(gradient).all():
            raise RuntimeError("Missing or nonfinite gain gradient")
        norm = gradient.norm().item()
        self.optimizer.step()
        return {"loss": loss.detach().item(), "identity": identity.detach().item(),
                "alignment": alignment.detach().item(), "gain_grad_norm": norm,
                "gains": self.gains().detach().cpu().tolist()}

    def save(self, path):
        torch.save({"gains": self.gains.state_dict(), "optimizer": self.optimizer.state_dict()}, path)

    def load(self, path):
        state = torch.load(path, map_location=self.model.device, weights_only=True)
        self.gains.load_state_dict(state["gains"])
        self.optimizer.load_state_dict(state["optimizer"])
