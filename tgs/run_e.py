"""Generate TGS (method e) and H3 configurations with the same records as tgs.run.

Configurations come from a JSON list; each entry:
  {"name": "e-lcm-k4-r2",            # output folder; the first "-" field is the family in evaluation.analyze
   "scheduler": "lcm"|"tcd"|"ddim"|"pndm"|"dpmpp",
   "steps": 4, "cfg": 1.0, "delay": 1,
   "gains": [0, 1.21, 1, 1]           # optional: (K,) shared or (K, 2) [key, value] gains; replaces delay
   "step_kwargs": {"eta": 0.0}}       # optional: passed to scheduler.step (TCD gamma / DDIM eta)

LCM-family schedulers (lcm, tcd) use the LCM-LoRA adapter; the others use the plain FastComposer U-Net.
Records match tgs.run so evaluation.score and evaluation.analyze work unchanged.

  python -m tgs.run_e --manifest $TGS_WORK/data/full.jsonl --configs configs.json --out runs_e \
      --shard 0 --shards 4 [--only NAME ...] [--subjects 000001,...] [--exclude-subjects ...]
"""
import argparse
import importlib.metadata
import inspect
import json
import os
from hashlib import sha256
from pathlib import Path
import time

import torch
from PIL import Image

from .attention import VALUES, split_key_value_enabled
from .conditioning import MARKER
from .config import preset
from .model import BASE, CLIP, LCM, FastComposer
from .run import read_cases, save_record
from .sampler import Trace, as_gains

LORA_SCHEDULERS = ("lcm", "tcd")


def make_scheduler(model, spec):
    from diffusers import (DDIMScheduler, DPMSolverMultistepScheduler, LCMScheduler, PNDMScheduler,
                           TCDScheduler)
    # Toggle the LCM adapter through the baseline presets (c = adapter on, a = adapter off).
    model.configure(preset("c") if spec["scheduler"] in LORA_SCHEDULERS else preset("a"))
    cfg = model.scheduler_config
    return {
        "lcm": lambda: LCMScheduler.from_config(cfg),
        "tcd": lambda: TCDScheduler.from_config(cfg),
        "ddim": lambda: DDIMScheduler.from_config(cfg),
        "pndm": lambda: PNDMScheduler.from_config(cfg),
        "dpmpp": lambda: DPMSolverMultistepScheduler.from_config(cfg, algorithm_type="dpmsolver++", solver_order=2),
    }[spec["scheduler"]]()


