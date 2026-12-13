"""Draft figures for the poster's results section.

  Figure 1  TGS's cost advantages, and identity fidelity against speed for every method.
  Figure 2  Original FastComposer against TGS on the same prompts and seeds.
  Figure 3  What the first step's identity gain does to two-person images.
  Figure 4  The two knobs: the first step's gain and the gain of the last two steps.
  Figure 5  Each schedule's effect against plain LCM, with intervals that resample people.

Figures 1 and 3 read per-image records: evaluation.score output in <eval>/<run>/scores
and evaluation.faces output in <eval>/<run>/faces, for Rohan's A6000 baseline run
("rohan") and the H100 hand-set run ("handset"). Figure 2 and the image strip in
Figure 3 read images copied from the runs into --images, listed in its cases.json.
Captions live outside the figures. --sweep draws Figure 3's charts again from runs with a noise image
per case (tgs.run --noise per-case), as fig3_charts_per_case.

  python -m experiments.poster_figures --eval <eval dir> --images poster/images --out poster
  python -m experiments.poster_figures --figures 3 --sweep <eval>/fresh42 <eval>/orig42 --out poster
"""
import argparse
import csv
import json
from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from evaluation.failures import classify, load as load_faces  # noqa: E402

# Slots 1-3 of the dataviz reference palette, the only ones that stay distinct as all pairs (validated on
# white: CVD dE >= 9.2, normal-vision dE >= 24). Aqua sits below 3:1 against white, so its markers carry dark
# edges and every series is named in a legend. Figure 3's LCM + CFG reference line reuses LCM's aqua, dashed.
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
BLUE_TINT, BLUE_BAND = "#eef4fc", "#e4eefb"
INK, SECONDARY, GRID, SURFACE = "#111111", "#4d4d4d", "#d9d9d9", "#ffffff"
plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 11,
    "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.labelsize": 11.5,
    "xtick.labelsize": 10.5, "ytick.labelsize": 10.5, "axes.edgecolor": INK, "axes.linewidth": 0.9,
    "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
    "xtick.direction": "out", "ytick.direction": "out", "xtick.major.size": 4, "ytick.major.size": 4,
    "xtick.major.width": 0.9, "ytick.major.width": 0.9, "legend.frameon": True, "legend.fancybox": False,
    "legend.edgecolor": "#999999", "legend.framealpha": 1, "legend.fontsize": 10, "pdf.fonttype": 42,
    "savefig.dpi": 300,
})

ORIGINAL = "a-pndm-k50-cfg5-delay11"
PLAIN, CFG = "c-lcm-k4-cfg1-delay1", "d-lcm-k4-cfg1.5-delay1"
TGS = "tgs-lcm-k4-soft0.5"  # gains [0.5, 1, 1, 1]
FAMILIES = (  # Figure 1's baselines: legend label, style, configurations (LCM + CFG is left out on purpose)
    ("DPM-Solver++ (10–20 steps)", dict(color=ORANGE, marker="s", ls="-", filled=True),
     ("b-dpmpp-k10-cfg5-delay2", "b-dpmpp-k15-cfg5-delay3", "b-dpmpp-k20-cfg5-delay4")),
    ("LCM (4–8 steps)", dict(color=AQUA, marker="o", ls="-", filled=True),
     (PLAIN, "c-lcm-k6-cfg1-delay1", "c-lcm-k8-cfg1-delay2")),
)
ORIGINAL_LABEL, TGS_LABEL = "Original FastComposer (50 steps + CFG 5)", "TGS, ours (4 steps)"
# The first step's gain, then 1, 1, 1. Gain 0 is the plain 4-step LCM sampler (baseline c).
SWEEP = ((PLAIN, 0.0), ("tgs-lcm-k4-soft0.25", 0.25), (TGS, 0.5), ("tgs-lcm-k4-soft0.75", 0.75),
         ("tgs-lcm-k4-nodelay", 1.0))
# Interleaved batch-1 timing on one H100 (individual_reports/ray/ray-report.md): TGS 172.1 ms against 170.0 ms for the
# plain 4-step sampler, LoRA unfused. TGS's A6000 speedup is the plain sampler's divided by this.
TGS_OVER_PLAIN = 172.1 / 170.0
TAU = 0.260  # FaceNet recognition threshold, as in reports/*/failures.md
B = 2000


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def scores(eval_dir, run, config):
    """evaluation.score records of one configuration, by case."""
    return {r["case_id"]: r for r in read_jsonl(eval_dir / run / "scores" / f"{config}.jsonl")}


def matched(tables, n_subjects):
    """Cases every table holds, unflagged in all of them, with the given number of subjects."""
    first = next(iter(tables.values()))
    return sorted(k for k, r in first.items() if r["n_subjects"] == n_subjects
                  and all(k in t and not t[k]["safety_flag"] for t in tables.values()))


