"""Break batch-1 latency into stages for every configuration (GPU job).

Rohan's sweep records end-to-end latency per image. This script times the same
work in four synchronized stages on a spread of benchmark cases:

  encode   text encoder (+ empty prompt for CFG), CLIP image encoder, post-fusion
  denoise  every U-Net call and scheduler step
  decode   SD 1.5 VAE decoder
  safety   safety checker and conversion to PIL

LCM configurations are timed twice: with the LCM-LoRA unfused (as benchmarked)
and fused into the U-Net weights (the deployment setting with no adapter cost).
Fused runs come after all unfused runs so fusing cannot affect other timings.
"""
import argparse
import json
from pathlib import Path
import time

import torch
from PIL import Image

from tgs.config import matrix
from tgs.model import FastComposer
from tgs.run import read_cases


def pick(rows, n):
    if n <= 0 or not rows:
        return []
    step = len(rows) / min(n, len(rows))
    return [rows[int(i * step)] for i in range(min(n, len(rows)))]


def timed(device, fn):
    torch.cuda.synchronize(device)
    start = time.perf_counter()
    out = fn()
    torch.cuda.synchronize(device)
    return out, time.perf_counter() - start


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--singles", type=int, default=20)
    p.add_argument("--pairs", type=int, default=20)
    p.add_argument("--warmup", type=int, default=3)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    rows = read_cases(args.manifest)
    cases = (pick([r for r in rows if len(r[1]) == 1], args.singles)
             + pick([r for r in rows if len(r[1]) == 2], args.pairs))
    refs = {}
    for _, paths in cases:
        for path in paths:
            with Image.open(path) as im:
                refs[path] = im.convert("RGB")
    model = FastComposer()
    dev = model.device
    gpu = torch.cuda.get_device_name(dev)
    plan = [(c, "unfused" if c.scheduler == "lcm" else "none") for c in matrix()]
    plan += [(c, "fused") for c in matrix() if c.scheduler == "lcm"]
    fused = False
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with torch.inference_mode(), args.out.open("w") as f:
        for config, variant in plan:
            model.configure(config)  # loads/enables the adapter before any fusing
            if variant == "fused" and not fused:
                model.pipe.fuse_lora(components=["unet"], adapter_names=["lcm"])
                fused = True
            for i in range(args.warmup + len(cases)):
                item, paths = cases[i % len(cases)] if i >= args.warmup else cases[0]
                images = [refs[pth] for pth in paths]
                scheduler = model.configure(config)
                torch.cuda.reset_peak_memory_stats(dev)
                cond, t_enc = timed(dev, lambda: model.encode(item["prompt"], images, cfg=config.cfg > 1))
                (latents, trace), t_den = timed(dev, lambda: model.sample(cond, scheduler, config, args.seed))
                pixels, t_dec = timed(dev, lambda: model.decode(latents))

                def safety():
                    image, flagged = model.pipe.run_safety_checker(pixels, dev, model.dtype)
                    denorm = [True] if flagged is None else [not x for x in flagged]
                    return model.pipe.image_processor.postprocess(image, output_type="pil",
                                                                  do_denormalize=denorm)[0]
                _, t_safe = timed(dev, safety)
                if i < args.warmup:
                    continue
                total = t_enc + t_den + t_dec + t_safe
                f.write(json.dumps(dict(
                    config=config.key, lora=variant, case_id=item["id"], subjects=len(paths),
                    unet_calls=trace.unet_calls, nfe=trace.nfe, encode_s=t_enc, denoise_s=t_den,
                    decode_s=t_dec, safety_s=t_safe, total_s=total,
                    per_unet_call_s=t_den / trace.unet_calls,
                    peak_allocated_bytes=torch.cuda.max_memory_allocated(dev), gpu=gpu)) + "\n")
            f.flush()
            print(f"Profiled {config.key} ({variant})", flush=True)


if __name__ == "__main__":
    main()
