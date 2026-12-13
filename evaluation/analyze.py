"""Aggregate scores, efficiency and MACs into tables, figures and a results page.

Inputs are the per-configuration JSON Lines files written by evaluation.score,
evaluation/macs.json, and (optionally) the stage profile from evaluation.profile.
Everything runs on a CPU in seconds, so the scores directory can be copied off
the cluster and analyzed anywhere.

Statistics
* Images flagged by the safety checker are blacked out by the pipeline, so they
  score as faceless. The primary analysis drops every case flagged in any
  configuration, keeping all configurations on identical cases. Unfiltered
  means are written to summary.csv as well.
* 95% intervals are percentile bootstraps over cases (10,000 resamples, fixed
  seed). Differences between configurations resample matched cases jointly.
* H0 (proposal section 4) holds for a configuration when the paired 95% interval
  of its difference from original FastComposer lies entirely below zero.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

B = 10_000
METRICS = ("identity", "clip_text")
LABEL = {"identity": "Identity (FaceNet)", "clip_text": "Prompt alignment (CLIP)"}
SPLITS = {1: "single", 2: "pair"}
REFERENCE = "a-pndm-k50-cfg5-delay11"


def load(scores_dir):
    data = {}
    for path in sorted(Path(scores_dir).glob("*.jsonl")):
        rows = {}
        for line in path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows[(r["case_id"], r["seed"])] = r
        data[path.stem] = rows
    if not data:
        raise SystemExit(f"No score files in {scores_dir}")
    return data


def family(config):
    return config.split("-")[0]


def boot_mean(x, rng, b=B):
    x = np.asarray(x, dtype=float)
    idx = rng.integers(0, len(x), size=(b, len(x)))
    stats = x[idx].mean(axis=1)
    return x.mean(), *np.percentile(stats, [2.5, 97.5])


def boot_median(x, rng, b=B):
    x = np.asarray(x, dtype=float)
    idx = rng.integers(0, len(x), size=(b, len(x)))
    stats = np.median(x[idx], axis=1)
    return np.median(x), *np.percentile(stats, [2.5, 97.5])


def fmt_ci(m, lo, hi, d=3):
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def analyze(data, macs, profile, out, figures=True):
    rng = np.random.default_rng(0)
    out.mkdir(parents=True, exist_ok=True)
    keys = set.intersection(*(set(rows) for rows in data.values()))
    if not keys:
        raise SystemExit("No (case, seed) is scored in every configuration")
    configs = sorted(data, key=lambda c: (family(c), data[c][next(iter(keys))]["nfe"], c))
    incomplete = {c: len(rows) - len(keys) for c, rows in data.items() if len(rows) != len(keys)}
    flagged = {k for k in keys if any(data[c][k]["safety_flag"] for c in configs)}
    matched = sorted(keys - flagged)
    by_split = {s: [k for k in matched if data[configs[0]][k]["n_subjects"] == s] for s in SPLITS}
    macs_by = {(r["config"], r["subjects"]): r for r in (macs or {}).get("per_image", [])}

    # ---------- per-configuration quality ----------
    summary = []
    for c in configs:
        for s, name in SPLITS.items():
            ks = by_split[s]
            if not ks:
                continue
            rows = [data[c][k] for k in ks]
            allk = [data[c][k] for k in keys if data[c][k]["n_subjects"] == s]
            face_ok = [r["faces"] >= s for r in rows]
            entry = dict(config=c, family=family(c), split=name, n=len(rows), nfe=rows[0]["nfe"],
                         unet_calls=rows[0]["unet_calls"], face_rate=float(np.mean(face_ok)))
            for m in METRICS:
                mean, lo, hi = boot_mean([r[m] for r in rows], rng)
                entry.update({m: mean, f"{m}_lo": lo, f"{m}_hi": hi,
                              f"{m}_unfiltered": float(np.mean([r[m] for r in allk]))})
                if m == "identity":
                    detected = [r[m] for r in rows if r["faces"] >= s]
                    entry["identity_given_face"] = float(np.mean(detected)) if detected else float("nan")
            summary.append(entry)

    # ---------- paired differences ----------
    def paired(c1, c2, ks):
        res = {}
        for m in METRICS:
            d = np.array([data[c1][k][m] - data[c2][k][m] for k in ks])
            res[m] = boot_mean(d, rng)
        return res

    comparisons = []
    for c in configs:
        if c != REFERENCE and REFERENCE in data:
            comparisons.append((c, REFERENCE, "vs original"))
    any_key = next(iter(keys))
    nfe = {c: data[c][any_key]["nfe"] for c in configs}
    lcm_c = [c for c in configs if family(c) == "c"]
    lcm_d = [c for c in configs if family(c) == "d"]
    for d in lcm_d:
        k = d.split("-")[2]
        same_k = [c for c in lcm_c if c.split("-")[2] == k]
        same_nfe = [c for c in lcm_c if nfe[c] == nfe[d]]
        comparisons += [(d, c, "CFG vs no CFG, same steps") for c in same_k]
        comparisons += [(d, c, "CFG vs no CFG, same NFE") for c in same_nfe]
    paired_rows = []
    for c1, c2, why in comparisons:
        for s, name in SPLITS.items():
            if not by_split[s]:
                continue
            res = paired(c1, c2, by_split[s])
            row = dict(config=c1, baseline=c2, comparison=why, split=name, n=len(by_split[s]))
            for m in METRICS:
                mean, lo, hi = res[m]
                row.update({f"d_{m}": mean, f"d_{m}_lo": lo, f"d_{m}_hi": hi,
                            f"{m}_verdict": "lower" if hi < 0 else "higher" if lo > 0 else "no difference"})
            paired_rows.append(row)

    # ---------- efficiency ----------
    efficiency = []
    ref_lat = {k: data[REFERENCE][k]["elapsed_s"] for k in keys} if REFERENCE in data else None
    for c in configs:
        rows = [data[c][k] for k in keys]
        lat = [r["elapsed_s"] for r in rows]
        entry = dict(config=c, unet_calls=rows[0]["unet_calls"], nfe=rows[0]["nfe"], n=len(rows),
                     gpus=sorted({r["gpu"] for r in rows}))
        entry["latency_median"], entry["latency_lo"], entry["latency_hi"] = boot_median(lat, rng)
        entry["latency_p95"] = float(np.percentile(lat, 95))
        entry["peak_gib"] = float(np.median([r["peak_allocated_bytes"] for r in rows]) / 2**30)
        if ref_lat:
            entry["speedup"] = float(np.median([ref_lat[k] / data[c][k]["elapsed_s"] for k in keys]))
        for s in SPLITS:
            mm = macs_by.get((c, s))
            if mm:
                entry[f"unet_gmacs_{s}"] = mm["unet"] / 1e9
                entry[f"total_gmacs_{s}"] = mm["total"] / 1e9
                entry[f"unet_fused_gmacs_{s}"] = mm["unet_fused_lora"] / 1e9
        efficiency.append(entry)

    stages = []
    if profile:
        # Group by subject count as well as configuration. Encoding preprocesses
        # and embeds one reference per subject, and the preprocessing is CPU work,
        # so under CPU contention encode_s (and therefore total_s) becomes bimodal
        # and scales with the reference count: on an L40S with 4 CPUs on a busy
        # node, one reference measured about 76 ms and two about 136 ms, against
        # about 14 ms either way with 16 CPUs. The profile set is half singles and
        # half pairs, so a median pooled over both landed arbitrarily in either
        # cluster and made the table non-monotonic in K. Splitting the groups keeps
        # every median inside one mode whether or not the host is contended.
        groups = {}
        for r in profile:
            groups.setdefault((r["config"], r["lora"], r["subjects"]), []).append(r)
        for (c, lora, subjects), rows in groups.items():
            stages.append(dict(config=c, lora=lora, subjects=subjects, n=len(rows),
                               gpu=rows[0]["gpu"],
                               **{k: float(np.median([r[k] for r in rows])) for k in
                                  ("encode_s", "denoise_s", "decode_s", "safety_s", "total_s",
                                   "per_unet_call_s")}))
        stages.sort(key=lambda r: (r["lora"] == "fused", configs.index(r["config"])
                                   if r["config"] in configs else 99, r["subjects"]))

    write_csv(out / "summary.csv", summary)
    write_csv(out / "paired.csv", paired_rows)
    write_csv(out / "efficiency.csv", [{**e, "gpus": ";".join(e["gpus"])} for e in efficiency])
    if stages:
        write_csv(out / "stages.csv", stages)
    figs = plot(summary, out) if figures and summary else []
    page = report(summary, paired_rows, efficiency, stages, macs, dict(
        cases=len(keys), matched=len(matched), flagged=len(flagged), incomplete=incomplete,
        singles=len(by_split[1]), pairs=len(by_split[2])), figs)
    (out / "results.md").write_text(page)
    return summary, paired_rows, efficiency


def write_csv(path, rows):
    if not rows:
        return
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


# Reference palette (dataviz skill), light mode; (a) is a neutral reference line.
COLORS = {"b": "#257de0", "c": "#f47230", "d": "#00b894"}
NAMES = {"a": "(a) Original, PNDM 50 + CFG 5", "b": "(b) DPM-Solver++ + CFG 5",
         "c": "(c) LCM-LoRA, no CFG", "d": "(d) LCM-LoRA + CFG (1.5 left, 2 right of each NFE)"}
MARKERS = {"b": "o", "c": "s", "d": "D"}


def plot(summary, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    text, muted, grid = "#191919", "#666666", "#e5e5e5"
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": muted, "axes.labelcolor": text,
                         "xtick.color": muted, "ytick.color": muted, "axes.titlecolor": text})
    splits = [s for s in SPLITS.values() if any(r["split"] == s for r in summary)]
    fig, axes = plt.subplots(len(METRICS), len(splits), figsize=(4.2 * len(splits), 6.4),
                             squeeze=False, sharex=True)
    for col, split in enumerate(splits):
        for row, m in enumerate(METRICS):
            ax = axes[row][col]
            rows = [r for r in summary if r["split"] == split]
            ref = [r for r in rows if r["family"] == "a"]
            if ref:
                r = ref[0]
                ax.axhspan(r[f"{m}_lo"], r[f"{m}_hi"], color=muted, alpha=0.12, lw=0)
                ax.axhline(r[m], color=muted, lw=1.5, ls="--")
                ax.plot([r["nfe"]], [r[m]], marker="*", ms=11, color=muted, mec="white", mew=1.5,
                        label=NAMES["a"], ls="none")
            for fam in ("b", "c", "d"):
                pts = sorted((r for r in rows if r["family"] == fam), key=lambda r: (r["nfe"], r["config"]))
                if not pts:
                    continue
                x = np.array([r["nfe"] for r in pts], float)
                if fam == "d":  # separate the two CFG scales sharing an NFE
                    x = x * np.array([0.94 if "cfg1.5" in r["config"] else 1.06 for r in pts])
                y = np.array([r[m] for r in pts])
                err = np.array([[r[m] - r[f"{m}_lo"] for r in pts], [r[f"{m}_hi"] - r[m] for r in pts]])
                ax.errorbar(x, y, yerr=err, fmt=MARKERS[fam], ms=6, color=COLORS[fam], mec="white",
                            mew=1, elinewidth=1.2, capsize=0, label=NAMES[fam], ls="none")
                if fam != "d":
                    ax.plot(x, y, color=COLORS[fam], lw=2, alpha=0.9)
            ax.set_xscale("log")
            ax.set_xticks([4, 8, 16, 30, 50, 100])
            ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
            ax.minorticks_off()
            ax.grid(True, color=grid, lw=0.8)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            if row == 0:
                ax.set_title(f"{'Single subject' if split == 'single' else 'Two subjects (minimum)'}",
                             fontweight="bold", loc="left")
            if row == len(METRICS) - 1:
                ax.set_xlabel("U-Net evaluations per image (NFE, log scale)")
            if col == 0:
                ax.set_ylabel(LABEL[m])
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=8.5,
               bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    path = out / "quality_vs_nfe.png"
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)
    return [path.name]


def report(summary, paired_rows, efficiency, stages, macs, counts, figs):
    L = ["# Baseline evaluation results", "",
         f"Scored {counts['cases']} matched cases per configuration. "
         f"{counts['flagged']} cases were safety-flagged in at least one configuration and are excluded, "
         f"leaving **{counts['singles']} single-subject and {counts['pairs']} two-subject cases** in every "
         "configuration. Intervals are 95% bootstrap intervals over cases.", ""]
    if counts["incomplete"]:
        L += [f"**Warning:** some configurations have extra or missing records: {counts['incomplete']}", ""]
    for f in figs:
        L += [f"![Quality versus NFE]({f})", ""]
    for split in SPLITS.values():
        rows = [r for r in summary if r["split"] == split]
        if not rows:
            continue
        L += [f"## Quality, {'single subject' if split == 'single' else 'two subjects'}", "",
              "| Configuration | NFE | Identity | Prompt alignment | Face detected | Identity when detected |",
              "|---|---:|---:|---:|---:|---:|"]
        for r in rows:
            L.append(f"| `{r['config']}` | {r['nfe']} | {fmt_ci(r['identity'], r['identity_lo'], r['identity_hi'])} "
                     f"| {fmt_ci(r['clip_text'], r['clip_text_lo'], r['clip_text_hi'])} "
                     f"| {100 * r['face_rate']:.1f}% | {r['identity_given_face']:.3f} |")
        L.append("")
    L += ["## Paired differences", "",
          "Each row is configuration minus baseline on identical cases. *Lower* or *higher* means the 95% "
          "interval excludes zero.", "",
          "| Configuration | Baseline | Split | Δ identity | Δ prompt alignment |", "|---|---|---|---:|---:|"]
    for r in paired_rows:
        L.append(f"| `{r['config']}` | `{r['baseline']}` | {r['split']} "
                 f"| {fmt_ci(r['d_identity'], r['d_identity_lo'], r['d_identity_hi'])} ({r['identity_verdict']}) "
                 f"| {fmt_ci(r['d_clip_text'], r['d_clip_text_lo'], r['d_clip_text_hi'])} ({r['clip_text_verdict']}) |")
    h0 = [r for r in paired_rows if r["comparison"] == "vs original" and r["config"].startswith("c-")]
    if h0:
        L += ["", "### H0: naive few-step generation (c) versus original FastComposer (a)", ""]
        for r in h0:
            L.append(f"- `{r['config']}`, {r['split']}: identity {r['identity_verdict']}, "
                     f"prompt alignment {r['clip_text_verdict']}.")
    L += ["", "## Efficiency", "",
          "Latency, peak memory and speedup are the scored sweep's own per-image records "
          f"(batch 1, FP16, {' and '.join(sorted({g for e in efficiency for g in e['gpus']}))}). "
          "MACs count matrix multiplications, convolutions and attention per image "
          "(evaluation/macs.py); LCM rows include the unfused LCM-LoRA, as benchmarked.", "",
          "| Configuration | NFE | U-Net GMACs | Total GMACs (1 / 2 subjects) | Median latency (s) | P95 (s) "
          "| Peak GiB | Matched speedup |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for e in efficiency:
        u = f"{e['unet_gmacs_1']:,.0f}" if "unet_gmacs_1" in e else "n/a"
        t = (f"{e['total_gmacs_1']:,.0f} / {e['total_gmacs_2']:,.0f}" if "total_gmacs_1" in e else "n/a")
        L.append(f"| `{e['config']}` | {e['nfe']} | {u} | {t} "
                 f"| {fmt_ci(e['latency_median'], e['latency_lo'], e['latency_hi'])} | {e['latency_p95']:.3f} "
                 f"| {e['peak_gib']:.2f} | {e.get('speedup', float('nan')):.2f}× |")
    if macs:
        c = macs["components"]
        L += ["", "Per-call GMACs: " + ", ".join(
            f"{k.replace('_', ' ')} {v / 1e9:,.1f}" for k, v in c.items() if k != "lcm_lora_parameters"
        ) + f". The LCM-LoRA adds {c['lcm_lora_parameters'] / 1e6:.1f}M parameters."]
    if stages:
        L += ["", "## Latency by stage", "",
              f"Median seconds per image on {stages[0]['gpu']} (evaluation/profile.py). "
              "Encoding preprocesses and embeds one reference per subject, and the preprocessing "
              "is CPU work, so rows are split by subject count: starved of CPU it scales with the "
              "reference count, and given enough it is roughly flat.", "",
              "| Configuration | LoRA | Subjects | Encode | Denoise | Per U-Net call | VAE decode "
              "| Safety + PIL | Total |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for s in stages:
            L.append(f"| `{s['config']}` | {s['lora']} | {s['subjects']} | {s['encode_s']:.3f} "
                     f"| {s['denoise_s']:.3f} "
                     f"| {1000 * s['per_unet_call_s']:.1f} ms | {s['decode_s']:.3f} | {s['safety_s']:.3f} "
                     f"| {s['total_s']:.3f} |")
    return "\n".join(L) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scores", required=True, type=Path)
    p.add_argument("--macs", type=Path, default=Path(__file__).with_name("macs.json"))
    p.add_argument("--profile", type=Path, help="JSON Lines from evaluation.profile")
    p.add_argument("--out", type=Path, default=Path("reports/eval"))
    p.add_argument("--no-figures", action="store_true")
    args = p.parse_args()
    macs = json.loads(args.macs.read_text()) if args.macs.exists() else None
    profile = ([json.loads(l) for l in args.profile.read_text().splitlines() if l.strip()]
               if args.profile else None)
    analyze(load(args.scores), macs, profile, args.out, figures=not args.no_figures)
    print(f"Wrote {args.out}/results.md")


if __name__ == "__main__":
    main()