def interval(values, idx):
    """Mean and 95% case-bootstrap interval."""
    return (values.mean(), *np.percentile(values[idx].mean(axis=1), [2.5, 97.5]))


def paper(ax):
    """Boxed axes with a light dashed grid along y."""
    ax.set_facecolor(SURFACE)
    ax.grid(axis="y", color=GRID, linewidth=0.6, linestyle="--")
    ax.set_axisbelow(True)


def marker_style(style, size=7.5):
    if style["filled"]:
        return dict(marker=style["marker"], markersize=size, markerfacecolor=style["color"], markeredgecolor=INK,
                    markeredgewidth=0.7)
    return dict(marker=style["marker"], markersize=size, markerfacecolor=SURFACE, markeredgecolor=style["color"],
                markeredgewidth=1.6)


def efficiency_table(path):
    with open(path, newline="") as f:
        return {r["config"]: r for r in csv.DictReader(f)}


def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{name}.{ext}", facecolor=SURFACE)
    plt.close(fig)
    print(f"Wrote {out / name}.png and .pdf")


# Figure 1 -----------------------------------------------------------------------------------------

def speed_quality(eval_dir, eff):
    """Speedups and identity relative to the original (percent, with intervals), per split."""
    a6000 = [ORIGINAL] + [c for _, _, configs in FAMILIES for c in configs]
    tables = {c: scores(eval_dir, "rohan", c) for c in a6000}
    tables["h100 plain"] = scores(eval_dir, "handset", PLAIN)
    tables["h100 tgs"] = scores(eval_dir, "handset", TGS)
    speed = {c: float(eff[c]["speedup"]) for c in a6000}
    speed[TGS] = speed[PLAIN] / TGS_OVER_PLAIN
    rng = np.random.default_rng(0)
    panels = []
    for title, n in (("One person", 1), ("Two people", 2)):
        cases = matched(tables, n)
        x = {c: np.array([t[k]["identity"] for k in cases]) for c, t in tables.items()}
        # TGS ran on the H100: place it at the plain sampler's A6000 score plus its paired H100 difference.
        x[TGS] = x[PLAIN] + x["h100 tgs"] - x["h100 plain"]
        idx = rng.integers(0, len(cases), size=(B, len(cases)))
        base, base_boot = x[ORIGINAL].mean(), x[ORIGINAL][idx].mean(axis=1)
        rel = {c: (x[c].mean() / base * 100, *np.percentile(x[c][idx].mean(axis=1) / base_boot * 100, [2.5, 97.5]))
               for c in a6000 + [TGS]}
        panels.append((title, len(cases), base, rel))
    return speed, panels


