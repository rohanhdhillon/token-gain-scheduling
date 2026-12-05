"""Inference-only port of FastComposer's reference encoder and post-fusion MLP."""
from dataclasses import dataclass
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

MARKER = "<|image|>"


class MLP(nn.Module):
    def __init__(self, input_dim, dim, residual):
        super().__init__()
        self.layernorm = nn.LayerNorm(input_dim)
        self.fc1 = nn.Linear(input_dim, dim)
        self.fc2 = nn.Linear(dim, dim)
        self.residual = residual

    def forward(self, x):
        h = self.fc2(F.gelu(self.fc1(self.layernorm(x))))
        return h + x if self.residual else h


class PostFusion(nn.Module):
    """Names and shapes match the published checkpoint's postfuse_module."""
    def __init__(self, dim):
        super().__init__()
        self.mlp1 = MLP(2 * dim, dim, False)
        self.mlp2 = MLP(dim, dim, True)
        self.layer_norm = nn.LayerNorm(dim)

    def forward(self, text, images, positions):
        subject = text[0, positions]
        hidden = self.mlp1(torch.cat((subject, images.to(subject)), dim=-1)) + subject
        fused = text.clone()
        fused[0, positions] = self.layer_norm(self.mlp2(hidden))
        return fused


def reference_pixels(image, size):
    # Match upstream's symmetric floor padding (including odd width differences)
    # and round the resized uint8 pixels before CLIP normalization.
    pixels = torch.from_numpy(np.array(image.convert("RGB"))).permute(2, 0, 1)
    _, h, w = pixels.shape
    dx, dy = max(0, h - w) // 2, max(0, w - h) // 2
    pixels = F.pad(pixels, (dx, dx, dy, dy)).unsqueeze(0).float()
    pixels = F.interpolate(pixels, size=(size, size), mode="bilinear",
                           align_corners=False, antialias=True).round().div(255)
    mean = pixels.new_tensor([0.48145466, 0.4578275, 0.40821073]).view(3, 1, 1)
    std = pixels.new_tensor([0.26862954, 0.26130258, 0.27577711]).view(3, 1, 1)
    return (pixels[0] - mean) / std


def marked_ids(tokenizer, marked, marker_id, nrefs):
    """Remove sentinel IDs before CLIP, recording the preceding noun's last BPE."""
    tokens = tokenizer.encode(marked, add_special_tokens=False, truncation=False)
    clean, positions = [], []
    for token in tokens:
        if token == marker_id:
            pos = len(clean) - 1
            if pos < 0 or positions and positions[-1] == pos + 1:
                raise ValueError("Each marker must follow a distinct subject token")
            positions.append(pos + 1)  # +1 for CLIP's BOS
        else:
            clean.append(token)
    if len(positions) != nrefs or not 1 <= nrefs <= 2:
        raise ValueError("Supply one or two references in the order of the subject markers")
    max_len = tokenizer.model_max_length
    if len(clean) + 2 > max_len:
        raise ValueError(f"Prompt exceeds CLIP's {max_len}-token capacity")
    ids = [tokenizer.bos_token_id, *clean, tokenizer.eos_token_id]
    ids.extend([tokenizer.pad_token_id] * (max_len - len(ids)))
    return ids, positions


@dataclass
class Conditioning:
    text: torch.Tensor
    identity: torch.Tensor
    positions: tuple
    negative: torch.Tensor | None = None

    def at_gain(self, gain):
        """0 is the plain word, 1 is the fused token bit for bit, above 1 extrapolates.

        lerp is exact at both ends, unlike text + gain * (identity - text). It runs
        in at least float32 so fp16 models keep the gain's precision.
        """
        work = torch.promote_types(self.text.dtype, torch.float32)
        if torch.is_tensor(gain):
            gain = gain.to(self.text.device, work)
        return torch.lerp(self.text.to(work), self.identity.to(work), gain).to(self.text.dtype)

    def at_gains(self, gains):
        """One gain per subject, in prompt order: each subject token takes its own gain.

        A one-subject prompt uses the first gain. Other tokens are the same in both
        embeddings, so their weight (1) does not matter.
        """
        if len(gains) < len(self.positions):
            raise ValueError(f"Expected at least {len(self.positions)} per-subject gains, got {len(gains)}")
        work = torch.promote_types(self.text.dtype, torch.float32)
        weight = torch.ones(self.text.shape[:-1] + (1,), dtype=work, device=self.text.device)
        for position, gain in zip(self.positions, gains):
            weight[..., position, :] = gain.to(self.text.device, work) if torch.is_tensor(gain) else gain
        return torch.lerp(self.text.to(work), self.identity.to(work), weight).to(self.text.dtype)


def restore(module, checkpoint, prefix):
    """Strict component loading, ignoring only regenerated CLIP position IDs."""
    state = {k[len(prefix):]: v for k, v in checkpoint.items() if k.startswith(prefix)}
    expected = module.state_dict()
    for key in tuple(state):
        if key.endswith(".position_ids") and key not in expected:
            del state[key]
    module.load_state_dict(state, strict=True)
