"""Summarize a gain-schedule ablation scored by evaluation.score.

For every configuration and split (one subject, two subjects) it reports identity
(FaceNet) and prompt alignment (CLIP) with 95% case-bootstrap intervals, the
two-face rate and the safety-flag rate, then paired differences against
baseline (c) (same NFE, same GPU) and baseline (d) (CFG, twice the NFE).
Following evaluation.analyze, the quality means drop every case flagged in any
configuration; flag rates are reported separately because strong gains trip the
checker systematically. The figure plots identity against prompt alignment, the
identity-editability frontier the proposal asks for.

Usage: python -m experiments.ablation --scores <eval>/scores --out reports/ablation
"""
import argparse
import json
from pathlib import Path

import matplotlib
import matplotlib.transforms
import numpy as np

matplotlib.use("Agg")

from evaluation.analyze import boot_mean, load, write_csv

METRICS = ("identity", "clip_text")
SPLITS = {1: "single", 2: "pair"}


def short(config):
    """'tgs-lcm-k4-k1.5_v0.75' -> 'k1.5_v0.75'; baselines keep a readable stem."""
    if config.startswith("tgs-"):
        return config.split("-", 3)[3]
    return {"c": "(c) no CFG", "d": "(d) CFG"}.get(config[0], config.split("-")[0]) + \
        (f" {config.split('-')[3][3:]}" if config[0] == "d" else "")


def references(configs):
    """The baselines to pair against: the (c) and (d) runs at this K, (c) first."""
    refs = [next((c for c in sorted(configs) if c.startswith(m + "-")), None) for m in "cd"]
    return [r for r in refs if r]


def steps(configs):
    found = {c.split("-")[2] for c in configs if len(c.split("-")) > 2 and c.split("-")[2].startswith("k")}
    return ", ".join(sorted(k[1:] for k in found))


def kind(config, schedules=None):
    """Baseline, TGS-K or TGS-2K. With the schedule definitions ({name: gains}) the gains decide:
    one number per step is a shared gain, a (key, value) pair per step is TGS-2K. Without them,
    fall back to the naming convention of the hand-set ablation (shared-gain names start with g)."""
    if not config.startswith("tgs-"):
        return "baseline"
    name = config.split("-", 3)[3]
    gains = (schedules or {}).get(name)
    if gains is not None:
        return "key/value gains (TGS-2K)" if any(isinstance(g, list) for g in gains) else "shared gain (TGS-K)"
    return "shared gain (TGS-K)" if name.startswith("g") else "key/value gains (TGS-2K)"


def read_schedules(paths):
    """{name: gains} from schedule files in the tgs.run --schedules format."""
    return {s["name"]: s["gains"] for path in paths for s in json.loads(Path(path).read_text())}


def summarize(data, schedules=None):
    rng = np.random.default_rng(0)
    keys = set.intersection(*(set(rows) for rows in data.values()))
    configs = sorted(data)
    flagged = {k for k in keys if any(data[c][k]["safety_flag"] for c in configs)}
    matched = sorted(keys - flagged)
    any_cfg = configs[0]
    summary, paired = [], []
    for s, split in SPLITS.items():
        ks = [k for k in matched if data[any_cfg][k]["n_subjects"] == s]
        all_ks = [k for k in keys if data[any_cfg][k]["n_subjects"] == s]
        if not ks:
            continue
        for c in configs:
            rows = [data[c][k] for k in ks]
            entry = dict(config=c, short=short(c), kind=kind(c, schedules), split=split, n=len(ks),
                         nfe=rows[0]["nfe"], face_rate=float(np.mean([r["faces"] >= s for r in rows])),
                         flag_rate=float(np.mean([bool(data[c][k]["safety_flag"]) for k in all_ks])))
            for m in METRICS:
                mean, lo, hi = boot_mean([r[m] for r in rows], rng)
                entry.update({m: mean, f"{m}_lo": lo, f"{m}_hi": hi})
            summary.append(entry)
            for ref in references(configs):
                if c != ref:
                    row = dict(config=c, baseline=ref, split=split, n=len(ks))
                    for m in METRICS:
                        mean, lo, hi = boot_mean([data[c][k][m] - data[ref][k][m] for k in ks], rng)
                        row.update({f"d_{m}": mean, f"d_{m}_lo": lo, f"d_{m}_hi": hi})
                    paired.append(row)
    return summary, paired, dict(cases=len(keys), flagged=len(flagged), steps=steps(configs),
                                 references=references(configs))


