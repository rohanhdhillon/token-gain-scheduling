"""When identity switches on: who is in a two-subject image, against the timestep of the switch.

Every schedule here is binary (text only, then full identity; shared gains, no guidance) at K = 2, 4, 6
or 8 LCM steps. Each one's both-present, not-drawn and unrecognizable rates sit at the timestep where
identity switches on, so step counts that switch at the same timestep share a position, and 999 means
identity from the first step. It reads the tables evaluation.failures wrote for each run, so it needs no
images or GPU.

  python -m experiments.switch_time --reports reports --out reports/switch_time.png
"""
import argparse
from collections import defaultdict
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# diffusers' LCMScheduler timesteps for K steps, as recorded with every image.
TIMESTEPS = {2: (999, 499), 3: (999, 679, 339), 4: (999, 759, 499, 259), 5: (999, 799, 599, 399, 199),
             6: (999, 839, 679, 499, 339, 179), 8: (999, 879, 759, 639, 499, 379, 259, 139)}
# K, report folder, configuration, text-only steps before identity switches on. The K = 6 point is Rohan's
# A6000 baseline run, which reproduces the H100 runs' K = 4 and 8 binary delays within 0.4 points.
POINTS = (
    (2, "k2", "c-lcm-k2-cfg1-delay0", 0), (2, "k2", "tgs-lcm-k2-delay1", 1),
    (4, "delay", "tgs-lcm-k4-nodelay", 0), (4, "delay", "c-lcm-k4-cfg1-delay1", 1),
    (4, "delay", "tgs-lcm-k4-delay2", 2),
    (6, "baselines", "c-lcm-k6-cfg1-delay1", 1),
    (8, "k8", "tgs-lcm-k8-delay1", 1), (8, "k8", "c-lcm-k8-cfg1-delay2", 2), (8, "k8", "tgs-lcm-k8-delay3", 3),
)
# Runs whose rates were predicted before they ran (individual_reports/ray/switch_predictions.md), drawn hollow when their
# tables exist. The gray guide line stays fitted to POINTS alone, so these test it.
PREDICTED = (
    (3, "dec3/k3", "c-lcm-k3-cfg1-delay1", 1), (3, "dec3/k3", "tgs-lcm-k3-delay0", 0),
    (5, "dec3/k5", "c-lcm-k5-cfg1-delay1", 1), (5, "dec3/k5", "tgs-lcm-k5-delay2", 2),
    (6, "dec3/k6", "c-lcm-k6-cfg1-delay1", 1), (6, "dec3/k6", "tgs-lcm-k6-delay2", 2),
)
PANELS = (("Both people present", "both present"),
          ("Other person not drawn", "one missing: other not drawn"),
          ("Other person drawn unrecognizably", "one missing: other unrecognizable"))
# Ordinal blue ramp (reference palette steps 250 to 700) with a marker shape per K as a second cue.
STYLE = {2: ("#86b6ef", "s"), 3: ("#5f9eea", "v"), 4: ("#3987e5", "o"), 5: ("#2a72c8", "P"),
         6: ("#1c5cab", "^"), 8: ("#0d366b", "D")}
INK, SECONDARY, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"
DODGE = 10  # timesteps between points that share a switch, so neither hides the other


def pairs(path):
    """Two-subject rows of a failures.csv, by configuration."""
    with open(path, newline="") as f:
        return {r["config"]: r for r in csv.DictReader(f) if r["split"] == "pair"}


def load(reports):
    """One dict per point: K, switch timestep, configuration, whether it was predicted before it ran, and
    {column: (mean, low, high)} in percent. Every point in POINTS must exist; predicted ones are optional."""
    tables, points = {}, []
    for predicted, group in ((False, POINTS), (True, PREDICTED)):
        for k, folder, config, text_steps in group:
            path = reports / folder / "failures.csv"
            if predicted and not path.exists():
                continue
            if path not in tables:
                tables[path] = pairs(path)
            row = tables[path].get(config)
            if row is None:
                if predicted:
                    continue
                raise SystemExit(f"{config} is missing from {path}")
            stats = {c: tuple(100 * float(row[c + s]) for s in ("", " lo", " hi")) for _, c in PANELS}
            points.append(dict(k=k, t=TIMESTEPS[k][text_steps], config=config, stats=stats, predicted=predicted))
    return points