def advantage_boxes(ax, rows):
    """Outlined boxes, one headline number each."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    height, gap = 0.285, 0.05
    for i, (big, what, detail) in enumerate(rows):
        y = 1 - (i + 1) * height - i * gap
        ax.add_patch(FancyBboxPatch((0.02, y), 0.96, height, boxstyle="round,pad=0,rounding_size=0.03",
                                    linewidth=1.4, edgecolor=BLUE, facecolor=BLUE_TINT))
        ax.text(0.07, y + height / 2, big, fontsize=23, fontweight="bold", color=BLUE, va="center")
        ax.text(0.385, y + height * 0.63, what, fontsize=12, fontweight="bold", va="center")
        ax.text(0.385, y + height * 0.32, detail, fontsize=10, color=SECONDARY, va="center")


def figure1(eval_dir, eff, out):
    speed, panels = speed_quality(eval_dir, eff)
    t_orig, t_tgs = float(eff[ORIGINAL]["latency_median"]), float(eff[PLAIN]["latency_median"]) * TGS_OVER_PLAIN
    macs_orig, macs_tgs = float(eff[ORIGINAL]["total_gmacs_1"]), float(eff[PLAIN]["total_gmacs_1"])
    fig = plt.figure(figsize=(14, 4.5), facecolor=SURFACE)
    grid = fig.add_gridspec(1, 3, width_ratios=(0.78, 1, 1), wspace=0.2, left=0.01, right=0.99, top=0.91,
                            bottom=0.12)
    ax = fig.add_subplot(grid[0])
    advantage_boxes(ax, (
        (f"{speed[TGS]:.1f}×", "faster", f"{t_orig:.2f} s → {t_tgs:.2f} s per image"),
        (f"{int(eff[ORIGINAL]['nfe']) / 4:.1f}×", "fewer U-Net passes", f"{eff[ORIGINAL]['nfe']} → 4 per image"),
        (f"{macs_orig / macs_tgs:.0f}×", "less compute", f"{macs_orig / 1e3:.1f} → {macs_tgs / 1e3:.1f} TMACs per image"),
    ))
    ax.set_title("(a) TGS vs. original FastComposer", pad=8)

    handles = {}
    for j, (title, n, base, rel) in enumerate(panels):
        ax = fig.add_subplot(grid[j + 1])
        paper(ax)
        ax.axhline(100, color=INK, linewidth=0.9, linestyle=(0, (5, 3)), zorder=1)
        ax.text(7.75, 101.5, "original = 100%", ha="right", va="bottom", fontsize=9.5, color=SECONDARY)
        for label, style, configs in FAMILIES:
            xs = np.array([speed[c] for c in configs])
            ys = np.array([rel[c][0] for c in configs])
            err = np.array([[rel[c][0] - rel[c][1] for c in configs], [rel[c][2] - rel[c][0] for c in configs]])
            ax.errorbar(xs, ys, yerr=err, fmt="none", ecolor=style["color"], elinewidth=1, capsize=2.5, zorder=2)
            order = np.argsort(xs)
            handles[label] = ax.plot(xs[order], ys[order], color=style["color"], linestyle=style["ls"],
                                     linewidth=1.5, zorder=3, **marker_style(style))[0]
        handles[ORIGINAL_LABEL] = ax.plot([1], [100], linestyle="none", marker="*", markersize=17,
                                          markerfacecolor=INK, markeredgecolor=SURFACE, markeredgewidth=0.8,
                                          zorder=5)[0]
        value, lo, hi = rel[TGS]
        ax.errorbar([speed[TGS]], [value], yerr=[[value - lo], [hi - value]], fmt="none", ecolor=BLUE, elinewidth=1.3,
                    capsize=3, zorder=5)
        handles[TGS_LABEL] = ax.plot([speed[TGS]], [value], linestyle="none", marker="o", markersize=12.5,
                                     markerfacecolor=BLUE, markeredgecolor=INK, markeredgewidth=0.8, zorder=6)[0]
        ax.annotate(f"TGS (ours)\n{value:.0f}% at {speed[TGS]:.1f}×", (speed[TGS], value), xytext=(speed[TGS] - 0.25,
                    value - 30), ha="right", va="center", fontsize=10.5, fontweight="bold",
                    arrowprops=dict(arrowstyle="-|>", color=INK, linewidth=0.9, shrinkA=2, shrinkB=7,
                                    connectionstyle="arc3,rad=-0.2"))
        plain = rel[PLAIN][0]
        ax.annotate(f"LCM {plain:.0f}%", (speed[PLAIN], plain), xytext=(7, -1), textcoords="offset points",
                    ha="left", va="top", fontsize=9.5, color=SECONDARY)
        ax.set_xlim(0.5, 7.8)
        ax.set_xticks(range(1, 8))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}×"))
        ax.set_ylim(0, 109)
        ax.yaxis.set_major_locator(MultipleLocator(20))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
        ax.set_title(f"({'bc'[j]}) {title}", pad=8)
        ax.set_xlabel("Speedup over original FastComposer")
        ax.set_ylabel("Identity fidelity retained")
    order = [ORIGINAL_LABEL, *[f[0] for f in FAMILIES], TGS_LABEL]
    fig.axes[1].legend([handles[k] for k in order], order, loc="lower left", borderpad=0.6, handlelength=2.6,
                       labelspacing=0.45)
    save(fig, out, "fig1_speed_quality")


# Figure 2 -----------------------------------------------------------------------------------------

def show(ax, path, border=None, square=False):
    """An image without axes, center-cropped to a square if asked; a colored frame when border is given."""
    image = Image.open(path).convert("RGB")
    if square:
        w, h = image.size
        s = min(w, h)
        image = image.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    ax.imshow(image)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(border is not None)
        if border:
            spine.set_edgecolor(border)
            spine.set_linewidth(3)


def references(ax, images, subjects, where="center"):
    """Square reference photos side by side in an axis-free cell, centered or along its top.

    Returns the bottom of the photos in the cell's axes coordinates."""
    ax.axis("off")
    box = ax.get_position()
    width, height = box.width * ax.figure.get_figwidth(), box.height * ax.figure.get_figheight()
    n, gap = len(subjects), 0.08  # gap as a share of a photo's side
    side = min(height if where == "center" else 0.4 * height, width / (n + (n - 1) * gap))  # inches
    w, h = side / width, side / height
    x0 = 0.5 - (n + (n - 1) * gap) * w / 2 if where == "center" else 0
    y0 = 0.5 - h / 2 if where == "center" else 1 - h
    for i, s in enumerate(subjects):
        show(ax.inset_axes([x0 + i * w * (1 + gap), y0, w, h]), images / "refs" / f"{s}.jpg", square=True)
    return y0


