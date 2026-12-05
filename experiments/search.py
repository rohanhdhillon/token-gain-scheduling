"""Black-box search for a K-step gain schedule on dev subjects, with a selection rule fixed in advance.

Brian's learned gains (method f) were trained on one-person photos, while most of the benchmark is
two-person prompts. This tunes the shared per-step gains on the benchmark task itself, without gradients:
images are generated and scored with the benchmark's own evaluator (FaceNet identity, the weaker person for
two-person images, zero without a face; CLIP prompt alignment).

Data. Only cases whose subjects all belong to Thinh's five dev subjects (150 one-person and 210 two-person
prompts at seed 42). Cases with any other subject are held out: they are never generated here.

Rule (fixed before running). Maximize mean identity, averaging the one-person and two-person means, subject
to each split's mean prompt alignment being at least the plain 4-step sampler's (gains 0, 1, 1, 1) minus
0.005. Infeasible points are ranked below every feasible one.

Search. Anchors (the plain sampler, the hand-set [0.5, 1, 1, 1], Brian's lambda = 1 and 2 schedules), then
quasi-random points in a box, then Nelder-Mead from the best feasible point until the budget is spent.
Writes every evaluation to evaluations.jsonl and the chosen schedule to selected.json (tgs.run format).

  python -m experiments.search --manifest $TGS_WORK/data/full.jsonl --out $TGS_WORK/search/k4 --budget 70
"""
import argparse
import json
from pathlib import Path
import time

import numpy as np

DEV = ("000001", "000612", "001854", "002782", "002937")
TOLERANCE = 0.005
# Box for the quasi-random stage: first step, second step, last two steps.
LOW = np.array([-0.25, 0.8, 0.8, 0.8])
HIGH = np.array([1.0, 1.2, 1.4, 1.4])
ANCHORS = {
    "plain": [0.0, 1.0, 1.0, 1.0],
    "soft0.5": [0.5, 1.0, 1.0, 1.0],
    "learned_l1": [0.530550479888916, 0.974686861038208, 1.0408450365066528, 1.1083916425704956],
    "learned_l2": [-0.05533973500132561, 0.9704760313034058, 1.087559461593628, 1.0760011672973633],
}


def dev_cases(rows, dev=DEV):
    """Manifest rows whose subjects are all dev subjects."""
    return [(item, paths) for item, paths in rows if set(item["subjects"]) <= set(dev)]


def summarize(results):
    """Mean identity and prompt alignment per split from per-case dicts."""
    out = {}
    for split, n in (("single", 1), ("pair", 2)):
        rows = [r for r in results if r["n_subjects"] == n]
        out[split] = dict(n=len(rows), identity=float(np.mean([r["identity"] for r in rows])),
                          clip=float(np.mean([r["clip"] for r in rows])))
    return out


def objective(summary, reference):
    """(feasible, value): the rule above. reference is the plain sampler's summary."""
    feasible = all(summary[s]["clip"] >= reference[s]["clip"] - TOLERANCE for s in ("single", "pair"))
    value = (summary["single"]["identity"] + summary["pair"]["identity"]) / 2
    return feasible, value


def rank_key(entry):
    """Feasible points first, then by value."""
    return (entry["feasible"], entry["value"])


def halton(n, dims, skip=1):
    """The first n points of a Halton sequence in [0, 1)^dims."""
    primes = (2, 3, 5, 7, 11, 13, 17, 19)[:dims]
    out = np.zeros((n, dims))
    for j, base in enumerate(primes):
        for i in range(n):
            k, f, x = i + skip, 1.0, 0.0
            while k > 0:
                f /= base
                x += f * (k % base)
                k //= base
            out[i, j] = x
    return out


def box_points(n):
    """n quasi-random gain schedules in the box; the last two steps share one gain."""
    u = halton(n, 3)
    first, second, late = (LOW[:3] + u * (HIGH[:3] - LOW[:3])).T
    return [[float(a), float(b), float(c), float(c)] for a, b, c in zip(first, second, late)]


def identity_scores(embeddings, refs):
    """Benchmark identity per image: as evaluation.score, weaker subject for pairs, 0 without a face."""
    from evaluation.score import greedy_min
    out = []
    for emb, ref in zip(embeddings, refs):
        if emb is None:
            per_subject = [0.0] * len(ref)
        elif len(ref) == 1:
            per_subject = [max(float(emb[0] @ ref[0]), 0.0)]
        else:
            per_subject = greedy_min((emb @ ref.T).numpy()).tolist()
        out.append(min(per_subject))
    return out


