"""The first step's identity gain as a dial, at K = 4.

Plots two-subject presence, prompt alignment and face size against the identity gain
of the first step (then 1, 1, 1), with baseline (d) and original FastComposer (a)
as reference lines. It reads the tables that experiments.ablation and
evaluation.failures wrote, so it needs no images or GPU.

  python -m experiments.first_step --delay reports/delay --baselines reports/baselines \\
      --out reports/delay/first_step.png
"""
import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SWEEP = {"c-lcm-k4-cfg1-delay1": 0.0, "tgs-lcm-k4-soft0.25": 0.25, "tgs-lcm-k4-soft0.5": 0.5,
         "tgs-lcm-k4-soft0.75": 0.75, "tgs-lcm-k4-nodelay": 1.0}
ORIGINAL, CFG = "a-pndm-k50-cfg5-delay11", "d-lcm-k4-cfg1.5-delay1"
LABELS = {ORIGINAL: "(a) original, 102 NFE", CFG: "(d) CFG 1.5, 8 NFE"}
# Panel: title, table, column, scale, value format, where each reference label sits (x, ha, va), and
# which labelled points take their value label below the interval, clear of the line and the references.
PANELS = (
    ("Both people present", "failures", "both present", 100, "{:.1f}%",
     {ORIGINAL: (1.0, "right", "bottom"), CFG: (1.0, "right", "top")}, {4}),
    ("Prompt alignment (CLIP)", "summary", "clip_text", 1, "{:.3f}",
     {ORIGINAL: (1.0, "right", "bottom"), CFG: (1.0, "right", "bottom")}, {0, 4}),
    ("Face area, two largest faces", "failures", "face area", 100, "{:.1f}%",
     {ORIGINAL: (0.0, "left", "bottom"), CFG: (0.0, "left", "top")}, set()),
)
# Reference palette slot 1 for the one series; references and text in the neutral inks (dataviz skill).
SERIES, INK, SECONDARY, MUTED, GRID, SURFACE = "#2a78d6", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"


def pairs(path):
    """Two-subject rows of a CSV, by configuration."""
    with open(path, newline="") as f:
        return {r["config"]: r for r in csv.DictReader(f) if r["split"] == "pair"}


def interval(row, column):
    """(mean, low, high); evaluation.failures writes 'col lo', experiments.ablation writes 'col_lo'."""
    lo = row.get(f"{column} lo", row.get(f"{column}_lo"))
    hi = row.get(f"{column} hi", row.get(f"{column}_hi"))
    return float(row[column]), float(lo), float(hi)


def load(delay, baselines):
    """Tables for the sweep and (d) from one run, and for (a) from the baseline run (same cases and seeds)."""
    tables = {"failures": pairs(delay / "failures.csv"), "summary": pairs(delay / "summary.csv")}
    original = {"failures": pairs(baselines / "failures.csv")[ORIGINAL],
                "summary": pairs(baselines / "a6000" / "summary.csv")[ORIGINAL]}
    missing = [c for c in [*SWEEP, CFG] for t in tables.values() if c not in t]
    if missing:
        raise SystemExit(f"Missing configurations: {sorted(set(missing))}")
    return tables, original


def plot(tables, original, out):
    fig, axes = plt.subplots(1, len(PANELS), figsize=(12.5, 3.9), facecolor=SURFACE)
    xs = list(SWEEP.values())
    for ax, (title, table, column, scale, fmt, places, below) in zip(axes, PANELS):
        stats = [[scale * v for v in interval(tables[table][c], column)] for c in SWEEP]
        means = [s[0] for s in stats]
        for (name, row), style in (((ORIGINAL, original[table]), (0, (1, 2))), ((CFG, tables[table][CFG]), (0, (5, 3)))):
            y = scale * interval(row, column)[0]
            ax.axhline(y, color=MUTED, linewidth=1.2, linestyle=style, zorder=1)
            x, ha, va = places[name]
            ax.annotate(f"{LABELS[name]}: {fmt.format(y)}", (x, y), xytext=(0, 3 if va == "bottom" else -3),
                        textcoords="offset points", ha=ha, va=va, fontsize=8, color=SECONDARY)
        ax.vlines(xs, [s[1] for s in stats], [s[2] for s in stats], color=SERIES, linewidth=1.2, zorder=2)
        ax.plot(xs, means, color=SERIES, linewidth=2, marker="o", markersize=8, markeredgecolor=SURFACE,
                markeredgewidth=2, zorder=3)
        for i in (0, 2, 4):  # selective labels: the binary delay, the half gain, no delay
            under = i in below
            ax.annotate(fmt.format(means[i]), (xs[i], stats[i][1 if under else 2]), xytext=(0, -4 if under else 4),
                        textcoords="offset points", ha="center", va="top" if under else "bottom",
                        fontsize=8.5, color=INK)
        ax.set_facecolor(SURFACE)
        ax.set_xlim(-0.1, 1.1)
        ax.set_xticks(xs)
        ax.set_xticklabels(["0\n(c)", "0.25", "0.5", "0.75", "1\nno delay"])
        ax.margins(y=0.18)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SECONDARY, labelsize=8, length=0)
        for side in ("top", "right", "left", "bottom"):
            ax.spines[side].set_visible(False)
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=6, steps=[1, 2, 5, 10]))
        if fmt.endswith("%"):
            ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
        ax.set_title(title, loc="left", color=INK, fontsize=10, fontweight="bold")
    fig.supxlabel("Identity gain in the first step (the other three steps at 1); two-subject images, K = 4",
                  color=SECONDARY, fontsize=9)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=180, facecolor=SURFACE)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--delay", type=Path, default=Path("reports/delay"), help="Tables for the sweep and (d)")
    p.add_argument("--baselines", type=Path, default=Path("reports/baselines"), help="Tables for (a)")
    p.add_argument("--out", type=Path, default=Path("reports/delay/first_step.png"))
    args = p.parse_args()
    plot(*load(args.delay, args.baselines), args.out)
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