def figure2(images, eff, out, which, name):
    """Original FastComposer above TGS on the same prompt and seed, one example per column."""
    meta = json.loads((images / "cases.json").read_text())
    cases = meta[which]
    t_orig, t_tgs = float(eff[ORIGINAL]["latency_median"]), float(eff[PLAIN]["latency_median"]) * TGS_OVER_PLAIN
    n = len(cases)
    fig = plt.figure(figsize=(1.6 + 2.1 * n, 6.6), facecolor=SURFACE)
    grid = fig.add_gridspec(3, n + 1, width_ratios=(1.45,) + (2.1,) * n, height_ratios=(0.75, 2.1, 2.1), left=0.005,
                            right=0.995, top=0.83, bottom=0.01, wspace=0.045, hspace=0.05)
    labels = (("Reference", None, SECONDARY),
              ("Original\nFastComposer", f"102 U-Net passes\n{t_orig:.2f} s per image", INK),
              ("TGS (ours)", f"4 U-Net passes\n{t_tgs:.2f} s per image", BLUE))
    for row, (title, detail, color) in enumerate(labels):
        ax = fig.add_subplot(grid[row, 0])
        ax.axis("off")
        ax.text(0.95, 0.5 if detail is None else 0.53, title, ha="right", va="center" if detail is None else "bottom",
                transform=ax.transAxes, fontsize=12.5 if detail else 10.5, fontweight="bold" if detail else "normal",
                color=color, linespacing=1.2)
        if detail:
            ax.text(0.95, 0.46, detail, ha="right", va="top", transform=ax.transAxes, fontsize=10, color=SECONDARY,
                    linespacing=1.4)
    groups = {}
    for j, case in enumerate(cases):
        info = meta["cases"][case]
        cell = fig.add_subplot(grid[0, j + 1])
        references(cell, images, info["subjects"])
        cell.text(0.5, 1.12, "\n".join(textwrap.wrap(f"“{info['prompt']}”", 30)), ha="center", va="bottom",
                  transform=cell.transAxes, fontsize=10, color=SECONDARY, style="italic", linespacing=1.3)
        show(fig.add_subplot(grid[1, j + 1]), images / "original" / f"{case}.png")
        show(fig.add_subplot(grid[2, j + 1]), images / "tgs" / f"{case}.png", border=BLUE)
        groups.setdefault(len(info["subjects"]), []).append(cell)
    for count, cells in groups.items():  # "One person" / "Two people" over their columns
        left, right = cells[0].get_position().x0, cells[-1].get_position().x1
        y = 0.957
        fig.text((left + right) / 2, y, "One person" if count == 1 else "Two people", ha="center", va="bottom",
                 fontsize=12.5, fontweight="bold")
        fig.add_artist(plt.Line2D([left + 0.004, right - 0.004], [y - 0.008] * 2, color=INK, linewidth=0.9))
    save(fig, out, name)


# Figure 3 -----------------------------------------------------------------------------------------

def gain_sweep(sweep_dir, original_dir):
    """Two-person means and intervals along the sweep, and for the original and CFG 1.5 references. Each
    directory holds scores/ and faces/: the sweep's (with CFG 1.5) and the original's."""
    faces_h, index_h = load_faces(sweep_dir / "faces")
    faces_a, index_a = load_faces(original_dir / "faces")
    tables = {c: scores(sweep_dir.parent, sweep_dir.name, c) for c, _ in SWEEP}
    tables[CFG] = scores(sweep_dir.parent, sweep_dir.name, CFG)
    tables[ORIGINAL] = scores(original_dir.parent, original_dir.name, ORIGINAL)
    cases = matched(tables, 2)
    idx = np.random.default_rng(0).integers(0, len(cases), size=(B, len(cases)))
    stats = {}
    for config, table in tables.items():
        faces, index = (faces_a, index_a) if config == ORIGINAL else (faces_h, index_h)
        rows = [faces[config][(k, table[k]["seed"])] for k in cases]
        both = np.array([classify(r, index, TAU)[0] == "both present" for r in rows], dtype=float) * 100
        stats[config] = {"both": interval(both, idx),
                         "identity": interval(np.array([table[k]["identity"] for k in cases]), idx),
                         "clip": interval(np.array([table[k]["clip_text"] for k in cases]), idx)}
    return len(cases), stats


GAIN_PANELS = (  # title, statistic, value format, CFG label above its line?, points labelled on the other side
    ("Both people present", "both", "{:.0f}%", False, {4}),
    ("Identity similarity, two people", "identity", "{:.3f}", False, set()),
    ("Prompt alignment, two people", "clip", "{:.3f}", True, set()),
)
GAIN_TICKS = ("0\nLCM", "0.25", "0.5\nTGS", "0.75", "1")


