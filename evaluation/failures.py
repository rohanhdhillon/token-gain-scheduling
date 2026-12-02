"""Who is actually in each picture: failure modes from evaluation.faces records.

A face shows a subject when its FaceNet similarity to that subject's reference
reaches tau. tau is calibrated on the single-subject images as the equal-error
threshold between a face's similarity to its own reference and that same face's
similarity to every other reference. Every image then gets one class.

Two subjects (A, B in prompt order):
  both present    greedy one-to-one matching recognizes A and B
  merged          one subject recognized, by a face that also reaches tau for the other
  duplicated      one subject recognized by two or more faces; the other nowhere
  one missing     one subject recognized; the other drawn unrecognizably ("other
                  unrecognizable") or not drawn at all ("other not drawn")
  neither         faces found, none recognized
One subject:
  recognized, duplicated (two or more faces reach tau), unrecognized
Either: no face, and safety-flagged (the checker blacked the image out).

Flagged images are a class rather than dropped, because strong gain schedules can
trigger the checker systematically; --drop-flagged follows evaluation.analyze
instead and removes every case flagged in any configuration. For two-subject
images with both present, leakage is each matched face's mean similarity to the
other subject. Face area is the share of the image covered by the largest detected
face (the two largest for two subjects), over cases flagged in no configuration: it
shows when a schedule trades the scene for bigger faces. Intervals are 95% case
bootstraps; differences are paired.

Usage: python -m evaluation.failures --faces <eval>/faces --out reports/failures
"""
import argparse
import csv
import json
from pathlib import Path
import re

import numpy as np

PAIR_CLASSES = ("both present", "merged", "duplicated", "one missing: other unrecognizable",
                "one missing: other not drawn", "neither", "no face", "safety-flagged")
SINGLE_CLASSES = ("recognized", "duplicated", "unrecognized", "no face", "safety-flagged")
B = 2000


def load(faces_dir):
    faces_dir = Path(faces_dir)
    subjects = json.loads((faces_dir / "references.json").read_text())["subjects"]
    data = {}
    for path in sorted(faces_dir.glob("*.jsonl")):
        rows = {}
        for line in path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows[(r["case_id"], r["seed"])] = r
        data[path.stem] = rows
    if not data:
        raise SystemExit(f"No face records in {faces_dir}")
    return data, {s: i for i, s in enumerate(subjects)}


