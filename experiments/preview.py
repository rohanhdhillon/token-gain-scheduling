"""What each step has drawn: decode the sampler's running estimate of the finished image after every step.

At each step LCM's scheduler returns its estimate of the finished latent ("denoised"); after the last step that
estimate is the image itself. `run` samples two-person cases exactly as tgs.run does (same noise, same
gains), decodes every step's estimate, and records its faces as evaluation.faces does. `report` classifies
each estimate with evaluation.failures, so "both present", "one missing: other not drawn" and the other
classes can be followed from step to step, and says at which step a missing person was lost.

Only face records are written, plus the step images of the first --keep cases, so a run adds few files.

  python -m experiments.preview run --manifest <data>/full.jsonl --out <eval>/preview \\
      --baselines c --schedules experiments/schedules/k4_preview.json --pairs 600 --seed 42 --noise per-case
  python -m experiments.preview report --faces <eval>/preview/faces --out reports/dec3/preview

`run` writes <out>/faces/<config>@<step>.jsonl (evaluation.faces rows, one file per configuration and step)
with references.json, and <out>/steps.json (each configuration's timesteps).
"""
import argparse
from collections import Counter, defaultdict
import functools
import json
from pathlib import Path
import random
import re
import time

import numpy as np

TAU = 0.260
CLASSES = ("both present", "merged", "duplicated", "one missing: other unrecognizable",
           "one missing: other not drawn", "neither", "no face", "safety-flagged")


def capture_estimates(scheduler):
    """Wrap scheduler.step so every step's estimate of the finished latent is appended to the returned list.
    functools.wraps keeps step's signature visible: tgs.sampler passes the seeded generator only to a step
    that declares one, and without it LCM's noise reinjection would draw from the global random state."""
    estimates, step = [], scheduler.step

    @functools.wraps(step)
    def wrapped(*args, **kwargs):
        out = step(*args, **kwargs)
        estimates.append(out.denoised)
        return out

    scheduler.step = wrapped
    return estimates


def pick_pairs(cases, n, seed=0):
    """A fixed random subset of the two-person cases, in manifest order."""
    pairs = [c for c in cases if len(c[1]) == 2]
    if n is None or n >= len(pairs):
        return pairs
    keep = set(random.Random(seed).sample(range(len(pairs)), n))
    return [c for i, c in enumerate(pairs) if i in keep]