def denoise(unet, scheduler, initial_noise, conditioning, spec, generator, gains=None):
    """tgs.sampler.denoise plus scheduler.step keyword arguments (eta / gamma)."""
    scheduler.set_timesteps(spec["steps"], device=initial_noise.device)
    ts = scheduler.timesteps
    if gains is not None:
        gains = as_gains(gains, len(ts))
    split = gains is not None and gains.ndim == 2
    if split and not split_key_value_enabled(unet):
        raise ValueError("separate key/value gains need enable_split_key_value")
    cfg = spec["cfg"] > 1
    latents = initial_noise * scheduler.init_noise_sigma
    params = inspect.signature(scheduler.step).parameters
    kwargs = {"generator": generator} if "generator" in params else {}
    for k, v in spec.get("step_kwargs", {}).items():
        if k not in params:
            raise ValueError(f"{type(scheduler).__name__}.step has no argument {k}")
        kwargs[k] = v
    nfe = 0
    for i, t in enumerate(ts):
        values = None
        if gains is None:
            cond = conditioning.text if i < spec["delay"] else conditioning.identity
        elif split:
            cond, values = conditioning.at_gain(gains[i, 0]), conditioning.at_gain(gains[i, 1])
        else:
            cond = conditioning.at_gain(gains[i])
        inputs = torch.cat([latents, latents]) if cfg else latents
        inputs = scheduler.scale_model_input(inputs, t)
        embeds = torch.cat([conditioning.negative, cond]) if cfg else cond
        extra = {}
        if split:
            extra["cross_attention_kwargs"] = {VALUES: torch.cat([conditioning.negative, values]) if cfg else values}
        noise = unet(inputs, t, encoder_hidden_states=embeds, **extra).sample
        nfe += inputs.shape[0] // latents.shape[0]
        if cfg:
            u, c = noise.chunk(2)
            noise = u + spec["cfg"] * (c - u)
        latents = scheduler.step(noise, t, latents, **kwargs).prev_sample
    return latents, Trace(ts.detach().cpu().tolist(), len(ts), nfe)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--configs", required=True, type=Path)
    p.add_argument("--only", nargs="*", help="run only these configuration names")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--subjects", help="keep cases whose subjects are ALL in this comma list")
    p.add_argument("--exclude-subjects", help="drop cases that contain ANY of these subjects")
    p.add_argument("--seed", type=int, nargs="+", default=[42])
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    p.add_argument("--size", type=int, default=512)
    p.add_argument("--warmup", type=int, default=1)
    args = p.parse_args()

    specs = json.loads(args.configs.read_text())
    if args.only:
        specs = [s for s in specs if s["name"] in args.only]
    rows = read_cases(args.manifest)
    if args.subjects:
        keep = set(args.subjects.split(","))
        rows = [r for r in rows if set(r[0]["subjects"]) <= keep]
    if args.exclude_subjects:
        drop = set(args.exclude_subjects.split(","))
        rows = [r for r in rows if not set(r[0]["subjects"]) & drop]
    rows = rows[args.shard::args.shards]
    if not rows or not specs:
        return
    model = FastComposer("cuda", torch.float16, BASE, None, CLIP, LCM)
    versions = {k: importlib.metadata.version(k) for k in ("torch", "diffusers", "transformers", "peft")}
    gpu = torch.cuda.get_device_name(model.device)
    hashes = {}
    with torch.inference_mode():
        for spec in specs:
            gains = None
            if spec.get("gains") is not None:
                gains = torch.tensor(spec["gains"], dtype=torch.float32, device=model.device)
            warm = args.warmup
            for item, paths in rows:
                refs = []
                for path in paths:
                    hashes.setdefault(path, sha256(path.read_bytes()).hexdigest())
                    with Image.open(path) as im:
                        refs.append(im.convert("RGB"))
                for seed in args.seed:
                    folder = args.out / spec["name"] / item["id"] / str(seed)
                    if (folder / "result.json").exists() and (folder / "image.png").exists():
                        old = json.loads((folder / "result.json").read_text())
                        if old.get("spec") != spec:
                            raise ValueError(f"{folder} was generated with a different spec")
                        continue
                    for _ in range(warm + 1):
                        scheduler = make_scheduler(model, spec)
                        torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
                        start = time.perf_counter()
                        cond = model.encode(item["prompt"], refs, cfg=spec["cfg"] > 1)
                        noise_gen = torch.Generator(device="cpu").manual_seed(seed)
                        shape = (1, model.pipe.unet.config.in_channels, args.size // 8, args.size // 8)
                        initial = torch.randn(shape, generator=noise_gen, dtype=torch.float32).to(model.device, model.dtype)
                        latents, trace = denoise(model.pipe.unet, scheduler, initial, cond, spec, noise_gen, gains)
                        image, flagged = model.image(latents)
                        torch.cuda.synchronize()
                        elapsed = time.perf_counter() - start
                    warm = 0
                    record = dict(case=item, reference_sha256=[hashes[p] for p in paths], seed=seed, spec=spec,
                                  size=args.size, gpu=gpu, versions=versions, dtype="torch.float16",
                                  timesteps=trace.timesteps, unet_calls=trace.unet_calls, nfe=trace.nfe,
                                  prompt_text=" ".join(item["prompt"].replace(MARKER, "").split()),
                                  scheduler=type(scheduler).__name__, elapsed_s=elapsed,
                                  peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                                  subject_positions=cond.positions, safety_flag=flagged, image="image.png")
                    save_record(folder, image, record)
            print(f"Finished {spec['name']}, shard {args.shard}/{args.shards}, {len(rows)} cases", flush=True)


if __name__ == "__main__":
    main()
