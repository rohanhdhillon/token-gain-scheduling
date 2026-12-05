"""Paired differences with intervals that resample people, not prompts.

The benchmark has 15 subjects. A case bootstrap treats its 450 one-person and 2,205 two-person prompts as
independent, but prompts of the same subject (or the same pair) are correlated, so case intervals are too
narrow for claims about new people. This reports each paired difference twice: resampling cases, and
resampling clusters (one cluster per subject for one-person prompts, per subject pair for two-person
prompts), with every prompt and seed of a sampled cluster kept together.

Cases flagged by the safety checker in either configuration are dropped, as in evaluation.analyze.

With --faces, two-person rows also get "both_present": 100 if both people are recognized in the image at
τ = 0.260 (evaluation.failures), else 0, so its differences are in percentage points.

  python -m experiments.cluster_ci --scores <eval>/scores [--faces <eval>/faces] \\
      --reference c-lcm-k4-cfg1-delay1 --configs tgs-lcm-k4-soft0.5 ... --out reports/dec3/cluster_ci.md
"""
import argparse
from pathlib import Path

import numpy as np

from evaluation.analyze import load
from evaluation import failures

METRICS = ("identity", "clip_text", "both_present")
TAU = 0.260
B = 10_000


def paired(data, config, reference, n_subjects, metric):
    """Per-case differences and their cluster labels on cases both configurations scored, unflagged."""
    a, b = data[config], data[reference]
    keys = sorted(k for k in a.keys() & b.keys() if a[k]["n_subjects"] == n_subjects
                  and not a[k]["safety_flag"] and not b[k]["safety_flag"] and metric in a[k] and metric in b[k])
    diff = np.array([a[k][metric] - b[k][metric] for k in keys])
    clusters = ["+".join(sorted(a[k]["subjects"])) for k in keys]
    return diff, clusters


def case_interval(diff, rng, b=B):
    idx = rng.integers(0, len(diff), size=(b, len(diff)))
    return np.percentile(diff[idx].mean(axis=1), [2.5, 97.5])


def cluster_interval(diff, clusters, rng, b=B):
    """Resample whole clusters with replacement; the statistic is the mean over all their cases."""
    labels, inverse = np.unique(clusters, return_inverse=True)
    sums = np.bincount(inverse, weights=diff)
    counts = np.bincount(inverse)
    pick = rng.integers(0, len(labels), size=(b, len(labels)))
    return np.percentile(sums[pick].sum(axis=1) / counts[pick].sum(axis=1), [2.5, 97.5])


def table(data, configs, reference, rng, metrics=METRICS):
    rows = []
    for config in configs:
        for n_subjects, split in ((1, "one person"), (2, "two people")):
            for metric in metrics:
                diff, clusters = paired(data, config, reference, n_subjects, metric)
                if not len(diff):
                    continue
                rows.append(dict(config=config, split=split, metric=metric, n=len(diff),
                                 clusters=len(set(clusters)), mean=diff.mean(),
                                 case=case_interval(diff, rng), cluster=cluster_interval(diff, clusters, rng)))
    return rows


def all_rows(data, configs, reference):
    """Identity and prompt rows draw from one stream and presence rows from another, so adding --faces
    leaves the other intervals unchanged. Rows are ordered by configuration, split, then metric."""
    rows = table(data, configs, reference, np.random.default_rng(0), METRICS[:2])
    rows += table(data, configs, reference, np.random.default_rng(1), METRICS[2:])
    order = {c: i for i, c in enumerate(configs)}
    return sorted(rows, key=lambda r: (order[r["config"]], r["split"] != "one person", METRICS.index(r["metric"])))


def markdown(rows, reference):
    lines = [f"Paired differences from `{reference}`: 95% intervals resampling cases, then resampling people "
             "(subjects for one person, subject pairs for two). An interval that excludes zero is marked *.",
             "", "| Configuration | Split | Metric | Cases (clusters) | Difference | Case interval | "
             "People interval |", "|---|---|---|---:|---:|---:|---:|"]
    for r in rows:
        f = "{:+.1f}" if r["metric"] == "both_present" else "{:+.3f}"

        def fmt(ci):
            star = "*" if ci[0] > 0 or ci[1] < 0 else ""
            return f"[{f.format(ci[0])}, {f.format(ci[1])}]{star}"
        lines.append(f"| `{r['config']}` | {r['split']} | {r['metric']} | {r['n']} ({r['clusters']}) | "
                     f"{f.format(r['mean'])} | {fmt(r['case'])} | {fmt(r['cluster'])} |")
    if any(r["metric"] == "both_present" for r in rows):
        lines += ["", f"both_present is in percentage points of two-person images (τ = {TAU:.3f})."]
    return "\n".join(lines) + "\n"


def add_presence(data, faces_dir, tau=TAU):
    """Give every two-person row with a face record a both_present value of 100 or 0."""
    faces, index = failures.load(faces_dir)
    for config, rows in data.items():
        for key, row in rows.items():
            face = faces.get(config, {}).get(key)
            if row["n_subjects"] == 2 and face is not None:
                row["both_present"] = 100.0 * (failures.classify(face, index, tau)[0] == "both present")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scores", required=True, type=Path)
    p.add_argument("--faces", type=Path, help="evaluation.faces output; adds both_present for two-person images")
    p.add_argument("--reference", required=True)
    p.add_argument("--configs", nargs="+", required=True)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    data = load(args.scores)
    missing = [c for c in [args.reference, *args.configs] if c not in data]
    if missing:
        raise SystemExit(f"No scores for {missing} in {args.scores}")
    if args.faces:
        add_presence(data, args.faces)
    rows = all_rows(data, args.configs, args.reference)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(markdown(rows, args.reference))
    print(args.out.read_text())


if __name__ == "__main__":
    main()
