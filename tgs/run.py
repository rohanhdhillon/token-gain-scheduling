"""Generate matched images and one machine-readable record per image."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import importlib.metadata
import json
import os
from pathlib import Path
import re
import tempfile
import time
import torch
from PIL import Image
from .conditioning import MARKER
from .config import Schedule, matrix, preset
from .model import BASE, LCM, CLIP, FastComposer


def read_cases(file):
    cases, ids = [], set()
    for line in file.read_text().splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        key = item["id"]
        if not re.fullmatch(r"[\w-]+", key) or key in ids:
            raise ValueError(f"Invalid or repeated case ID {key}")
        ids.add(key)
        refs = [file.parent / p for p in item["references"]]
        if not 1 <= len(refs) <= 2 or item["prompt"].count(MARKER) != len(refs):
            raise ValueError(f"Check reference order and markers in {key}")
        for path in refs:
            if not path.is_file():
                raise FileNotFoundError(path)
        cases.append((item, refs))
    if not cases:
        raise ValueError("Manifest contains no cases")
    return cases


def read_schedules(file):
    """A JSON list of {"name": ..., "gains": [...]}, as tgs.config.Schedule takes them."""
    schedules = [Schedule(**entry) for entry in json.loads(file.read_text())]
    if not schedules or len({s.name for s in schedules}) != len(schedules):
        raise ValueError(f"{file} needs at least one schedule and unique names")
    return schedules


def noise_seed(seed, case_id, noise="shared"):
    """The generator seed for one image. Shared noise starts every case of a seed from the same latent;
    per-case noise derives a seed from (seed, case), so cases differ but every configuration still sees the
    same noise for the same case and seed."""
    if noise == "shared":
        return seed
    if noise != "per-case":
        raise ValueError(f"Unknown noise mode {noise}")
    return int.from_bytes(sha256(f"{seed}/{case_id}".encode()).digest()[:8], "big") >> 1


def record_config(config):
    """The configuration as stored in each result.json. per_subject appears only when set, so records of
    every other schedule stay identical to those written before the option existed."""
    out = asdict(config)
    if not out.get("per_subject", True):
        out.pop("per_subject")
    return out


def same_record(old, identity):
    """Compare as stored: JSON turns tuples (such as gain pairs) into lists."""
    identity = json.loads(json.dumps(identity))
    return all(old.get(k) == v for k, v in identity.items())


def save_record(folder, image, record):
    folder.mkdir(parents=True, exist_ok=True)
    # Commit the metadata last. Missing metadata makes interrupted PNGs retryable.
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        temp = Path(temp)
        image.save(temp / "image.png")
        (temp / "result.json").write_text(json.dumps(record, indent=2) + "\n")
        os.replace(temp / "image.png", folder / "image.png")
        os.replace(temp / "result.json", folder / "result.json")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--out", default=Path("runs"), type=Path)
    p.add_argument("--method", choices=["a","b","c","d","tgs","all","smoke"], default="smoke")
    p.add_argument("--schedules", type=Path, help="JSON list of gain schedules for --method tgs")
    p.add_argument("--steps", type=int)
    p.add_argument("--cfg", type=float)
    p.add_argument("--delay", type=int)
    p.add_argument("--seed", type=int, nargs="+", default=[42])
    p.add_argument("--noise", choices=["shared", "per-case"], default="shared",
                   help="shared: every case of a seed starts from the same noise; per-case: each case gets its own")
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    p.add_argument("--device", default="cuda")
    p.add_argument("--size", type=int, default=512)
    p.add_argument("--warmup", type=int, default=1, help="Unrecorded generations per configuration")
    p.add_argument("--base", default=BASE)
    p.add_argument("--vision-config", default=CLIP)
    p.add_argument("--checkpoint")
    p.add_argument("--adapter", default=LCM)
    args = p.parse_args()
    if not 0 <= args.shard < args.shards or args.warmup < 0:
        p.error("Invalid shard or warmup")
    overrides = (args.steps, args.cfg, args.delay)
    if args.method in ("smoke","all","tgs") and any(x is not None for x in overrides):
        p.error("Overrides apply to one baseline method; schedules fix their own steps")
    if (args.method == "tgs") != (args.schedules is not None):
        p.error("--schedules goes with --method tgs")
    configs = (read_schedules(args.schedules) if args.method == "tgs" else matrix() if args.method == "all"
               else [preset(m) for m in "abcd"] if args.method == "smoke" else [preset(args.method, *overrides)])
    rows = read_cases(args.manifest)[args.shard::args.shards]
    if not rows:
        return
    cuda = torch.device(args.device).type == "cuda"
    dtype = torch.float16 if cuda else torch.float32
    model = FastComposer(args.device, dtype, args.base, args.checkpoint, args.vision_config, args.adapter)
    versions = {k: importlib.metadata.version(k) for k in
                ("torch", "torchvision", "diffusers", "transformers", "peft", "huggingface-hub")}
    hardware = torch.cuda.get_device_name(model.device) if cuda else str(model.device)
    hashes = {}
    with torch.inference_mode():
        for config in configs:
            warm = args.warmup
            for item, paths in rows:
                refs = []
                for path in paths:
                    if path not in hashes:
                        hashes[path] = sha256(path.read_bytes()).hexdigest()
                    with Image.open(path) as im:
                        refs.append(im.convert("RGB"))
                ref_hashes = [hashes[path] for path in paths]
                for seed in args.seed:
                    folder = args.out / config.key / item["id"] / str(seed)
                    identity = dict(case=item, reference_sha256=ref_hashes, seed=seed,
                                    config=record_config(config), size=args.size, base=args.base,
                                    checkpoint=model.checkpoint, adapter=args.adapter if config.scheduler=="lcm" else None,
                                    vision_config=args.vision_config, dtype=str(dtype), gpu=hardware,
                                    versions=versions, code_revision=os.environ.get("TGS_REVISION","local"))
                    if args.noise != "shared":  # only when set, so earlier records stay identical
                        identity["noise"] = args.noise
                    record_path = folder / "result.json"
                    if record_path.exists() and (folder / "image.png").exists():
                        old = json.loads(record_path.read_text())
                        if not same_record(old, identity):
                            raise ValueError(f"Existing result differs, select a new --out: {folder}")
                        continue
                    for repeat in range(warm + 1):
                        scheduler = model.configure(config)
                        if cuda:
                            torch.cuda.synchronize(model.device)
                            torch.cuda.reset_peak_memory_stats(model.device)
                        start = time.perf_counter()
                        cond = model.encode(item["prompt"], refs, cfg=config.cfg > 1)
                        latents, trace = model.sample(cond, scheduler, config,
                                                      noise_seed(seed, item["id"], args.noise), args.size,
                                                      gains=getattr(config, "gains", None),
                                                      per_subject=getattr(config, "per_subject", False))
                        image, flagged = model.image(latents)
                        if cuda:
                            torch.cuda.synchronize(model.device)
                        elapsed = time.perf_counter() - start
                    warm = 0
                    record = dict(**identity, **asdict(trace), prompt_text=" ".join(item["prompt"].replace(MARKER,"").split()),
                                  scheduler=type(scheduler).__name__, scheduler_config=dict(scheduler.config),
                                  elapsed_s=elapsed, peak_allocated_bytes=torch.cuda.max_memory_allocated(model.device) if cuda else None,
                                  subject_positions=cond.positions, safety_flag=flagged, image="image.png")
                    save_record(folder, image, record)
            print(f"Finished {config.key}, shard {args.shard}/{args.shards}", flush=True)


if __name__ == "__main__":
    main()
