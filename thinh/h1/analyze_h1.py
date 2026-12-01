"""Summarise an H1 run:  python thinh/h1/analyze_h1.py runs/h1 [--thresholds 0.1,0.2]

Writes <run>/summary.md and <run>/h1_*.png:
  h1_rel_err.png   median (IQR band) of the line residual vs g, one curve per timestep bucket
  h1_eff_gain.png  effective gain <eps(g)-eps(0),D>/||D||^2 vs g (diagonal = perfectly affine)
  h1_r2_vs_t.png   R^2 of affine fits on [0,1.5], [0,3], [0,6] vs timestep
Statistics are over states (subject x prompt x seed x iteration); CIs are bootstrap 95% of the median.
"""
from __future__ import annotations

import argparse
import json
import math
import os
from collections import defaultdict

import numpy as np

BUCKETS = [(800, 1000), (600, 800), (400, 600), (200, 400), (0, 200)]


def load(path):
    with open(path) as f:
        return [json.loads(l) for l in f]


def bucket(t):
    for lo, hi in BUCKETS:
        if lo <= t < hi or (hi == 1000 and t == 1000):
            return f"t∈[{lo},{hi})"
    return "?"


def boot_ci(x, n=2000, seed=0):
    x = np.asarray([v for v in x if v is not None and not math.isnan(v)])
    if len(x) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    meds = np.median(rng.choice(x, (n, len(x))), axis=1)
    return float(np.median(x)), float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run")
    p.add_argument("--thresholds", default="0.1,0.2")
    a = p.parse_args()
    thr = [float(x) for x in a.thresholds.split(",")]
    G = load(os.path.join(a.run, "per_g.jsonl"))
    S = load(os.path.join(a.run, "per_state.jsonl"))
    out = []

    def w(s=""):
        out.append(s)

    w(f"# H1 summary: `{a.run}`\n")
    w(f"{len(S)} probed states ({', '.join(f'{k}: {v}' for k, v in sorted(_count(S, 'traj').items()))}); "
      f"{len(set((r['subject'], r['prompt_id'], r['seed']) for r in S))} (subject, prompt, seed) triples.\n")
    w("Metric: `rel_err_line(g) = ||ε(g) − [ε(0) + g(ε(1) − ε(0))]|| / (|g|·||ε(1) − ε(0)||)`; "
      "values are the median over states with a bootstrap 95% CI.\n")

    groups = defaultdict(list)  # (traj, phase, bucket) -> rows
    for r in G:
        groups[(r["traj"], r["phase"], bucket(r["t"]))].append(r)
    gains = sorted(set(r["g"] for r in G))
    show = [g for g in gains if g not in (0.0, 1.0)]

    for traj in sorted(set(k[0] for k in groups)):
        w(f"\n## Trajectory `{traj}`\n")
        w("| phase | bucket | n | " + " | ".join(f"g={g:g}" for g in show) + " |")
        w("|---|---|---|" + "---|" * len(show))
        verdict = []
        order = [bucket(lo) for lo, _ in BUCKETS]  # sampling order: high noise first
        for key in sorted((k for k in groups if k[0] == traj), key=lambda k: (k[1] != "text", order.index(k[2]))):
            rows = groups[key]
            byg = defaultdict(list)
            for r in rows:
                byg[r["g"]].append(r["rel_err_line"])
            cells = []
            meds = {}
            for g in show:
                m, lo, hi = boot_ci(byg[g])
                meds[g] = m
                cells.append(f"{m:.3f} [{lo:.3f},{hi:.3f}]")
            n_states = len(byg[show[0]]) if show else 0
            w(f"| {key[1]} | {key[2]} | {n_states} | " + " | ".join(cells) + " |")
            for th in thr:
                ok = [g for g in show if all(meds[h] <= th for h in show if h <= g)]
                verdict.append((key[1], key[2], th, max(ok) if ok else None))
        w("\n**Largest g such that the median error stays below the threshold at every gain up to g:**\n")
        w("| phase | bucket | threshold | max g |")
        w("|---|---|---|---|")
        for ph, b, th, gmax in verdict:
            w(f"| {ph} | {b} | {th:g} | {'none' if gmax is None else f'{gmax:g}'} |")

        # state-level summaries
        st = [r for r in S if r["traj"] == traj and r["phase"] == "identity"]
        if st:
            w("\n**Identity-phase states, medians [95% CI]:**\n")
            keys = [k for k in st[0] if k.startswith(("r2_fit", "curvature", "identity_to_text", "cfg"))]
            w("| quantity | median [CI] |")
            w("|---|---|")
            for k in keys:
                m, lo, hi = boot_ci([r.get(k, float("nan")) for r in st])
                w(f"| `{k}` | {m:.4f} [{lo:.4f}, {hi:.4f}] |")

    with open(os.path.join(a.run, "summary.md"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
    plots(a.run, G, S, gains)


def _count(rows, key):
    c = defaultdict(int)
    for r in rows:
        c[r[key]] += 1
    return c


def plots(run, G, S, gains):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib missing: no figures)")
        return
    for traj in sorted(set(r["traj"] for r in G)):
        rows = [r for r in G if r["traj"] == traj]
        bks = [b for b in (bucket(lo) for lo, _ in BUCKETS) if any(bucket(r["t"]) == b for r in rows)]
        for metric, fname, ylab in (("rel_err_line", "rel_err", "relative deviation from line"),
                                    ("eff_gain", "eff_gain", "effective gain")):
            fig, ax = plt.subplots(figsize=(5.2, 3.6))
            for b in bks:
                xs, med, q1, q3 = [], [], [], []
                for g in gains:
                    v = np.array([r[metric] for r in rows if bucket(r["t"]) == b and r["g"] == g], dtype=float)
                    v = v[~np.isnan(v)]
                    if len(v) == 0:
                        continue
                    xs.append(g); med.append(np.median(v)); q1.append(np.percentile(v, 25)); q3.append(np.percentile(v, 75))
                ax.plot(xs, med, marker="o", ms=3, label=b)
                ax.fill_between(xs, q1, q3, alpha=0.15)
            if metric == "eff_gain":
                ax.plot([0, max(gains)], [0, max(gains)], "k:", lw=0.8, label="affine")
            else:
                ax.axhline(0.1, color="k", ls=":", lw=0.8)
                ax.axvspan(0, 3, color="0.9", zorder=-1)
            ax.set_xlabel("token gain g"); ax.set_ylabel(ylab); ax.set_title(f"H1 ({traj})")
            ax.legend(fontsize=7)
            fig.tight_layout()
            fig.savefig(os.path.join(run, f"h1_{fname}_{traj}.png"), dpi=160)
            plt.close(fig)
        st = [r for r in S if r["traj"] == traj]
        fig, ax = plt.subplots(figsize=(5.2, 3.6))
        for k in [k for k in st[0] if k.startswith("r2_fit")]:
            ts = sorted(set(r["t"] for r in st))
            ax.plot(ts, [np.median([r[k] for r in st if r["t"] == t]) for t in ts], marker="o", ms=3, label=k)
        ax.invert_xaxis(); ax.set_xlabel("timestep t (sampling runs right)"); ax.set_ylabel("median R²")
        ax.set_title(f"affine-fit R² ({traj})"); ax.legend(fontsize=7)
        fig.tight_layout(); fig.savefig(os.path.join(run, f"h1_r2_vs_t_{traj}.png"), dpi=160); plt.close(fig)


if __name__ == "__main__":
    main()
