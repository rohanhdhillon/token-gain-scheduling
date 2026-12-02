"""Real-model check of separate key and value gains (TGS-2K), plus a gain-grid figure.

Runs on one GPU with the released FastComposer weights and the 4-step LCM sampler.
For each case it checks, bit for bit on the GPU:
  * the binary delay written as gains (0 for the text-only steps, then 1)
    reproduces baseline (c), both as shared gains and as equal key/value pairs;
  * equal key and value columns reproduce a non-trivial shared schedule.
It then renders a key-gain x value-gain grid (gains applied after the text-only
step) and times baseline (c), TGS-K and TGS-2K at equal steps, with the LCM-LoRA
unfused (as the baselines were benchmarked) and fused.

Usage: python -m experiments.kv_grid --manifest $TGS_WORK/data/full.jsonl --out <dir>
"""
import argparse
from dataclasses import asdict
import importlib.metadata
import json
import os
from pathlib import Path
import statistics
import time

import torch
from PIL import Image, ImageDraw, ImageFont

from tgs.config import preset
from tgs.model import FastComposer
from tgs.run import read_cases

CASES = ("000001-p00", "000001-000612-p08")
KEY_GAINS = (0.0, 1.0, 2.0, 3.0)
VALUE_GAINS = (0.0, 0.5, 1.0, 1.5, 2.0)
SHARED = (0.0, 2.0, 1.5, 1.0)  # an arbitrary non-trivial 4-step schedule
TILE = 256


def after_delay(config, key, value):
    """Text-only during the delay steps, then constant key and value gains."""
    gains = torch.zeros(config.steps, 2)
    gains[config.delay:, 0] = key
    gains[config.delay:, 1] = value
    return gains


def exact(a, b):
    return dict(equal=torch.equal(a, b), max_abs_diff=float((a.float() - b.float()).abs().max()))


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def compose(tiles, references, title):
    """Rows are key gains, columns value gains; references sit in the header."""
    left, top, pad = 150, 210, 6
    width = left + len(VALUE_GAINS) * (TILE + pad)
    height = top + len(KEY_GAINS) * (TILE + pad)
    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, pad), title, fill="black", font=font(20))
    x = pad
    for ref in references:
        thumb = ref.copy()
        thumb.thumbnail((140, 140))
        canvas.paste(thumb, (x, 36))
        x += thumb.width + pad
    draw.text((x + 8, 96), "reference" + ("s" if len(references) > 1 else ""), fill="gray", font=font(16))
    for j, value in enumerate(VALUE_GAINS):
        draw.text((left + j * (TILE + pad) + 70, top - 28), f"value gain {value:g}", fill="black", font=font(18))
    for i, key in enumerate(KEY_GAINS):
        y = top + i * (TILE + pad)
        draw.text((pad, y + TILE // 2 - 10), f"key gain {key:g}", fill="black", font=font(18))
        for j, value in enumerate(VALUE_GAINS):
            image, flagged = tiles[(key, value)]
            canvas.paste(image.resize((TILE, TILE), Image.LANCZOS), (left + j * (TILE + pad), y))
            if flagged:
                draw.text((left + j * (TILE + pad) + 8, y + 8), "safety-flagged", fill="red", font=font(16))
    return canvas


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--timing-runs", type=int, default=10)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    config = preset("c", steps=4)
    rows = {item["id"]: (item, paths) for item, paths in read_cases(args.manifest)}
    model = FastComposer()
    shared = torch.tensor(SHARED)
    delay = torch.tensor([0.] * config.delay + [1.] * (config.steps - config.delay))
    summary = dict(
        gpu=torch.cuda.get_device_name(model.device), config=asdict(config), seed=args.seed,
        code_revision=os.environ.get("TGS_REVISION", "local"), shared_schedule=SHARED,
        key_gains=KEY_GAINS, value_gains=VALUE_GAINS,
        versions={k: importlib.metadata.version(k) for k in ("torch", "diffusers", "transformers", "peft")},
        cases={})

    with torch.inference_mode():
        for case_id in CASES:
            item, paths = rows[case_id]
            refs = [Image.open(path).convert("RGB") for path in paths]
            cond = model.encode(item["prompt"], refs)

            def latents(gains=None):
                return model.sample(cond, model.configure(config), config, args.seed, gains=gains)[0]

            baseline, shared_latents = latents(), latents(shared)
            checks = {
                "baseline (c) repeated": exact(baseline, latents()),
                "delay as shared gains vs baseline (c)": exact(baseline, latents(delay)),
                "delay as key/value pairs vs baseline (c)": exact(baseline, latents(torch.stack([delay, delay], 1))),
                "shared schedule repeated": exact(shared_latents, latents(shared)),
                "shared schedule as key/value pairs": exact(shared_latents, latents(torch.stack([shared, shared], 1))),
            }
            tiles = {(k, v): model.image(latents(after_delay(config, k, v)))
                     for k in KEY_GAINS for v in VALUE_GAINS}
            title = f"{case_id}: {item['prompt'].replace(' <|image|>', '')} (4-step LCM, seed {args.seed})"
            compose(tiles, refs, title).save(args.out / f"grid-{case_id}.png")
            summary["cases"][case_id] = dict(
                prompt=item["prompt"], checks=checks,
                safety_flagged=[f"key {k:g}, value {v:g}" for (k, v), (_, f) in tiles.items() if f])
            print(case_id, json.dumps(checks), flush=True)

        # Cost: equal steps, so the three samplers make the same U-Net calls.
        item, paths = rows[CASES[0]]
        refs = [Image.open(path).convert("RGB") for path in paths]
        # Equal columns give TGS-K's exact image, so that pair isolates the split's cost;
        # the separate pair keeps values at the fused token so no image is wrecked or flagged.
        variants = {"baseline (c)": None, "TGS-K": shared,
                    "TGS-2K, equal columns": torch.stack([shared, shared], 1),
                    "TGS-2K, separate": torch.stack([shared, delay], 1)}

        def generate(gains):
            torch.cuda.synchronize(model.device)
            start = time.perf_counter()
            cond = model.encode(item["prompt"], refs)
            model.image(model.sample(cond, model.configure(config), config, args.seed, gains=gains)[0])
            torch.cuda.synchronize(model.device)
            return time.perf_counter() - start

        timing = {}
        for lora in ("unfused", "fused"):
            if lora == "fused":
                model.pipe.fuse_lora(components=["unet"], adapter_names=["lcm"])
            for gains in variants.values():
                for _ in range(3):
                    generate(gains)  # warm-up
            samples = {name: [] for name in variants}
            for _ in range(args.timing_runs):  # interleaved, so drift hits every variant
                for name, gains in variants.items():
                    samples[name].append(generate(gains))
            timing[lora] = {name: dict(median_s=statistics.median(s), min_s=min(s), runs=len(s))
                            for name, s in samples.items()}
            print(lora, json.dumps(timing[lora]), flush=True)
        summary["timing_batch1_s"] = timing

    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Wrote {args.out}", flush=True)


if __name__ == "__main__":
    main()