def verdict(lo, hi):
    return "higher" if lo > 0 else "lower" if hi < 0 else "no difference"


def report(summary, paired, counts, figs):
    L = [f"# Gain-schedule ablation (K = {counts['steps']}, LCM-LoRA, one pass per step)", "",
         f"{counts['cases']} cases per configuration; {counts['flagged']} flagged in at least one configuration "
         "are dropped from the quality means (flag rates are over all cases). Intervals are 95% case "
         "bootstraps; differences are paired on identical cases.", ""]
    for f in figs:
        L += [f"![Identity against prompt alignment]({f})", ""]
    for split in SPLITS.values():
        rows = [r for r in summary if r["split"] == split]
        if not rows:
            continue
        L += [f"## {'One subject' if split == 'single' else 'Two subjects'} ({rows[0]['n']} cases)", "",
              "| Configuration | NFE | Identity | Prompt alignment | Faces found | Flagged |",
              "|---|---:|---:|---:|---:|---:|"]
        for r in rows:
            L.append(f"| `{r['config']}` | {r['nfe']} | {r['identity']:.3f} [{r['identity_lo']:.3f}, "
                     f"{r['identity_hi']:.3f}] | {r['clip_text']:.3f} [{r['clip_text_lo']:.3f}, "
                     f"{r['clip_text_hi']:.3f}] | {100 * r['face_rate']:.1f}% | {100 * r['flag_rate']:.1f}% |")
        L.append("")
    for ref in counts["references"]:
        rows = [p for p in paired if p["baseline"] == ref]
        if not rows:
            continue
        L += [f"## Paired differences from `{ref}`", "", "| Configuration | Split | Δ identity | Δ prompt alignment |",
              "|---|---|---:|---:|"]
        for p in rows:
            L.append(f"| `{p['config']}` | {p['split']} | {p['d_identity']:+.3f} [{p['d_identity_lo']:+.3f}, "
                     f"{p['d_identity_hi']:+.3f}] ({verdict(p['d_identity_lo'], p['d_identity_hi'])}) | "
                     f"{p['d_clip_text']:+.3f} [{p['d_clip_text_lo']:+.3f}, {p['d_clip_text_hi']:+.3f}] "
                     f"({verdict(p['d_clip_text_lo'], p['d_clip_text_hi'])}) |")
        L.append("")
    return "\n".join(L) + "\n"


# Reference palette slots 1-3 (dataviz skill): the first three validate for scatter (all pairs).
KIND_COLORS = {"baseline": "#2a78d6", "key/value gains (TGS-2K)": "#eb6834", "shared gain (TGS-K)": "#1baf7a"}
KIND_MARKERS = {"baseline": "D", "key/value gains (TGS-2K)": "o", "shared gain (TGS-K)": "s"}


def place_labels(ax, points, labels, color):
    """Greedy direct labels: each takes the first of a few offsets that clears every marker and label so far."""
    renderer = ax.figure.canvas.get_renderer()
    taken = []
    for x, y in points:
        px, py = ax.transData.transform((x, y))
        taken.append(matplotlib.transforms.Bbox.from_extents(px - 6, py - 6, px + 6, py + 6))
    offsets = [(6, 4, "left", "bottom"), (6, -4, "left", "top"), (-6, 4, "right", "bottom"),
               (-6, -4, "right", "top"), (0, 9, "center", "bottom"), (0, -9, "center", "top")]
    for (x, y), label in zip(points, labels):
        for dx, dy, ha, va in offsets:
            text = ax.annotate(label, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                               fontsize=7.5, color=color)
            box = text.get_window_extent(renderer)
            if not any(box.overlaps(t) for t in taken) or (dx, dy) == offsets[-1][:2]:
                taken.append(box)
                break
            text.remove()


