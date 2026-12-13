"""Check the switch-timing predictions in individual_reports/ray/switch_predictions.md against the K = 3, 5 and 6 runs.

The predictions were written before the runs. Each gives a range for how often the second person in a
two-person image is not drawn at all; a prediction is confirmed when the observed rate falls inside its range.
Two sharper predictions are checked as well: K = 3 (c) and K = 6 delay2 switch at the same timestep, so their
rates should agree within 2 points, and K = 5 delay2 switches late enough (t = 599) that more than 10% of its
two-person images should draw the other person unrecognizably.

It reads the failures.csv tables evaluation.failures wrote for each run, so it needs no images or GPU.

  python -m experiments.switch_check --reports reports/dec3 --out reports/dec3
"""
import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from experiments.poster_figures import BLUE, BLUE_BAND, INK, ORANGE, SECONDARY, SURFACE, paper, save  # noqa: E402

NOT_DRAWN, UNRECOGNIZABLE = "one missing: other not drawn", "one missing: other unrecognizable"
# K, run folder, configuration, gains, timestep from which identity is fully on, predicted range in percent.
PREDICTIONS = (
    (3, "k3", "c-lcm-k3-cfg1-delay1", "0, 1, 1", 679, (3, 7)),
    (3, "k3", "tgs-lcm-k3-delay0", "1, 1, 1", 999, (1, 3)),
    (3, "k3", "tgs-lcm-k3-soft0.5", "0.5, 1, 1", 679, (0, 4)),
    (5, "k5", "c-lcm-k5-cfg1-delay1", "0, 1, 1, 1, 1", 799, (9, 15)),
    (5, "k5", "tgs-lcm-k5-delay2", "0, 0, 1, 1, 1", 599, (1, 5)),
    (5, "k5", "tgs-lcm-k5-soft0.5", "0.5, 1, 1, 1, 1", 799, (4, 9)),
    (5, "k5", "tgs-lcm-k5-soft0.5x2", "0.5, 0.5, 1, 1, 1", 599, (0, 4)),
    (6, "k6", "c-lcm-k6-cfg1-delay1", "0, 1, 1, 1, 1, 1", 839, (12, 18)),
    (6, "k6", "tgs-lcm-k6-delay2", "0, 0, 1, 1, 1, 1", 679, (3, 7)),
    (6, "k6", "tgs-lcm-k6-soft0.5", "0.5, 1, 1, 1, 1, 1", 839, (5, 10)),
    (6, "k6", "tgs-lcm-k6-soft0.5x2", "0.5, 0.5, 1, 1, 1, 1", 679, (0, 4)),
)
SAME_SWITCH = ("c-lcm-k3-cfg1-delay1", "tgs-lcm-k6-delay2", 2.0)  # both switch at t = 679: within 2 points
LATE_SWITCH = ("tgs-lcm-k5-delay2", 10.0)  # t = 599: unrecognizable above 10%


def pair_rows(path):
    """Two-person rows of one failures.csv, by configuration."""
    with open(path, newline="") as f:
        return {r["config"]: r for r in csv.DictReader(f) if r["split"] == "pair"}


def rate(row, column):
    """(mean, low, high) of one failure column, in percent."""
    return tuple(100 * float(row[column + s]) for s in ("", " lo", " hi"))


def check(reports):
    """One dict per prediction with what was observed; runs not yet available are left out."""
    tables, results = {}, []
    for k, folder, config, gains, switch, (lo, hi) in PREDICTIONS:
        path = reports / folder / "failures.csv"
        if not path.exists():
            continue
        tables.setdefault(path, pair_rows(path))
        row = tables[path].get(config)
        if row is None:
            continue
        observed = rate(row, NOT_DRAWN)
        results.append(dict(k=k, config=config, gains=gains, switch=switch, predicted=(lo, hi), observed=observed,
                            unrecognizable=rate(row, UNRECOGNIZABLE), hit=lo <= observed[0] <= hi))
    return results


def sharp(results):
    """The two sharper predictions, as (statement, observed, confirmed) where both runs are available."""
    by = {r["config"]: r for r in results}
    out = []
    a, b, gap = SAME_SWITCH
    if a in by and b in by:
        diff = by[a]["observed"][0] - by[b]["observed"][0]
        out.append((f"K = 3 (c) and K = 6 delay2 (both switch at t = 679) agree within {gap:g} points on not drawn",
                    f"{by[a]['observed'][0]:.1f}% vs {by[b]['observed'][0]:.1f}% (gap {abs(diff):.1f})", abs(diff) <= gap))
    config, floor = LATE_SWITCH
    if config in by:
        u = by[config]["unrecognizable"][0]
        out.append((f"K = 5 delay2 (t = 599) draws the other person unrecognizably in more than {floor:g}% of images",
                    f"{u:.1f}%", u > floor))
    return out