class Evaluator:
    """Generates and scores the dev cases for one gain schedule, keeping models and conditioning loaded."""

    def __init__(self, manifest, device, seed, limit=None, batch=24):
        import torch
        from PIL import Image
        from evaluation.score import Scorer
        from tgs.model import FastComposer
        from tgs.run import read_cases

        self.torch, self.seed, self.batch = torch, seed, batch
        self.cases = dev_cases(read_cases(manifest))[:limit]
        self.model = FastComposer(device, torch.float16)
        self.scorer = Scorer(device)
        self.conditioning, self.refs, self.texts = [], [], []
        with torch.inference_mode():
            for item, paths in self.cases:
                images = []
                for path in paths:
                    with Image.open(path) as im:
                        images.append(im.convert("RGB"))
                self.conditioning.append(self.model.encode(item["prompt"], images, cfg=False))
                self.refs.append(torch.cat([self.scorer.reference(p) for p in paths]))
                self.texts.append(" ".join(item["prompt"].replace("<|image|>", "").split()))

    def __call__(self, gains):
        from tgs.config import Schedule
        torch = self.torch
        config = Schedule("search", tuple(gains))
        results, flagged = [], 0
        with torch.inference_mode():
            for start in range(0, len(self.cases), self.batch):
                images = []
                for cond in self.conditioning[start:start + self.batch]:
                    scheduler = self.model.configure(config)
                    latents, _ = self.model.sample(cond, scheduler, config, self.seed, 512, gains=config.gains)
                    image, is_flagged = self.model.image(latents)
                    flagged += bool(is_flagged)
                    images.append(image)
                ids = identity_scores(self.scorer.faces(images), self.refs[start:start + self.batch])
                clips = self.scorer.clip_scores(images, self.texts[start:start + self.batch])
                for (item, _), identity, clip in zip(self.cases[start:start + self.batch], ids, clips):
                    results.append(dict(case=item["id"], n_subjects=len(item["subjects"]), identity=identity,
                                        clip=clip))
        return results, flagged


def search(evaluate, budget, n_box, log):
    """Run the anchors, the box points and Nelder-Mead; return every evaluation, best first."""
    from scipy.optimize import minimize

    history, cache = [], {}
    reference = None

    def run(name, gains):
        nonlocal reference
        gains = [float(g) for g in gains]
        key = tuple(round(g, 4) for g in gains)  # revisits within 1e-4 reuse the first evaluation
        if key in cache:
            return cache[key]
        start = time.time()
        results, flagged = evaluate(gains)
        summary = summarize(results)
        if reference is None:  # the plain sampler is always evaluated first
            reference = summary
        feasible, value = objective(summary, reference)
        entry = dict(name=name, gains=gains, feasible=feasible, value=value, flagged=flagged,
                     seconds=round(time.time() - start, 1), **{f"{s}_{k}": v for s in summary
                                                                for k, v in summary[s].items()})
        history.append(entry)
        cache[key] = entry
        log(entry)
        return entry

    for name, gains in ANCHORS.items():
        run(name, gains)
    for i, gains in enumerate(box_points(n_box)):
        if len(history) >= budget:
            break
        run(f"box{i}", gains)
    best = max(history, key=rank_key)

    def loss(x):
        if len(history) >= budget:
            raise StopIteration
        entry = run("nelder-mead", np.clip(x, LOW - 0.5, HIGH + 0.5))
        return -entry["value"] + (0 if entry["feasible"] else 1.0)

    if len(history) < budget:
        try:
            minimize(loss, np.array(best["gains"]), method="Nelder-Mead",
                     options=dict(maxfev=budget - len(history), xatol=0.01, fatol=1e-4,
                                  initial_simplex=np.array(best["gains"]) + np.vstack(
                                      [np.zeros(4), np.diag([0.15, 0.08, 0.08, 0.08])])))
        except StopIteration:
            pass
    return sorted(history, key=rank_key, reverse=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--budget", type=int, default=70, help="Total schedules evaluated")
    p.add_argument("--box", type=int, default=24, help="Quasi-random points after the anchors")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--limit", type=int, help="Use only the first N dev cases (smoke tests)")
    p.add_argument("--device", default="cuda")
    p.add_argument("--name", default="searched", help="Name of the selected schedule")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    evaluate = Evaluator(args.manifest, args.device, args.seed, args.limit)
    print(f"{len(evaluate.cases)} dev cases", flush=True)
    log_path = args.out / "evaluations.jsonl"

    def log(entry):
        with log_path.open("a") as f:
            f.write(json.dumps(entry) + "\n")
        print(json.dumps(entry), flush=True)

    ranked = search(evaluate, args.budget, args.box, log)
    best = ranked[0]
    (args.out / "selected.json").write_text(json.dumps([{"name": args.name, "gains": best["gains"]}], indent=1) + "\n")
    print("Selected", json.dumps(best), flush=True)


if __name__ == "__main__":
    main()