def plot(summary, out):
    import matplotlib.pyplot as plt

    ink, secondary, grid, surface = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"
    splits = [s for s in SPLITS.values() if any(r["split"] == s for r in summary)]
    fig, axes = plt.subplots(1, len(splits), figsize=(5.4 * len(splits), 4.6), squeeze=False, facecolor=surface)
    for ax, split in zip(axes[0], splits):
        rows = [r for r in summary if r["split"] == split]
        for r in rows:
            color = KIND_COLORS[r["kind"]]
            ax.errorbar(r["clip_text"], r["identity"],
                        xerr=[[r["clip_text"] - r["clip_text_lo"]], [r["clip_text_hi"] - r["clip_text"]]],
                        yerr=[[r["identity"] - r["identity_lo"]], [r["identity_hi"] - r["identity"]]],
                        fmt=KIND_MARKERS[r["kind"]], ms=7, color=color, mec=surface, mew=1.5,
                        elinewidth=1, capsize=0, zorder=3)
        ax.set_facecolor(surface)
        ax.grid(True, color=grid, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=secondary, labelsize=8, length=0)
        for side in ("top", "right", "left", "bottom"):
            ax.spines[side].set_visible(False)
        ax.set_xlabel("Prompt alignment (CLIP)", color=secondary, fontsize=9)
        ax.set_ylabel("Identity (FaceNet)", color=secondary, fontsize=9)
        ax.set_title("One subject" if split == "single" else "Two subjects (weaker subject)",
                     loc="left", color=ink, fontsize=10, fontweight="bold")
    handles = [plt.Line2D([], [], marker=KIND_MARKERS[k], ls="none", color=c, mec=surface, ms=7)
               for k, c in KIND_COLORS.items()]
    fig.legend(handles, list(KIND_COLORS), loc="lower center", ncol=3, frameon=False, fontsize=8.5,
               labelcolor=secondary)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    for ax, split in zip(axes[0], splits):  # after layout, so label boxes are final
        rows = [r for r in summary if r["split"] == split]
        place_labels(ax, [(r["clip_text"], r["identity"]) for r in rows], [r["short"] for r in rows], secondary)
    path = out / "identity_vs_alignment.png"
    fig.savefig(path, dpi=180, facecolor=surface)
    plt.close(fig)
    return [path.name]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scores", required=True, type=Path)
    p.add_argument("--out", type=Path, default=Path("reports/ablation"))
    p.add_argument("--configs", nargs="*", help="Only these configurations (default: every score file)")
    p.add_argument("--schedules", nargs="*", default=[], type=Path,
                   help="Schedule files, so each TGS configuration is labeled by its gains rather than its name")
    p.add_argument("--no-figures", action="store_true")
    args = p.parse_args()
    data = load(args.scores)
    if args.configs:
        missing = set(args.configs) - set(data)
        if missing:
            p.error(f"No scores for {sorted(missing)}")
        data = {c: data[c] for c in args.configs}
    args.out.mkdir(parents=True, exist_ok=True)
    summary, paired, counts = summarize(data, read_schedules(args.schedules))
    write_csv(args.out / "summary.csv", summary)
    write_csv(args.out / "paired.csv", paired)
    figs = plot(summary, args.out) if summary and not args.no_figures else []
    (args.out / "ablation.md").write_text(report(summary, paired, counts, figs))
    (args.out / "counts.json").write_text(json.dumps(counts) + "\n")
    print(f"Wrote {args.out}/ablation.md")


if __name__ == "__main__":
    main()