def calibrate(rows, index):
    """Equal-error threshold from single-subject images that contain a face."""
    genuine, impostor = [], []
    for r in rows:
        if len(r["subjects"]) != 1 or not r["faces"] or r.get("safety_flag"):
            continue
        own = index[r["subjects"][0]]
        sims = np.array([f["sims"] for f in r["faces"]])
        best = sims[np.argmax(sims[:, own])]
        genuine.append(best[own])
        impostor.extend(np.delete(best, own))
    if not genuine:
        raise SystemExit("Calibration needs single-subject images with faces")
    genuine, impostor = np.array(genuine), np.array(impostor)
    grid = np.linspace(0, 1, 1001)
    frr = (genuine[None, :] < grid[:, None]).mean(1)
    far = (impostor[None, :] >= grid[:, None]).mean(1)
    gap = np.abs(frr - far)
    ties = np.flatnonzero(gap == gap.min())  # many thresholds tie when the classes separate
    i = int(ties[len(ties) // 2])
    return float(grid[i]), float((frr[i] + far[i]) / 2), len(genuine)


def greedy(sims):
    """Upstream-style greedy one-to-one matching; returns the face index per subject (or -1)."""
    sims = np.array(sims, dtype=float)
    match = [-1] * sims.shape[1]
    for _ in range(min(sims.shape)):
        i, j = np.unravel_index(np.argmax(sims), sims.shape)
        match[j] = int(i)
        sims[i, :] = -np.inf
        sims[:, j] = -np.inf
    return match


SCHEDULERS = {"lcm": "LCM", "pndm": "PNDM", "dpmpp": "DPM++"}


def config_label(config):
    """'d-lcm-k8-cfg1.5-delay2' -> '(d) LCM K=8, CFG 1.5'; 'tgs-lcm-k4-k1.5' -> 'TGS k1.5'."""
    match = re.fullmatch(r"tgs-\w+-k\d+-(.+)", config)
    if match:
        return f"TGS {match.group(1)}"
    match = re.fullmatch(r"([a-d])-(\w+)-k(\d+)-cfg([\d.]+)-delay\d+", config)
    if match:
        method, scheduler, steps, cfg = match.groups()
        return f"({method}) {SCHEDULERS.get(scheduler, scheduler)} K={steps}" + ("" if cfg == "1" else f", CFG {cfg}")
    return config


def config_order(config):
    """Baselines by method, K and CFG; then key/value schedules; then shared-gain schedules."""
    match = re.fullmatch(r"([a-d])-\w+-k(\d+)-cfg([\d.]+)-delay\d+", config)
    if match:
        return (0, match.group(1), int(match.group(2)), float(match.group(3)), "")
    match = re.fullmatch(r"tgs-\w+-k(\d+)-(.+)", config)
    if match:
        return (2 if match.group(2).startswith("g") else 1, "", int(match.group(1)), 0.0, match.group(2))
    return (3, "", 0, 0.0, config)


def classify(row, index, tau):
    """Return (class, details) for one image."""
    if row.get("safety_flag"):
        return "safety-flagged", {}
    if not row["faces"]:
        return "no face", {}
    cols = [index[s] for s in row["subjects"]]
    sims = np.array([[f["sims"][c] for c in cols] for f in row["faces"]])
    hits = sims >= tau
    if len(cols) == 1:
        n = int(hits[:, 0].sum())
        return ("duplicated" if n >= 2 else "recognized" if n == 1 else "unrecognized"), {}
    match = greedy(sims)
    found = [m >= 0 and hits[m, j] for j, m in enumerate(match)]
    if all(found):
        a, b = match
        return "both present", dict(leakage=float((sims[a, 1] + sims[b, 0]) / 2))
    if not any(found):
        return "neither", {}
    k = found.index(True)
    details = dict(missing_slot=1 - k)
    if hits.all(axis=1).any():
        return "merged", details
    if hits[:, k].sum() >= 2:
        return "duplicated", details
    if len(row["faces"]) >= 2:
        return "one missing: other unrecognizable", details
    return "one missing: other not drawn", details


def face_area(row, n):
    """Share of the image covered by the n largest detected faces (n = number of subjects)."""
    return float(sum(sorted((f["area"] for f in row["faces"]), reverse=True)[:n]))


def boot(indicators, rng):
    """Means and 95% case-bootstrap intervals of each column."""
    x = np.asarray(indicators, dtype=float)
    idx = rng.integers(0, len(x), size=(B, len(x)))
    stats = x[idx].mean(axis=1)
    return x.mean(0), np.percentile(stats, 2.5, axis=0), np.percentile(stats, 97.5, axis=0)


def analyze(data, index, out, reference=None, drop_flagged=False, calibrate_on=None, figures=True, tau=None):
    rng = np.random.default_rng(0)
    rng_area = np.random.default_rng(1)  # its own stream, so adding face area left the class intervals unchanged
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    keys = set.intersection(*(set(rows) for rows in data.values()))
    if drop_flagged:
        keys = {k for k in keys if not any(data[c][k].get("safety_flag") for c in data)}
    keys = sorted(keys)
    configs = sorted(data)
    if tau is None:
        cal_configs = [calibrate_on] if calibrate_on else configs
        tau, eer, n_cal = calibrate([data[c][k] for c in cal_configs for k in keys], index)
    else:  # a threshold fixed elsewhere, so separate analyses classify alike
        eer, n_cal = None, 0
    reference = reference if reference in data else None

    labels = {c: {k: classify(data[c][k], index, tau) for k in keys} for c in configs}
    summary, paired = [], []
    for split, classes in (("pair", PAIR_CLASSES), ("single", SINGLE_CLASSES)):
        n_subjects = 2 if split == "pair" else 1
        ks = [k for k in keys if len(data[configs[0]][k]["subjects"]) == n_subjects]
        if not ks:
            continue
        onehot = {c: np.array([[labels[c][k][0] == cl for cl in classes] for k in ks]) for c in configs}
        unflagged = [k for k in ks if not any(data[c][k].get("safety_flag") for c in configs)]
        area = {c: np.array([[face_area(data[c][k], n_subjects)] for k in unflagged]) for c in configs}
        for c in configs:
            mean, lo, hi = boot(onehot[c], rng)
            row = dict(config=c, split=split, n=len(ks))
            for j, cl in enumerate(classes):
                row.update({cl: mean[j], f"{cl} lo": lo[j], f"{cl} hi": hi[j]})
            if split == "pair":
                leak = [labels[c][k][1]["leakage"] for k in ks if "leakage" in labels[c][k][1]]
                slots = [labels[c][k][1]["missing_slot"] for k in ks if "missing_slot" in labels[c][k][1]]
                row.update(leakage=float(np.mean(leak)) if leak else float("nan"),
                           missing_first=slots.count(0), missing_second=slots.count(1))
            if unflagged:
                a_mean, a_lo, a_hi = boot(area[c], rng_area)
                row.update({"face area": a_mean[0], "face area lo": a_lo[0], "face area hi": a_hi[0],
                            "face area n": len(unflagged)})
            summary.append(row)
            if reference and c != reference:
                d_mean, d_lo, d_hi = boot(onehot[c].astype(float) - onehot[reference], rng)
                for j, cl in enumerate(classes):
                    paired.append(dict(config=c, baseline=reference, split=split, cls=cl,
                                       diff=d_mean[j], lo=d_lo[j], hi=d_hi[j]))
                if unflagged:
                    d_mean, d_lo, d_hi = boot(area[c] - area[reference], rng_area)
                    paired.append(dict(config=c, baseline=reference, split=split, cls="face area",
                                       diff=d_mean[0], lo=d_lo[0], hi=d_hi[0]))
    write_csv(out / "failures.csv", summary)
    write_csv(out / "failures_paired.csv", paired)
    figs = plot(summary, out) if figures else []
    (out / "failures.md").write_text(report(summary, paired, tau, eer, n_cal, len(keys), drop_flagged, figs))
    return summary, paired, tau


def write_csv(path, rows):
    if not rows:
        return
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def pct(r, cl):
    return f"{100 * r[cl]:.1f} [{100 * r[f'{cl} lo']:.1f}, {100 * r[f'{cl} hi']:.1f}]"


def report(summary, paired, tau, eer, n_cal, n_cases, drop_flagged, figs):
    source = (f"the equal-error point on {n_cal} single-subject images (EER {100 * eer:.1f}%)" if eer is not None
              else "fixed in advance")
    L = ["# Who is in the picture: failure modes", "",
         f"A face counts as a subject at FaceNet similarity ≥ **τ = {tau:.3f}**, {source}. "
         f"{n_cases} cases per configuration; "
         + ("cases flagged in any configuration are dropped." if drop_flagged else
            "safety-flagged images are their own class.") + " Cells are % of images with 95% case-bootstrap "
         "intervals. Face area is the % of the image covered by the largest detected face (the two largest "
         "for two subjects), over cases flagged in no configuration.", ""]
    for f in figs:
        L += [f"![Failure modes]({f})", ""]
    for split, classes in (("pair", PAIR_CLASSES), ("single", SINGLE_CLASSES)):
        rows = [r for r in summary if r["split"] == split]
        if not rows:
            continue
        L += [f"## {'Two subjects' if split == 'pair' else 'One subject'}", "",
              "| Configuration | " + " | ".join(classes) + " | Face area"
              + (" | Leakage | Missing 1st / 2nd |" if split == "pair" else " |"),
              "|---|" + "---:|" * (len(classes) + (3 if split == "pair" else 1))]
        for r in rows:
            cells = " | ".join(pct(r, cl) for cl in classes + ("face area",)) if "face area" in r else \
                " | ".join(pct(r, cl) for cl in classes) + " | –"
            extra = f" | {r['leakage']:.3f} | {r['missing_first']} / {r['missing_second']} |" if split == "pair" else " |"
            L.append(f"| `{r['config']}` | {cells}{extra}")
        L.append("")
    if paired:
        L += ["## Paired differences from the reference", "",
              "Percentage points (of images, or of image area for face area), configuration minus reference "
              "on identical cases. Only intervals that exclude zero are listed.", "", "| Configuration | Split | Class | Δ (pp) |", "|---|---|---|---:|"]
        for p in paired:
            if p["lo"] > 0 or p["hi"] < 0:
                L.append(f"| `{p['config']}` | {p['split']} | {p['cls']} | {100 * p['diff']:+.1f} "
                         f"[{100 * p['lo']:+.1f}, {100 * p['hi']:+.1f}] |")
        L.append("")
    return "\n".join(L) + "\n"


# Chart classes fold the table's eight; colors follow the class in both panels.
# Reference palette slots 1-5 in order (dataviz skill), validated for both stacks.
CHART = (("all present", "#2a78d6"), ("one missing", "#eb6834"), ("duplicated", "#1baf7a"),
         ("merged", "#eda100"), ("none recognizable", "#e87ba4"))
GROUPS = {
    "pair": {"all present": ["both present"],
             "one missing": ["one missing: other unrecognizable", "one missing: other not drawn"],
             "duplicated": ["duplicated"], "merged": ["merged"],
             "none recognizable": ["neither", "no face", "safety-flagged"]},
    "single": {"all present": ["recognized"], "duplicated": ["duplicated"],
               "none recognizable": ["unrecognized", "no face", "safety-flagged"]},
}
INK, SECONDARY, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"


def plot(summary, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    splits = [s for s in ("pair", "single") if any(r["split"] == s for r in summary)]
    configs = sorted({r["config"] for r in summary}, key=config_order)
    fig, axes = plt.subplots(1, len(splits), figsize=(5.2 * len(splits), 0.34 * len(configs) + 1.5),
                             squeeze=False, sharey=True, facecolor=SURFACE)
    for ax, split in zip(axes[0], splits):
        rows = {r["config"]: r for r in summary if r["split"] == split}
        for y, c in enumerate(configs):
            left = 0.0
            for name, color in CHART:
                if name not in GROUPS[split]:
                    continue
                width = sum(rows[c][cl] for cl in GROUPS[split][name])
                ax.barh(y, width, left=left, height=0.64, color=color, edgecolor=SURFACE, linewidth=1.0)
                if name == "all present" and width >= 0.1:
                    ax.text(left + 0.012, y, f"{100 * width:.0f}%", va="center", ha="left",
                            color="white", fontsize=8)
                left += width
        ax.set_facecolor(SURFACE)
        ax.set_xlim(0, 1)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
        ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
        ax.set_ylim(len(configs) - 0.5, -0.5)  # first configuration on top; panels share y
        ax.set_yticks(range(len(configs)))
        ax.set_yticklabels([config_label(c) for c in configs], fontsize=8)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SECONDARY, labelsize=8, length=0)
        for side in ("top", "right", "left", "bottom"):
            ax.spines[side].set_visible(False)
        n = next(iter(rows.values()))["n"]
        ax.set_title(f"{'Two subjects' if split == 'pair' else 'One subject'} ({n} cases)",
                     loc="left", color=INK, fontsize=10, fontweight="bold")
    fig.legend([Patch(color=c) for _, c in CHART], [n for n, _ in CHART], loc="lower center",
               ncol=len(CHART), frameon=False, fontsize=8.5, labelcolor=SECONDARY)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    path = out / "failures.png"
    fig.savefig(path, dpi=180, facecolor=SURFACE)
    plt.close(fig)
    return [path.name]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--faces", required=True, type=Path, help="Output directory of evaluation.faces")
    p.add_argument("--out", type=Path, default=Path("reports/failures"))
    p.add_argument("--reference", help="Configuration for paired differences")
    p.add_argument("--calibrate-on", help="Configuration whose single-subject images set tau (default: all)")
    p.add_argument("--tau", type=float, help="Use this threshold instead of calibrating")
    p.add_argument("--drop-flagged", action="store_true")
    p.add_argument("--configs", nargs="*", help="Only these configurations (default: every record file)")
    p.add_argument("--no-figures", action="store_true")
    args = p.parse_args()
    data, index = load(args.faces)
    if args.configs:
        missing = set(args.configs) - set(data)
        if missing:
            p.error(f"No face records for {sorted(missing)}")
        data = {c: data[c] for c in args.configs}
    _, _, tau = analyze(data, index, args.out, args.reference, args.drop_flagged, args.calibrate_on,
                        figures=not args.no_figures, tau=args.tau)
    print(f"tau = {tau:.3f}; wrote {args.out}/failures.md")


if __name__ == "__main__":
    main()