def run(args):
    import torch
    from PIL import Image

    from evaluation.faces import Faces, face_row
    from tgs.config import preset
    from tgs.model import FastComposer
    from tgs.run import noise_seed, read_cases, read_schedules

    configs = [preset(m, args.steps) for m in args.baselines]
    if args.schedules:
        configs += read_schedules(args.schedules)
    rows = pick_pairs(read_cases(args.manifest), args.pairs)
    faces_dir = args.out / "faces"
    faces_dir.mkdir(parents=True, exist_ok=True)
    detector = Faces(args.device, args.manifest.parent / "refs")
    (faces_dir / "references.json").write_text(json.dumps(dict(subjects=detector.subjects)) + "\n")
    model = FastComposer(args.device, torch.float16 if torch.device(args.device).type == "cuda" else torch.float32)
    steps_file = args.out / "steps.json"
    timesteps = json.loads(steps_file.read_text()) if steps_file.exists() else {}
    with torch.inference_mode():
        for config in configs:
            files = {}
            done = None
            for s in range(1, config.steps + 1):
                path = faces_dir / f"{config.key}@{s}.jsonl"
                lines = path.read_text().splitlines() if path.exists() else []
                seen = {(r["case_id"], r["seed"]) for r in map(json.loads, filter(str.strip, lines))}
                done = seen if done is None else done & seen
                files[s] = path.open("a")
            start, count = time.perf_counter(), 0
            for n, (item, paths) in enumerate(rows):
                refs = []
                for path in paths:
                    with Image.open(path) as im:
                        refs.append(im.convert("RGB"))
                for seed in args.seed:
                    if (item["id"], seed) in done:
                        continue
                    scheduler = model.configure(config)
                    estimates = capture_estimates(scheduler)
                    cond = model.encode(item["prompt"], refs, cfg=config.cfg > 1)
                    latents, trace = model.sample(cond, scheduler, config, noise_seed(seed, item["id"], args.noise),
                                                  args.size, gains=getattr(config, "gains", None),
                                                  per_subject=getattr(config, "per_subject", False))
                    if len(estimates) != config.steps or not torch.equal(estimates[-1], latents):
                        raise RuntimeError(f"{config.key} {item['id']}: the last estimate is not the image")
                    timesteps[config.key] = trace.timesteps
                    images = [model.image(e) for e in estimates]
                    found = detector.detect([im for im, _ in images])
                    for s, ((image, flagged), faces) in enumerate(zip(images, found), start=1):
                        files[s].write(json.dumps(dict(
                            config=f"{config.key}@{s}", case_id=item["id"], seed=seed,
                            subjects=item["subjects"], safety_flag=flagged, step=s,
                            timestep=int(trace.timesteps[s - 1]),
                            faces=[face_row(f, image.size, detector.refs) for f in faces])) + "\n")
                        if n < args.keep:
                            folder = args.out / "images" / config.key / item["id"] / str(seed)
                            folder.mkdir(parents=True, exist_ok=True)
                            image.save(folder / f"step{s}.png")
                    count += 1
            for f in files.values():
                f.close()
            steps_file.write_text(json.dumps(timesteps, indent=1) + "\n")
            print(f"{config.key}: {count} new cases in {time.perf_counter() - start:.0f}s", flush=True)


def load_steps(faces_dir):
    """{config: {step: {(case, seed): row}}} and the reference index, from run's output."""
    from evaluation.failures import load
    data, index = load(faces_dir)
    out = defaultdict(dict)
    for name, rows in data.items():
        match = re.fullmatch(r"(.+)@(\d+)", name)
        if match:
            out[match.group(1)][int(match.group(2))] = rows
    return dict(out), index


def classify_steps(steps, index, tau=TAU):
    """{case: [class at step 1, ..., class at the last step]} on cases recorded at every step."""
    from evaluation.failures import classify
    keys = set.intersection(*(set(rows) for rows in steps.values()))
    order = sorted(steps)
    return {k: [classify(steps[s][k], index, tau)[0] for s in order] for k in sorted(keys)}


def identities(steps, index):
    """{case: [pair identity at each step]}: evaluation.score's number, the weaker subject's greedily matched
    similarity (0 for a subject without a face)."""
    from evaluation.score import greedy_min
    keys = set.intersection(*(set(rows) for rows in steps.values()))
    out = {}
    for k in sorted(keys):
        values = []
        for s in sorted(steps):
            row = steps[s][k]
            cols = [index[x] for x in row["subjects"]]
            sims = [[f["sims"][c] for c in cols] for f in row["faces"]]
            values.append(float(min(greedy_min(sims))) if sims else 0.0)
        out[k] = values
    return out


def face_counts(steps):
    keys = set.intersection(*(set(rows) for rows in steps.values()))
    return {k: [len(steps[s][k]["faces"]) for s in sorted(steps)] for k in sorted(keys)}


def lost_at(classes, counts):
    """For images whose final class is "not drawn", the last step whose estimate still had two or more faces
    (0 if none did): where the second person was lost."""
    out = Counter()
    for k, cls in classes.items():
        if cls[-1] != "one missing: other not drawn":
            continue
        two = [s for s, n in enumerate(counts[k], start=1) if n >= 2]
        out[two[-1] if two else 0] += 1
    return out