def gain_charts(fig, grid, stats, letters):
    gains = [g for _, g in SWEEP]
    for j, (title, key, fmt, cfg_above, flipped) in enumerate(GAIN_PANELS):
        ax = fig.add_subplot(grid[j])
        paper(ax)
        ax.axvspan(0.4, 0.6, color=BLUE_BAND, zorder=0, linewidth=0)
        for config, label, color, dash, above, x, ha in (
                (ORIGINAL, "original FastComposer, 102 passes", INK, (0, (5, 3)), True, -0.04, "left"),
                (CFG, "LCM + CFG 1.5, 8 passes", AQUA, (0, (5, 3)), cfg_above, 1.04, "right")):
            level = stats[config][key][0]
            ax.axhline(level, color=color, linewidth=1.3, linestyle=dash, zorder=1)
            ax.annotate(label, (x, level), xytext=(0, 4 if above else -4), textcoords="offset points", ha=ha,
                        va="bottom" if above else "top", fontsize=9.5, color=SECONDARY)
        means = [stats[c][key][0] for c, _ in SWEEP]
        lows = [stats[c][key][1] for c, _ in SWEEP]
        highs = [stats[c][key][2] for c, _ in SWEEP]
        ax.errorbar(gains, means, yerr=[np.subtract(means, lows), np.subtract(highs, means)], fmt="none", ecolor=BLUE,
                    elinewidth=1.1, capsize=2.5, zorder=3)
        ax.plot(gains, means, color=BLUE, linewidth=2, zorder=3)
        ax.plot(gains[1:], means[1:], linestyle="none", marker="o", markersize=8, markerfacecolor=BLUE,
                markeredgecolor=INK, markeredgewidth=0.7, zorder=4)
        ax.plot(gains[:1], means[:1], linestyle="none", **marker_style(FAMILIES[1][1], size=8), zorder=4)
        # Value labels just beyond each interval: above when the curve rises, below when it falls.
        rising = means[-1] > means[0]
        for i in (0, 2, 4):
            up = rising != (i in flipped)
            ax.annotate(fmt.format(means[i]), (gains[i], highs[i] if up else lows[i]), xytext=(0, 3 if up else -3),
                        textcoords="offset points", ha="center", va="bottom" if up else "top",
                        fontsize=10.5 if i == 2 else 9.5, fontweight="bold" if i == 2 else "normal",
                        color=INK if i == 2 else SECONDARY)
        ax.set_xlim(-0.08, 1.08)
        ax.set_xticks(gains)
        ax.set_xticklabels(GAIN_TICKS)
        ax.margins(y=0.25)
        if key == "both":
            ax.yaxis.set_major_locator(MultipleLocator(5))
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
        ax.set_title(f"({letters[j]}) {title}", pad=8)
        ax.set_xlabel("First-step identity gain (then 1, 1, 1)")


STRIP_HEADERS = ("0 · LCM", "0.25", "0.5 · TGS", "0.75", "1")


def strip_label(cls):
    return {"both present": "both people"}.get(cls, "one person missing" if cls.startswith("one missing") else cls)


def figure3_per_case(sweep_dir, original_dir, out):
    """Figure 3's charts from runs with a noise image per case (no example strip: its images are seed 42's)."""
    n, stats = gain_sweep(sweep_dir, original_dir)
    fig = plt.figure(figsize=(14, 4.1), facecolor=SURFACE)
    gain_charts(fig, fig.add_gridspec(1, 3, wspace=0.22, left=0.045, right=0.985, top=0.89, bottom=0.2), stats, "abc")
    save(fig, out, "fig3_charts_per_case")
    return n, stats


