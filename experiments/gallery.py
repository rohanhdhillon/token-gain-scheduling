"""Qualitative grid: the same cases and seed under several configurations.

Rows are cases (references at the left, prompt above), columns configurations.
By default the cases are a seeded random sample of the pair (or single) cases, so
the grid is a fair draw rather than a selection; pass --cases to choose by ID.
CPU only: it reads finished images and records.

  python -m experiments.gallery --run <run dir> --data $TGS_WORK/data --out gallery.png \\
      --configs c-lcm-k4-cfg1-delay1="(c)" tgs-lcm-k4-k1.5=k1.5 --sample 6
"""
import argparse
import json
from pathlib import Path
import random
import re

from PIL import Image, ImageDraw, ImageFont

TILE, REF, PAD, CAPTION, HEADER = 256, 120, 6, 26, 34
PAIR = re.compile(r"\d+-\d+-p\d+")
SINGLE = re.compile(r"\d+-p\d+")


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def label(config):
    """tgs-lcm-k4-k1.5 -> k1.5, c-lcm-k4-cfg1-delay1 -> (c) K=4."""
    match = re.fullmatch(r"tgs-lcm-k\d+-(.+)", config)
    if match:
        return match.group(1)
    match = re.fullmatch(r"([a-d])-\w+-k(\d+)-cfg([\d.]+)-delay\d+", config)
    if match:
        method, steps, cfg = match.groups()
        return f"({method}) K={steps}" + (f", CFG {cfg}" if cfg != "1" else "")
    return config


def pick(run, config, kind, count, seed):
    pattern = PAIR if kind == "pairs" else SINGLE
    ids = sorted(p.name for p in (run / config).iterdir() if pattern.fullmatch(p.name))
    if count > len(ids):
        raise ValueError(f"Only {len(ids)} {kind} cases under {run / config}")
    return random.Random(seed).sample(ids, count)


def load(run, config, case, seed):
    folder = run / config / case / str(seed)
    record = json.loads((folder / "result.json").read_text())
    return Image.open(folder / record["image"]).convert("RGB"), record


def compose(run, data, configs, labels, cases, seed):
    width = REF + 2 * PAD + len(configs) * (TILE + PAD)
    height = HEADER + len(cases) * (CAPTION + TILE + PAD)
    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)
    left = REF + 2 * PAD
    for j, name in enumerate(labels):
        draw.text((left + j * (TILE + PAD) + 4, 8), name, fill="black", font=font(18))
    for i, case in enumerate(cases):
        top = HEADER + i * (CAPTION + TILE + PAD)
        tiles = [load(run, config, case, seed) for config in configs]
        record = tiles[0][1]
        draw.text((PAD, top + 4), f"{case}: {record['prompt_text']}", fill="dimgray", font=font(16))
        refs = [Image.open(data / path).convert("RGB") for path in record["case"]["references"]]
        y = top + CAPTION + (TILE - len(refs) * REF - (len(refs) - 1) * PAD) // 2
        for ref in refs:
            canvas.paste(ref.resize((REF, REF), Image.LANCZOS), (PAD, y))
            y += REF + PAD
        for j, (image, result) in enumerate(tiles):
            x = left + j * (TILE + PAD)
            canvas.paste(image.resize((TILE, TILE), Image.LANCZOS), (x, top + CAPTION))
            if result.get("safety_flag"):
                draw.text((x + 8, top + CAPTION + 8), "safety-flagged", fill="red", font=font(16))
    return canvas


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", required=True, type=Path)
    p.add_argument("--data", required=True, type=Path, help="Folder holding the manifest's refs/")
    p.add_argument("--configs", required=True, nargs="+", help="Configuration folders, optionally name=label")
    p.add_argument("--cases", nargs="+", help="Case IDs (default: a random sample)")
    p.add_argument("--sample", type=int, default=6)
    p.add_argument("--kind", choices=("pairs", "singles"), default="pairs")
    p.add_argument("--pick-seed", type=int, default=0, help="Seed for the random choice of cases")
    p.add_argument("--seed", type=int, default=42, help="Generation seed folder")
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    configs = [c.split("=", 1)[0] for c in args.configs]
    labels = [c.split("=", 1)[1] if "=" in c else label(c) for c in args.configs]
    cases = args.cases or pick(args.run, configs[0], args.kind, args.sample, args.pick_seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    compose(args.run, args.data, configs, labels, cases, args.seed).save(args.out, quality=90)  # JPEG if .jpg
    print(f"{args.out}: {len(cases)} cases x {len(configs)} configurations ({', '.join(cases)})")


if __name__ == "__main__":
    main()