def summarize(faces_dir, tau=TAU):
    data, index = load_steps(faces_dir)
    summary = {}
    for config, steps in data.items():
        classes = classify_steps(steps, index, tau)
        counts = face_counts(steps)
        ident = identities(steps, index)
        n = len(classes)
        per_step = []
        for s in range(len(steps)):
            c = Counter(cls[s] for cls in classes.values())
            per_step.append(dict({k: 100 * c[k] / n for k in CLASSES},
                                 two_faces=100 * np.mean([v[s] >= 2 for v in counts.values()]),
                                 identity=float(np.mean([v[s] for v in ident.values()]))))
        summary[config] = dict(n=n, steps=per_step, lost=lost_at(classes, counts),
                               final_not_drawn=sum(c[-1] == "one missing: other not drawn" for c in classes.values()))
    return summary


def report(args):
    summary = summarize(args.faces)
    timesteps = {}
    steps_file = args.faces.parent / "steps.json"
    if steps_file.exists():
        timesteps = json.loads(steps_file.read_text())
    args.out.mkdir(parents=True, exist_ok=True)
    lines = ["# What each step has drawn", "",
             "Each step's estimate of the finished image, decoded and classified like the final images "
             f"(evaluation.failures, τ = {TAU:.3f}). The last step is the image itself. Two-person cases only; "
             "cells are % of cases. Identity is evaluation.score's two-person number (the weaker subject's "
             "similarity, 0 if a subject has no face).", ""]
    for config, s in sorted(summary.items()):
        ts = timesteps.get(config)
        lines += [f"## `{config}` ({s['n']} cases)", "",
                  "| Step | t | Two or more faces | Both present | Not drawn | Unrecognizable | Merged | Duplicated | "
                  "Neither | No face | Identity |", "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for i, row in enumerate(s["steps"]):
            t = ts[i] if ts else ""
            lines.append(f"| {i + 1} | {t} | {row['two_faces']:.1f} | {row['both present']:.1f} | "
                         f"{row['one missing: other not drawn']:.1f} | {row['one missing: other unrecognizable']:.1f} | "
                         f"{row['merged']:.1f} | {row['duplicated']:.1f} | {row['neither']:.1f} | {row['no face']:.1f} | "
                         f"{row['identity']:.3f} |")
        lost = s["lost"]
        total = s["final_not_drawn"]
        if total:
            where = ", ".join(f"step {k}: {v}" if k else f"never two faces: {v}" for k, v in sorted(lost.items()))
            lines += ["", f"Final images with the other person not drawn: {total}. Last step with two or more "
                      f"faces: {where}."]
        lines.append("")
    (args.out / "preview.md").write_text("\n".join(lines))
    (args.out / "preview.json").write_text(json.dumps(
        {c: dict(n=s["n"], timesteps=timesteps.get(c), steps=s["steps"], lost=dict(s["lost"]),
                 final_not_drawn=s["final_not_drawn"]) for c, s in summary.items()}, indent=1) + "\n")
    print(f"Wrote {args.out / 'preview.md'}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="Sample, decode every step's estimate, record faces (GPU)")
    r.add_argument("--manifest", required=True, type=Path)
    r.add_argument("--out", required=True, type=Path)
    r.add_argument("--baselines", nargs="*", default=["c"], choices=["c", "d"])
    r.add_argument("--schedules", type=Path)
    r.add_argument("--steps", type=int, default=4, help="Steps for the baselines; schedules fix their own")
    r.add_argument("--pairs", type=int, default=600, help="Random two-person cases (all if larger)")
    r.add_argument("--seed", type=int, nargs="+", default=[42])
    r.add_argument("--noise", choices=["shared", "per-case"], default="per-case")
    r.add_argument("--keep", type=int, default=12, help="Save step images of this many cases")
    r.add_argument("--size", type=int, default=512)
    r.add_argument("--device", default="cuda")
    q = sub.add_parser("report", help="Classify every step's estimate (CPU)")
    q.add_argument("--faces", required=True, type=Path)
    q.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    run(args) if args.command == "run" else report(args)


if __name__ == "__main__":
    main()