def figure3(eval_dir, images, out):
    n, stats = gain_sweep(eval_dir / "handset", eval_dir / "rohan")
    # Charts alone, for a tight layout.
    fig = plt.figure(figsize=(14, 4.1), facecolor=SURFACE)
    gain_charts(fig, fig.add_gridspec(1, 3, wspace=0.22, left=0.045, right=0.985, top=0.89, bottom=0.2), stats, "abc")
    save(fig, out, "fig3_charts_only")

    # Example images along the sweep above the charts.
    meta = json.loads((images / "cases.json").read_text())
    faces, index = load_faces(eval_dir / "handset" / "faces")
    strip = meta["strip"]
    fig = plt.figure(figsize=(14, 4.5 + 2.25 * len(strip)), facecolor=SURFACE)
    outer = fig.add_gridspec(2, 1, height_ratios=(2.25 * len(strip) + 0.35, 3.6), left=0.045, right=0.985, top=0.945,
                             bottom=0.09, hspace=0.16)
    top = outer[0].subgridspec(len(strip), 6, width_ratios=(1.35, 2, 2, 2, 2, 2), wspace=0.04, hspace=0.2)
    for r, case in enumerate(strip):
        info = meta["cases"][case]
        cell = fig.add_subplot(top[r, 0])
        bottom = references(cell, images, info["subjects"], where="top")
        cell.text(0, bottom - 0.07, "\n".join(textwrap.wrap(f"“{info['prompt']}”", 22)), ha="left", va="top",
                  transform=cell.transAxes, fontsize=10, color=SECONDARY, style="italic", linespacing=1.3)
        for j, (config, gain) in enumerate(SWEEP):
            ax = fig.add_subplot(top[r, j + 1])
            show(ax, images / "gain" / f"{gain:g}" / f"{case}.png", border=BLUE if config == TGS else None)
            cls = classify(faces[config][(case, 42)], index, TAU)[0]
            ax.set_xlabel(strip_label(cls), fontsize=10.5, labelpad=4, color=INK if cls == "both present" else SECONDARY,
                          fontweight="bold" if cls == "both present" else "normal")
            if r == 0:
                ax.set_title(STRIP_HEADERS[j], fontsize=11.5, loc="center",
                             fontweight="bold" if config == TGS else "normal", color=BLUE if config == TGS else INK)
    fig.text(0.045, 0.972, "(a) First-step identity gain (then 1, 1, 1), same prompt and seed along each row",
             fontsize=12.5, fontweight="bold", va="bottom")
    gain_charts(fig, outer[1].subgridspec(1, 3, wspace=0.22), stats, "bcd")
    save(fig, out, "fig3_first_step_gain")
    return n, stats


# Figure 4 -----------------------------------------------------------------------------------------

# The two knobs at K = 4: the first step's gain (0 or 0.5), and the gain of the last two steps (1 to 1.3),
# with the second step at 1. (0, 1) is the plain 4-step sampler; (0.5, 1) is TGS.
EARLY = ((0.0, "first step 0 (plain LCM)", AQUA, "o"), (0.5, "first step 0.5 (TGS)", BLUE, "o"))
LATE = (1.0, 1.1, 1.2, 1.3)
KNOB_PANELS = (  # title, statistic, number of people, value format
    ("Identity similarity, one person", "identity", 1, "{:.3f}"),
    ("Identity similarity, two people", "identity", 2, "{:.3f}"),
    ("Both people present", "both", 2, "{:.0f}%"),
    ("Prompt alignment, two people", "clip", 2, "{:.3f}"),
)


def knob_config(early, late):
    """The run name of one knob setting, as in experiments/schedules/k4_knobs.json."""
    if early == 0 and late == 1:
        return PLAIN
    parts = (["soft0.5"] if early else []) + ([f"late{late:g}"] if late != 1 else [])
    return "tgs-lcm-k4-" + "_".join(parts)


def knob_stats(knobs_dir, configs):
    """Per configuration and number of people: {statistic: (mean, low, high)} on cases every one scored, unflagged."""
    tables = {c: {r["case_id"]: r for r in read_jsonl(knobs_dir / "scores" / f"{c}.jsonl")} for c in configs}
    faces, index = load_faces(knobs_dir / "faces")
    stats, counts = {c: {} for c in configs}, {}
    for n in (1, 2):
        cases = matched(tables, n)
        counts[n] = len(cases)
        idx = np.random.default_rng(n).integers(0, len(cases), size=(B, len(cases)))
        for config, table in tables.items():
            stats[config][("identity", n)] = interval(np.array([table[k]["identity"] for k in cases]), idx)
            stats[config][("clip", n)] = interval(np.array([table[k]["clip_text"] for k in cases]), idx)
            if n == 2:
                rows = [faces[config][(k, table[k]["seed"])] for k in cases]
                both = np.array([classify(r, index, TAU)[0] == "both present" for r in rows], dtype=float) * 100
                stats[config][("both", 2)] = interval(both, idx)
    return counts, stats