def positions(points):
    """x for each point: its switch timestep, spread apart (in order of K) where several share one."""
    groups = defaultdict(list)
    for i, p in enumerate(points):
        groups[p["t"]].append(i)
    xs = [0.0] * len(points)
    for t, members in groups.items():
        members.sort(key=lambda i: points[i]["k"])
        for j, i in enumerate(members):
            xs[i] = t + DODGE * ((len(members) - 1) / 2 - j)  # the axis runs from 999 down
    return xs


def plot(points, out):
    fig, axes = plt.subplots(1, len(PANELS), figsize=(13.5, 4.2), facecolor=SURFACE)
    xs = positions(points)
    ticks = sorted({p["t"] for p in points}, reverse=True)
    fitted = sorted({p["t"] for p in points if not p["predicted"]}, reverse=True)
    for ax, (title, column) in zip(axes, PANELS):
        means = [p["stats"][column][0] for p in points]
        # Guide line: the mean of the step counts that switch at each timestep, over the runs the rule was
        # read from (not the predicted ones).
        ax.plot(fitted, [sum(m for m, p in zip(means, points) if p["t"] == t and not p["predicted"]) /
                         sum(p["t"] == t and not p["predicted"] for p in points) for t in fitted],
                color=MUTED, linewidth=1, zorder=1)
        labelled = set()
        for k, (color, marker) in STYLE.items():
            for predicted in (False, True):
                idx = [i for i, p in enumerate(points) if p["k"] == k and p["predicted"] == predicted]
                if not idx:
                    continue
                stats = [points[i]["stats"][column] for i in idx]
                ax.vlines([xs[i] for i in idx], [s[1] for s in stats], [s[2] for s in stats], color=color,
                          linewidth=1.2, zorder=2)
                face = dict(markerfacecolor=SURFACE, markeredgecolor=color, markeredgewidth=1.8) if predicted \
                    else dict(color=color, markeredgecolor=SURFACE, markeredgewidth=1.5)
                label = None if k in labelled else f"K = {k}" + (" (A6000 run)" if k == 6 and not predicted else "")
                labelled.add(k)
                ax.plot([xs[i] for i in idx], [s[0] for s in stats], linestyle="none", marker=marker, markersize=8,
                        zorder=3, label=label, **face)
        for i, above in ((max(range(len(means)), key=means.__getitem__), True),
                         (min(range(len(means)), key=means.__getitem__), False)):
            lo, hi = points[i]["stats"][column][1:]
            ax.annotate(f"{means[i]:.1f}%", (xs[i], hi if above else lo), xytext=(0, 4 if above else -4),
                        textcoords="offset points", ha="center", va="bottom" if above else "top",
                        fontsize=8.5, color=INK)
        ax.set_facecolor(SURFACE)
        ax.set_xlim(1040, 460)
        ax.set_xticks(ticks)
        ax.margins(y=0.18)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SECONDARY, labelsize=8, length=0)
        for side in ("top", "right", "left", "bottom"):
            ax.spines[side].set_visible(False)
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=6, steps=[1, 2, 5, 10]))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
        ax.set_title(title, loc="left", color=INK, fontsize=10, fontweight="bold")
    axes[1].legend(loc="upper right", fontsize=8, frameon=False, labelcolor=SECONDARY, handletextpad=0.3)
    note = ". Hollow: runs predicted before they ran (H100)" if any(p["predicted"] for p in points) else ""
    fig.supxlabel("Timestep at which identity switches on, text only before it (999: identity from the first "
                  "step).\nTwo-subject images; gray line: mean at each timestep over the earlier runs" + note,
                  color=SECONDARY, fontsize=9)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=180, facecolor=SURFACE)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--reports", type=Path, default=Path("reports"),
                   help="Folder holding the k2, delay, baselines and k8 failure tables")
    p.add_argument("--out", type=Path, default=Path("reports/switch_time.png"))
    args = p.parse_args()
    plot(load(args.reports), args.out)
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
