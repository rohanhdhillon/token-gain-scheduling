"""Paired analysis of TGS (e), the dev-selected TGS variant and H3, from evaluation.score outputs.

  python thinh_e/analyze_e.py --scores <dir with CONFIG.jsonl> [--dev-scores <dir>] --out thinh_e/results.md

Rules fixed BEFORE looking at test results:
  * dev selection: among dev configurations, maximise mean identity over all dev cases subject to
    mean CLIP-T >= CLIP-T of c-lcm-k4-cfg1-delay1 (= s-k4-g1_1) - 0.005.
  * held-out test cases: cases with none of the DEV subjects.
  * paired differences: mean over identical (case, seed), 95% bootstrap CI (2000 resamples);
    "higher"/"lower" only when the CI excludes 0.
"""
import argparse
import json
from pathlib import Path

import numpy as np

DEV_SUBJECTS = {"000001", "000612", "001854", "002782", "002937"}
SAFETY_DROP = True


def load(d):
    out = {}
    for p in sorted(Path(d).glob("*.jsonl")):
        rows = {}
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows[(r["case_id"], r["seed"])] = r
        out[p.stem] = rows
    return out


def split_of(r):
    return "single" if r["n_subjects"] == 1 else "pair"


def is_test(r):
    return not set(r["subjects"]) & DEV_SUBJECTS


def common_keys(S, configs, pred=lambda r: True):
    keys = None
    for c in configs:
        ks = {k for k, r in S[c].items() if pred(r) and not (SAFETY_DROP and r.get("safety_flag"))}
        keys = ks if keys is None else keys & ks
    return sorted(keys or [])


def boot(x, n=2000, seed=0):
    x = np.asarray(x, float)
    if len(x) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    m = rng.choice(x, (n, len(x))).mean(1)
    return float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def fmt(t, d=3):
    m, lo, hi = t
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def verdict(t):
    return "higher" if t[1] > 0 else "lower" if t[2] < 0 else "no difference"


def level_table(S, configs, pred, title):
    L = [f"### {title}", "", "| configuration | NFE | split | n | identity | CLIP-T | face found |", "|---|---:|---|---:|---:|---:|---:|"]
    for split in ("single", "pair"):
        keys = common_keys(S, configs, lambda r: pred(r) and split_of(r) == split)
        for c in configs:
            rows = [S[c][k] for k in keys]
            if not rows:
                continue
            face = np.mean([r["faces"] >= r["n_subjects"] for r in rows])
            L.append(f"| `{c}` | {rows[0]['nfe']} | {split} | {len(rows)} | {fmt(boot([r['identity'] for r in rows]))} "
                     f"| {fmt(boot([r['clip_text'] for r in rows]))} | {face:.1%} |")
    return L + [""]


def paired_table(S, pairs, pred, title):
    L = [f"### {title}", "", "| configuration | vs | split | n | Δ identity | Δ CLIP-T |", "|---|---|---|---:|---:|---:|"]
    for c1, c2 in pairs:
        if c1 not in S or c2 not in S:
            continue
        for split in ("single", "pair"):
            keys = common_keys(S, [c1, c2], lambda r: pred(r) and split_of(r) == split)
            if not keys:
                continue
            di = boot([S[c1][k]["identity"] - S[c2][k]["identity"] for k in keys])
            dc = boot([S[c1][k]["clip_text"] - S[c2][k]["clip_text"] for k in keys])
            L.append(f"| `{c1}` | `{c2}` | {split} | {len(keys)} | {fmt(di)} ({verdict(di)}) | {fmt(dc)} ({verdict(dc)}) |")
    return L + [""]


def dev_selection(D):
    base = "s-k4-g1_1"
    keys = common_keys(D, list(D))
    ref_clip = np.mean([D[base][k]["clip_text"] for k in keys])
    rows = []
    for c in D:
        idm = np.mean([D[c][k]["identity"] for k in keys])
        cl = np.mean([D[c][k]["clip_text"] for k in keys])
        di = boot([D[c][k]["identity"] - D[base][k]["identity"] for k in keys])
        rows.append((c, idm, cl, di, cl >= ref_clip - 0.005))
    rows.sort(key=lambda r: -r[1])
    winner = next(r[0] for r in rows if r[4])
    L = ["## Dev search (5 dev subjects: singles and pairs among them)", "",
         f"Rule: max mean identity with CLIP-T ≥ {ref_clip:.4f} − 0.005 (CLIP-T of `{base}` = baseline c).",
         f"n = {len(keys)} cases per configuration. **Selected: `{winner}`**", "",
         "| configuration | identity | CLIP-T | Δ identity vs c [95% CI] | eligible |", "|---|---:|---:|---:|---|"]
    for c, idm, cl, di, ok in rows:
        L.append(f"| `{c}` | {idm:.4f} | {cl:.4f} | {fmt(di)} | {'yes' if ok else 'no'} |")
    return winner, L + [""]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--scores", required=True)
    p.add_argument("--dev-scores")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    S = load(a.scores)
    L = ["# TGS (e) and H3 on Rohan's pipeline (Thinh)", ""]
    if a.dev_scores:
        winner, Ld = dev_selection(load(a.dev_scores))
        L += Ld + [f"Dev winner `{winner}` is run on the full benchmark as `e-tuned-…`.", ""]
    all_cfg = sorted(S)
    order = [c for c in ("a-pndm-k50-cfg5-delay11", "c-lcm-k4-cfg1-delay1", "d-lcm-k4-cfg1.5-delay1",
                         "c-lcm-k8-cfg1-delay2") if c in S] + [c for c in all_cfg if c.startswith("e")]
    every = lambda r: True
    L += ["## Method (e) — full benchmark", ""] + level_table(S, order, every, "Levels (all cases)")
    L += level_table(S, order, is_test, "Levels (held-out cases: no dev subject)")
    es = [c for c in all_cfg if c.startswith("e")]
    pairs = [(e, b) for e in es for b in ("c-lcm-k4-cfg1-delay1", "d-lcm-k4-cfg1.5-delay1", "a-pndm-k50-cfg5-delay11")]
    pairs += [("e-lcm-k8-r2gains", "c-lcm-k8-cfg1-delay2")]
    L += paired_table(S, pairs, every, "Paired differences (all cases)")
    L += paired_table(S, pairs, is_test, "Paired differences (held-out cases)")
    h3 = [("c-lcm-k4-cfg1-delay1", "h3-tcd-k4-gamma0-delay1"), ("h3-tcd-k4-gamma0.5-delay1", "h3-tcd-k4-gamma0-delay1"),
          ("h3-tcd-k4-gamma1-delay1", "h3-tcd-k4-gamma0-delay1"), ("c-lcm-k8-cfg1-delay2", "h3-tcd-k8-gamma0-delay2"),
          ("h3-ddim-k20-eta1-delay4", "h3-ddim-k20-eta0-delay4")]
    h3cfg = sorted({c for pr in h3 for c in pr if c in S})
    L += ["## H3 — noise-reinjecting minus deterministic, matched steps and delay", "",
          "Positive Δ identity = the noise-reinjecting sampler preserves identity better (H3 holds).", ""]
    L += level_table(S, h3cfg, every, "Levels")
    L += paired_table(S, h3, every, "Paired differences")
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