def figure4(knobs_dir, out):
    settings = {(e, l): knob_config(e, l) for e, *_ in EARLY for l in LATE}
    available = {c.stem for c in (knobs_dir / "scores").glob("*.jsonl")}
    settings = {k: c for k, c in settings.items() if c in available}
    counts, stats = knob_stats(knobs_dir, sorted(set(settings.values()) | {CFG}))
    fig, axes = plt.subplots(1, len(KNOB_PANELS), figsize=(16, 4.3), facecolor=SURFACE)
    for ax, letter, (title, key, n, fmt) in zip(axes, "abcd", KNOB_PANELS):
        paper(ax)
        ax.axhline(stats[CFG][(key, n)][0], color=INK, linewidth=1.2, linestyle=(0, (5, 3)), zorder=1,
                   label="LCM + CFG 1.5 (8 passes)")
        for early, label, color, marker in EARLY:
            xs = [l for l in LATE if (early, l) in settings]
            s = [stats[settings[(early, l)]][(key, n)] for l in xs]
            means = [m for m, _, _ in s]
            ax.errorbar(xs, means, yerr=[[m - lo for m, lo, _ in s], [hi - m for m, _, hi in s]], fmt="none",
                        ecolor=color, elinewidth=1.1, capsize=2.5, zorder=3)
            ax.plot(xs, means, color=color, linewidth=2, marker=marker, markersize=7.5, markerfacecolor=color,
                    markeredgecolor=INK, markeredgewidth=0.7, label=label, zorder=4)
        ax.set_xticks(LATE)
        ax.set_xticklabels([f"{l:g}" for l in LATE])
        ax.set_xlim(0.96, 1.34)
        ax.margins(y=0.2)
        if key == "both":
            ax.yaxis.set_major_locator(MultipleLocator(5))
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
        ax.set_title(f"({letter}) {title}", pad=8)
        ax.set_xlabel("Gain of the last two steps")
    handles, labels = axes[0].get_legend_handles_labels()
    order = [labels.index(l) for l in (EARLY[0][1], EARLY[1][1], "LCM + CFG 1.5 (8 passes)")]
    fig.legend([handles[i] for i in order], [labels[i] for i in order], loc="upper center", ncol=3,
               bbox_to_anchor=(0.5, 1.0), frameon=False, fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, out, "fig4_two_knobs")
    return counts, stats


# Figure 5 -----------------------------------------------------------------------------------------

# Rows top to bottom: the 8-pass reference, then the 4-pass schedules. Labels carry the gains.
EFFECT_ROWS = (
    (CFG, "LCM + CFG 1.5 (8 passes)"),
    ("tgs-lcm-k4-late1.1", "Late gain 1.1  [0, 1, 1.1, 1.1]"),
    (TGS, "TGS  [0.5, 1, 1, 1]"),
    ("tgs-lcm-k4-soft0.5_late1.1", "TGS + late gain  [0.5, 1, 1.1, 1.1]"),
    ("tgs-lcm-k4-learned_l1", "Learned, λ = 1  [0.53, 0.97, 1.04, 1.11]"),
    ("tgs-lcm-k4-learned_l2", "Learned, λ = 2  [−0.06, 0.97, 1.09, 1.08]"),
)
EFFECT_PANELS = (  # metric, split, title, tick step, tick format; panels of one metric share an x range
    ("identity", "one person", "Identity, one person", 0.01, "{:+.2f}"),
    ("identity", "two people", "Identity, two people", 0.01, "{:+.2f}"),
    ("both_present", "two people", "Both people present (points)", 2, "{:+.0f}"),
    ("clip_text", "one person", "Prompt alignment, one person", 0.005, "{:+.3f}"),
    ("clip_text", "two people", "Prompt alignment, two people", 0.005, "{:+.3f}"),
)


def effects(eval_dir):
    """{(config, split, metric): (mean, people-level low, high)} against plain LCM, as in cluster_ci's tables."""
    from evaluation.analyze import load
    from experiments.cluster_ci import add_presence, all_rows
    data = load(eval_dir / "scores")
    add_presence(data, eval_dir / "faces")
    configs = [c for c, _ in EFFECT_ROWS if c in data]
    return {(r["config"], r["split"], r["metric"]): (r["mean"], *r["cluster"])
            for r in all_rows(data, configs, PLAIN)}