def markdown(results, sharp_rows):
    hits = sum(r["hit"] for r in results)
    lines = ["# Switch-timing predictions against the runs", "",
             "Predictions from [switch_predictions.md](../switch_predictions.md), written before the runs. Rates are "
             "over all two-person cases; intervals are 95% case bootstraps. A prediction is confirmed when the "
             "observed rate falls inside its range.", "",
             f"**{hits} of {len(results)} range predictions confirmed.**", "",
             "| K | Gains | Full identity from | Predicted not drawn | Observed not drawn | Unrecognizable | Result |",
             "|---:|---|---:|---:|---:|---:|---|"]
    for r in results:
        lo, hi = r["predicted"]
        m, a, b = r["observed"]
        u = r["unrecognizable"][0]
        rng = f"≤ {hi:g}%" if lo == 0 else f"{lo:g}–{hi:g}%"
        verdict = "inside" if r["hit"] else f"outside ({m - hi:+.1f} points)" if m > hi else f"outside ({m - lo:+.1f} points)"
        lines.append(f"| {r['k']} | {r['gains']} | {r['switch']} | {rng} | {m:.1f}% [{a:.1f}, {b:.1f}] | {u:.1f}% | "
                     f"{verdict} |")
    if sharp_rows:
        lines += ["", "| Sharper prediction | Observed | Result |", "|---|---|---|"]
        lines += [f"| {s} | {o} | {'confirmed' if ok else 'not confirmed'} |" for s, o, ok in sharp_rows]
    return "\n".join(lines) + "\n"


def figure(results, out):
    n = len(results)
    fig, ax = plt.subplots(figsize=(7.6, 0.42 * n + 1.3), facecolor=SURFACE)
    paper(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#d9d9d9", linewidth=0.6, linestyle="--")
    ys = list(range(n))[::-1]
    top = max(max(r["observed"][2], r["predicted"][1]) for r in results)
    for y, r in zip(ys, results):
        lo, hi = r["predicted"]
        ax.add_patch(Rectangle((lo, y - 0.3), hi - lo, 0.6, facecolor=BLUE_BAND, edgecolor=BLUE, linewidth=0.9,
                               zorder=1))
        m, a, b = r["observed"]
        color = INK if r["hit"] else ORANGE
        ax.plot([a, b], [y, y], color=color, linewidth=1.3, zorder=3)
        ax.plot([m], [y], marker="o", markersize=7, markerfacecolor=color, markeredgecolor=INK, markeredgewidth=0.7,
                zorder=4)
        ax.annotate("inside" if r["hit"] else "outside", (top * 1.08, y), ha="left", va="center", fontsize=9.5,
                    color=INK if r["hit"] else SECONDARY, fontweight="bold" if r["hit"] else "normal")
    # A rule between step counts.
    for y in [ys[i] + 0.5 for i in range(1, n) if results[i]["k"] != results[i - 1]["k"]]:
        ax.axhline(y, color="#bbbbbb", linewidth=0.6)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"K = {r['k']}:  {r['gains']}   (t = {r['switch']})" for r in results], fontsize=9.5)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlim(0, top * 1.25)
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5 if top > 12 else 2))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.set_xlabel("Second person not drawn, two-person images")
    ax.plot([], [], marker="s", markersize=9, linestyle="none", markerfacecolor=BLUE_BAND, markeredgecolor=BLUE,
            label="predicted range (written before the runs)")
    ax.plot([], [], marker="o", markersize=7, linestyle="none", markerfacecolor=INK, markeredgecolor=INK,
            label="observed, 95% interval")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9, borderaxespad=0.2,
              handletextpad=0.3, columnspacing=1.2)
    hits = sum(r["hit"] for r in results)
    ax.set_title(f"Timing predictions: {hits} of {n} inside the predicted range", pad=24)
    fig.tight_layout()
    save(fig, out, "switch_check")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--reports", type=Path, default=Path("reports/dec3"), help="Folder holding k3/, k5/ and k6/")
    p.add_argument("--out", type=Path, default=Path("reports/dec3"))
    args = p.parse_args()
    results = check(args.reports)
    if not results:
        raise SystemExit(f"No K = 3, 5 or 6 failure tables under {args.reports}")
    sharp_rows = sharp(results)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "switch_check.md").write_text(markdown(results, sharp_rows))
    figure(results, args.out)
    print((args.out / "switch_check.md").read_text())


if __name__ == "__main__":
    main()