def figure5(sources, out):
    """sources: (legend label, eval dir) pairs, drawn as offset dots per row (one source needs no legend)."""
    styles = ((BLUE, "o"), (ORANGE, "D"))
    found = [(label, effects(d), *style) for (label, d), style in zip(sources, styles)]
    rows = [(c, l) for c, l in EFFECT_ROWS if any((c, "two people", "identity") in e for _, e, *_ in found)]
    limits = {}
    for _, est, *_ in found:
        for (_, _, metric), (_, lo, hi) in est.items():
            a, b = limits.get(metric, (0.0, 0.0))
            limits[metric] = (min(a, lo), max(b, hi))
    fig, grid = plt.subplots(2, 3, figsize=(15, 1.05 * len(rows) + 2.4), facecolor=SURFACE, sharey=True)
    axes = grid.ravel()
    offsets = np.linspace(-0.15, 0.15, len(found)) if len(found) > 1 else [0.0]
    for ax, letter, (metric, split, title, step, fmt) in zip(axes, "abcde", EFFECT_PANELS):
        ax.set_facecolor(SURFACE)
        ax.grid(axis="x", color=GRID, linewidth=0.6, linestyle="--")
        ax.set_axisbelow(True)
        ax.axvline(0, color=INK, linewidth=0.9, zorder=1)
        for (label, est, color, marker), dy in zip(found, offsets):
            for y, (config, _) in enumerate(rows):
                if (config, split, metric) not in est:
                    continue
                m, lo, hi = est[(config, split, metric)]
                c = INK if config == CFG else color
                ax.plot([lo, hi], [y + dy] * 2, color=c, linewidth=1.6, solid_capstyle="round", zorder=2)
                ax.plot(m, y + dy, marker=marker, markersize=7, markerfacecolor=c, markeredgecolor=INK,
                        markeredgewidth=0.7, linestyle="none", zorder=3, label=label if y == 1 else None)
        lo, hi = limits[metric]
        pad = 0.08 * (hi - lo)
        ax.set_xlim(lo - pad, hi + pad)
        ax.xaxis.set_major_locator(MultipleLocator(step))
        ax.xaxis.set_major_formatter(FuncFormatter(
            lambda v, _, f=fmt: "0" if abs(v) < 1e-12 else f.format(v).replace("-", "\u2212")))
        ax.set_ylim(len(rows) - 0.5, -0.5)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([l for _, l in rows])
        ax.tick_params(axis="y", length=0)
        ax.set_title(f"({letter}) {title}", pad=8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[-1].set_visible(False)
    fig.supxlabel("Difference from plain 4-step LCM (people-level 95% intervals)", fontsize=11.5, y=0.015)
    if len(found) > 1:
        handles, labels = axes[1].get_legend_handles_labels()
        axes[-1].figure.legend(handles, labels, loc="center", bbox_to_anchor=axes[-1].get_position().bounds,
                               frameon=False, fontsize=10.5)
    fig.tight_layout(rect=(0, 0.03, 1, 1), h_pad=2.2)
    if len(found) > 1:
        fig.legends[0].set_bbox_to_anchor(axes[-1].get_position().bounds, transform=fig.transFigure)
    save(fig, out, "fig5_effects")
    return found

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--eval", type=Path, help="Folder with rohan/ and handset/ score and face records")
    p.add_argument("--images", type=Path, default=Path("poster/images"), help="Images and cases.json")
    p.add_argument("--efficiency", type=Path, default=Path("reports/baselines/a6000/efficiency.csv"))
    p.add_argument("--knobs", type=Path, help="Figure 4: the knobs run's scores/ and faces/ (seed 42)")
    p.add_argument("--pooled", type=Path, help="Figure 5: scores/ and faces/ of the shared-noise seeds, pooled")
    p.add_argument("--fresh", type=Path, help="Figure 5, optional: the same for the per-case-noise runs")
    p.add_argument("--sweep", type=Path, nargs=2, metavar=("SWEEP", "ORIGINAL"),
                   help="Figure 3 from per-case-noise runs: the first-step sweep's and the original's eval folders")
    p.add_argument("--figures", nargs="+", default=["1", "2", "3"], choices=["1", "2", "3", "4", "5"])
    p.add_argument("--out", type=Path, default=Path("poster"))
    args = p.parse_args()
    if ("1" in args.figures or ("3" in args.figures and not args.sweep)) and args.eval is None:
        p.error("Figures 1 and 3 need --eval (or --sweep for Figure 3 from per-case-noise runs)")
    if "4" in args.figures and args.knobs is None:
        p.error("Figure 4 needs --knobs")
    if "5" in args.figures and args.pooled is None:
        p.error("Figure 5 needs --pooled")
    eff = efficiency_table(args.efficiency)
    if "1" in args.figures:
        figure1(args.eval, eff, args.out)
    if "2" in args.figures:
        figure2(args.images, eff, args.out, "selected", "fig2_examples")
        figure2(args.images, eff, args.out, "random", "fig2_random")
    if "3" in args.figures:
        drawn = []
        if args.eval:
            drawn.append(("Figure 3", figure3(args.eval, args.images, args.out)))
        if args.sweep:
            drawn.append(("Figure 3, per-case noise", figure3_per_case(*args.sweep, args.out)))
        for name, (n, stats) in drawn:
            print(f"{name}: {n} two-person cases")
            for config, _ in SWEEP + ((CFG, None), (ORIGINAL, None)):
                print(" ", config, {k: round(v[0], 4) for k, v in stats[config].items()})
    if "4" in args.figures:
        counts, stats = figure4(args.knobs, args.out)
        print(f"Figure 4: {counts[1]} one-person and {counts[2]} two-person cases")
        for config, values in stats.items():
            print(" ", config, {f"{k}{n}": round(v[0], 4) for (k, n), v in values.items()})
    if "5" in args.figures:
        sources = [("One noise image per seed (seeds 42–44)", args.pooled)]
        if args.fresh:
            sources.append(("A noise image per case (seeds 42–43)", args.fresh))
        for label, est, *_ in figure5(sources, args.out):
            print(f"Figure 5, {label}:")
            for (config, split, metric), (m, lo, hi) in est.items():
                print(f"  {config} {split} {metric}: {m:+.4f} [{lo:+.4f}, {hi:+.4f}]")


if __name__ == "__main__":
    main()
