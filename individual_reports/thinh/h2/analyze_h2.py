"""Analyse an H2 run:   python thinh/h2/analyze_h2.py runs/h2

Produces <run>/summary.md, <run>/gains_e.json (method (e)), and figures h2_*.png.

Per unit (subject, prompt, seed) and per readout (I_lat, face_sim, clip_t):
  c_hat_k  = [I(g0 + d e_k) - I(g0 - d e_k)] / 2d                      finite-difference step responses
  additivity: I(g0 + d e_k + d e_l) - I(g0)   vs   d (c_hat_k + c_hat_l)
  fd prediction for each test schedule:  I(g0) + sum_k c_hat_k (g_k - g0_k)       <- H2 proper
Latent readout only (where theory fixes the scale):
  rho_hat_k from immediate responses:  1 - (1 - rho_1) r_k / r_1
  (rho_1 is NOT identifiable from data and is assumed: config 'rho1_assumed', default 0; theory <= 0.07)
  rho_hat_k from c_hat by inverting Theorem R2 (forward ratio recursion)
  theory prediction: I(g0) + Delta sum_k c_k(rho_hat) (g_k - g0_k),  Delta = 1 / sum_k g0_k c_k(rho_hat)
  (latent units: I(zero) = 0, I(base) = 1, direction x0(base) - x0(zero))
  one-parameter fits w_eff (Gaussian model) to both
Method (e): g = (0, 1/(1 - rho_hat_2), 1, ..., 1) with rho_hat_2 = median over units, bootstrap CI.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "theory"))
import gaussian_model as gm  # noqa: E402

READOUTS = ("I_lat", "face_sim", "clip_t")


# -----------------------------------------------------------------------------
# Estimators (pure functions, unit-tested offline)
# -----------------------------------------------------------------------------

def rho_from_immediate(r, rho1: float = 0.0):
    r = np.asarray(r, dtype=float)
    return 1.0 - (1.0 - rho1) * r / r[0]


def rho_from_fd(c, rho1: float = 0.0):
    """Invert c_k = Delta (1 - rho_k) prod_{j>k} rho_j  (Theorem R2).
    The K responses fix only K of the K+1 unknowns (rho_1..rho_K, Delta) -- sum_k c_k = Delta (1 - prod rho)
    holds identically -- so rho_1 is assumed (theory: rho at t=999 is <= 0.07).
    Forward recursion on neighbouring ratios, no Delta needed:
        c_k / c_{k+1} = (1 - rho_k) rho_{k+1} / (1 - rho_{k+1})
        =>  rho_{k+1} = q / (1 + q),   q = c_k / (c_{k+1} (1 - rho_k)).
    Then Delta = c_K / (1 - rho_K). Early rho are sensitive to noise in small early c_k; prefer the
    immediate-response estimator for rho_2. Returns (rho [K], Delta); NaN where c is not positive."""
    c = np.asarray(c, dtype=float)
    K = len(c)
    rho = np.full(K, np.nan)
    rho[0] = rho1
    for k in range(K - 1):
        if not (c[k] > 0 and c[k + 1] > 0 and rho[k] < 1):
            return rho, float("nan")
        q = c[k] / (c[k + 1] * (1 - rho[k]))
        rho[k + 1] = q / (1 + q)
    return rho, float(c[-1] / (1 - rho[-1]))


def rho_late_anchored(c, r):
    """Estimator that never uses step 1 (whose x0_hat at t=999 carries almost no identity detail).
    Theory: immediate response r_k = Delta (1 - rho_k); final response c_k = Delta (1 - rho_k) prod_{j>k} rho_j.
    The last step's x0_hat IS the output, so c_K = r_K (returned as a consistency check). Hence
        rho_K = c_{K-1} / r_{K-1},   Delta = r_K / (1 - rho_K),   rho_k = 1 - r_k / Delta.
    No assumption on rho_1 is needed. Returns (rho [K], Delta, c_K / r_K)."""
    c, r = np.asarray(c, float), np.asarray(r, float)
    K = len(c)
    chk = float(c[-1] / r[-1]) if r[-1] != 0 else float("nan")
    if r[-1] == 0 or r[-2] == 0:
        return np.full(K, np.nan), float("nan"), chk
    rhoK = c[-2] / r[-2]
    if not (0 < rhoK < 1):
        return np.full(K, np.nan), float("nan"), chk
    Delta = r[-1] / (1 - rhoK)
    return 1 - r / Delta, float(Delta), float(c[-1] / r[-1])


def coeffs_from_rho(rho):
    rho = np.asarray(rho, dtype=float)
    return np.array([(1 - rho[k]) * np.prod(rho[k + 1:]) for k in range(len(rho))])


def fit_w_eff(timesteps, target, kind: str):
    """Grid fit of a single feature variance w. kind='immediate': target = r_k/r_1 vs
    (1-rho_k)/(1-rho_1); kind='fd': target = c_k/sum(c) vs c_k(w)/sum c(w)."""
    ws = np.logspace(-3, 1.5, 451)
    target = np.asarray(target, dtype=float)
    best = (np.inf, np.nan)
    for w in ws:
        if kind == "immediate":
            r = np.atleast_1d(gm.rho_at(np.array(timesteps), w))
            pred = (1 - r) / (1 - r[0])
        else:
            c = gm.step_coeffs(np.array(timesteps), w)
            pred = c / c.sum()
        err = float(np.mean((pred - target) ** 2))
        if err < best[0]:
            best = (err, w)
    return best[1], best[0] ** 0.5


def unit_estimates(rows_by_name, K, g0, delta, readout):
    """rows_by_name: {schedule name: row} for one unit. Returns dict or None if readout missing."""
    if any(readout not in r for r in rows_by_name.values() if r["kind"] != "fc_reference"):
        return None
    I = {n: r[readout] for n, r in rows_by_name.items() if r["kind"] != "fc_reference"}
    c = np.array([(I[f"fd+{k + 1}"] - I[f"fd-{k + 1}"]) / (2 * delta) for k in range(K)])
    base = I["base"]
    pairs = []
    for k in range(K):
        for l in range(k + 1, K):
            pairs.append((delta * (c[k] + c[l]), I[f"pair{k + 1}{l + 1}"] - base))
    tests = []
    for n, r in rows_by_name.items():
        if r["kind"] == "test":
            dg = np.asarray(r["gains"]) - np.asarray(g0)
            tests.append({"name": n, "gains": r["gains"], "actual": I[n] - base, "pred_fd": float(c @ dg),
                          "dist": float(np.abs(dg).max())})
    return {"c": c, "base": base, "pairs": pairs, "tests": tests, "zero": I["zero"], "ref": I["ref"]}


def r2_stats(actual, pred):
    a, p = np.asarray(actual, float), np.asarray(pred, float)
    ok = ~(np.isnan(a) | np.isnan(p))
    a, p = a[ok], p[ok]
    if len(a) < 3:
        return {"n": int(len(a))}
    ss_res, ss_tot = np.sum((a - p) ** 2), np.sum((a - a.mean()) ** 2)
    rank = lambda x: np.argsort(np.argsort(x))
    return {"n": int(len(a)), "r2": float(1 - ss_res / ss_tot) if ss_tot > 0 else float("nan"),
            "pearson": float(np.corrcoef(a, p)[0, 1]), "spearman": float(np.corrcoef(rank(a), rank(p))[0, 1]),
            "median_abs_err": float(np.median(np.abs(a - p))), "median_abs_actual": float(np.median(np.abs(a)))}


def boot_median(x, n=2000, seed=0):
    x = np.asarray([v for v in x if v is not None and not math.isnan(v)], float)
    if len(x) == 0:
        return float("nan"), float("nan"), float("nan")
    meds = np.median(np.random.default_rng(seed).choice(x, (n, len(x))), axis=1)
    return float(np.median(x)), float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def analyse(sched_rows, imm_rows, cfg):
    K, delta, g0, ts = cfg["K"], cfg["delta"], cfg["g0_resolved"], cfg["timesteps"]
    rho1 = float(cfg.get("rho1_assumed", 0.0))  # rho at t_1=999; not identifiable from data (see rho_from_fd)
    units = defaultdict(dict)
    for r in sched_rows:
        units[(r["subject"], r["prompt_id"], r["seed"])][r["name"]] = r
    imm = defaultdict(dict)
    for r in imm_rows:
        imm[(r["subject"], r["prompt_id"], r["seed"])][r["k"]] = r
    res = {"n_units": len(units), "readouts": {}}
    for ro in READOUTS:
        ests = {u: unit_estimates(rows, K, g0, delta, ro) for u, rows in units.items()}
        ests = {u: e for u, e in ests.items() if e is not None}
        if not ests:
            continue
        C = np.stack([e["c"] for e in ests.values()])
        pairs = [p for e in ests.values() for p in e["pairs"]]
        tests = [t for e in ests.values() for t in e["tests"]]
        out = {"n_units": len(ests), "c_hat_median": np.median(C, 0).tolist(),
               "c_hat_q25": np.percentile(C, 25, 0).tolist(), "c_hat_q75": np.percentile(C, 75, 0).tolist(),
               "additivity": r2_stats([p[1] for p in pairs], [p[0] for p in pairs]),
               "fd_prediction_all": r2_stats([t["actual"] for t in tests], [t["pred_fd"] for t in tests]),
               "fd_prediction_near": r2_stats([t["actual"] for t in tests if t["dist"] <= 1],
                                              [t["pred_fd"] for t in tests if t["dist"] <= 1]),
               "fd_prediction_far": r2_stats([t["actual"] for t in tests if t["dist"] > 1],
                                             [t["pred_fd"] for t in tests if t["dist"] > 1]),
               "_tests": tests, "_pairs": pairs}
        by_name = defaultdict(list)
        for t in tests:
            by_name[t["name"]].append(t)
        out["per_test"] = {n: {"gains": v[0]["gains"], "actual_median": float(np.median([t["actual"] for t in v])),
                               "pred_fd_median": float(np.median([t["pred_fd"] for t in v]))} for n, v in by_name.items()}
        out["levels_median"] = {k: float(np.median([e[k] for e in ests.values()])) for k in ("zero", "base", "ref")}
        if ro == "I_lat":
            rho_imm, rho_fd, rho_late, ckrk, theory_pred = [], [], [], [], []
            for u, e in ests.items():
                if u in imm and len(imm[u]) == K:
                    r = [imm[u][k + 1]["r_proj"] for k in range(K)]
                    rl, _, chk = rho_late_anchored(e["c"], r)
                    rho_late.append(rl); ckrk.append(chk)
                    ri = rho_from_immediate(r, rho1)
                    rho_imm.append(ri)
                    cth = coeffs_from_rho(np.clip(ri, 0, 1 - 1e-6))
                    Dl = 1.0 / max(float(cth @ np.asarray(g0)), 1e-9)  # I_lat(base) = 1 = Delta sum_k g0_k c_k
                    for t in e["tests"]:
                        dg = np.asarray(t["gains"]) - np.asarray(g0)
                        theory_pred.append((t["actual"], float(Dl * cth @ dg)))
                rf, _ = rho_from_fd(e["c"], rho1)
                rho_fd.append(rf)
            RI, RF = np.array(rho_imm), np.array(rho_fd)
            out["rho_immediate_median"] = np.nanmedian(RI, 0).tolist() if len(RI) else None
            out["rho_fd_median"] = np.nanmedian(RF, 0).tolist() if len(RF) else None
            out["rho_fd_valid_frac"] = float(np.mean(~np.isnan(RF).any(1))) if len(RF) else None
            RL = np.array(rho_late)
            out["rho_late_median"] = np.nanmedian(RL, 0).tolist() if len(RL) and not np.isnan(RL).all() else None
            out["rho_late_valid_frac"] = float(np.mean(~np.isnan(RL).any(1))) if len(RL) else None
            out["cK_over_rK_median"] = float(np.nanmedian(ckrk)) if ckrk else None
            out["_rho_late_all"] = RL
            out["theory_prediction"] = r2_stats([a for a, _ in theory_pred], [p for _, p in theory_pred])
            if len(RI):
                imm_ratio = np.nanmedian(np.array([[imm[u][k + 1]["r_proj"] / imm[u][1]["r_proj"] for k in range(K)]
                                                   for u in ests if u in imm and len(imm[u]) == K]), 0)
                out["w_eff_immediate"] = fit_w_eff(ts, imm_ratio, "immediate")
            out["w_eff_fd"] = fit_w_eff(ts, np.median(C, 0) / np.median(C, 0).sum(), "fd")
            out["_rho_imm_all"] = RI
        res["readouts"][ro] = out
    # FastComposer reference (optional)
    fcref = [rows["fastcomposer"] for rows in units.values() if "fastcomposer" in rows]
    if fcref and "face_sim" in res["readouts"]:
        fr = res["readouts"]["face_sim"]
        fc_face = [r["face_sim"] for r in fcref]
        alphas = []
        for u, rows in units.items():
            if "fastcomposer" in rows:
                e = unit_estimates(rows, K, g0, delta, "face_sim")
                s = e["c"][1:].sum()
                if s > 1e-6:
                    alphas.append((rows["fastcomposer"]["face_sim"] - e["base"]) / s)
        res["fc_reference"] = {"face_sim_median": float(np.median(fc_face)),
                               "clip_t_median": float(np.median([r.get("clip_t", np.nan) for r in fcref])),
                               "base_face_sim_median": fr["levels_median"]["base"],
                               "uniform_boost_to_match_fc_linear_extrapolation": boot_median([1 + a for a in alphas])}
    return res


def gains_for_e(res, cfg):
    """Method (e): g = (0, 1/(1 - rho_2), 1, ..., 1). rho_2 from, in order of preference:
    'late_anchored' (no step-1 assumption), 'immediate' (assumes rho_1), 'fd_inversion' (assumes rho_1).
    The first estimator whose median rho_2 lies in [0, 1) over units is used; all are reported."""
    lat = res["readouts"].get("I_lat")
    if lat is None or lat.get("_rho_imm_all") is None or not len(lat["_rho_imm_all"]):
        return None
    K = cfg["K"]
    g = lambda r: [0.0, 1.0 / (1.0 - r)] + [1.0] * (K - 2)
    cands = {}
    for name, arr in (("late_anchored", lat.get("_rho_late_all")), ("immediate", lat["_rho_imm_all"])):
        if arr is not None and len(arr) and not np.isnan(arr[:, 1]).all():
            m, lo, hi = boot_median(arr[:, 1])
            cands[name] = {"rho2_hat": m, "rho2_ci95": [lo, hi], "n_units": int(np.sum(~np.isnan(arr[:, 1]))),
                           "valid": bool(0 <= m < 1), "gains": g(m) if 0 <= m < 1 else None}
    rf = lat.get("rho_fd_median")
    if rf is not None and len(rf) > 1 and rf[1] == rf[1]:
        cands["fd_inversion"] = {"rho2_hat": float(rf[1]), "valid": bool(0 <= rf[1] < 1),
                                 "gains": g(rf[1]) if 0 <= rf[1] < 1 else None}
    used = next((n for n in ("late_anchored", "immediate", "fd_inversion") if n in cands and cands[n]["valid"]), None)
    w_eff = lat.get("w_eff_immediate", (float("nan"),))[0]
    return {"method": "(e) TGS with R2-estimated gains", "K": K, "timesteps": cfg["timesteps"],
            "lcm_convention": cfg.get("lcm_convention"),
            "valid": used is not None, "estimator_used": used,
            "gains": cands[used]["gains"] if used else None,
            "rho2_hat": cands[used]["rho2_hat"] if used else None,
            "warning": None if used else "no estimator gave rho2 in [0,1): the Gaussian model does not describe "
                                         "this setting; do not use R2-estimated gains",
            "candidates": cands, "rho1_assumed_by_immediate_and_fd": float(cfg.get("rho1_assumed", 0.0)),
            "cK_over_rK_median (should be 1)": lat.get("cK_over_rK_median"),
            "w_eff_immediate": w_eff,
            "note": "Gain multiplies (e_id - e_txt) on the subject token: e(g) = e_txt + g (e_id - e_txt)."}


# -----------------------------------------------------------------------------
# Report
# -----------------------------------------------------------------------------

def fmt(d):
    if not d or "r2" not in d:
        return f"n={d.get('n', 0) if d else 0}"
    return (f"n={d['n']}, R²={d['r2']:.3f}, Pearson={d['pearson']:.3f}, Spearman={d['spearman']:.3f}, "
            f"median |err|={d['median_abs_err']:.4f} (median |effect|={d['median_abs_actual']:.4f})")


def report(run, res, cfg, gains):
    L = [f"# H2 summary: `{run}`", "",
         f"K={cfg['K']}, timesteps={cfg['timesteps']}, g0={cfg['g0_resolved']}, delta={cfg['delta']}, "
         f"{res['n_units']} units (subject × prompt × seed).", ""]
    for ro, o in res["readouts"].items():
        L += [f"## Readout `{ro}`  ({o['n_units']} units)", "",
              f"- levels (median): zero={o['levels_median']['zero']:.4f}, base={o['levels_median']['base']:.4f}, "
              f"ref={o['levels_median']['ref']:.4f}",
              f"- ĉ_k median [IQR]: " + ", ".join(f"{m:.4f} [{a:.4f},{b:.4f}]" for m, a, b in
                                                 zip(o["c_hat_median"], o["c_hat_q25"], o["c_hat_q75"])),
              f"- **additivity** (pair vs sum of single-step responses): {fmt(o['additivity'])}",
              f"- **H2, finite-difference prediction of test schedules**: {fmt(o['fd_prediction_all'])}",
              f"  - near g0 (max|Δg| ≤ 1): {fmt(o['fd_prediction_near'])}",
              f"  - far (max|Δg| > 1): {fmt(o['fd_prediction_far'])}"]
        if ro == "I_lat":
            L += [f"- ρ̂_k (late-anchored, no step-1 assumption): "
                  f"{None if o.get('rho_late_median') is None else np.round(o['rho_late_median'], 4).tolist()} "
                  f"(valid in {o.get('rho_late_valid_frac') or 0:.0%} of units)",
                  f"- ρ̂_k (immediate responses, assumes ρ₁): {np.round(o['rho_immediate_median'], 4).tolist()}",
                  f"- ρ̂_k (R2 inversion of ĉ): {np.round(o['rho_fd_median'], 4).tolist()} "
                  f"(valid in {o['rho_fd_valid_frac']:.0%} of units)",
                  f"- **theory (R2 with measured ρ̂) prediction**: {fmt(o['theory_prediction'])}",
                  f"- one-parameter Gaussian fit: w_eff={o.get('w_eff_immediate', ('nan', 0))[0]:.3g} "
                  f"(immediate, rms {o.get('w_eff_immediate', (0, float('nan')))[1]:.3g}); "
                  f"w_eff={o['w_eff_fd'][0]:.3g} (ĉ shape, rms {o['w_eff_fd'][1]:.3g})"]
        L += ["", "| test schedule | gains | actual (median) | fd-predicted (median) |", "|---|---|---|---|"]
        for n, v in sorted(o["per_test"].items()):
            L.append(f"| {n} | {np.round(v['gains'], 2).tolist()} | {v['actual_median']:.4f} | {v['pred_fd_median']:.4f} |")
        L.append("")
    if "fc_reference" in res:
        f = res["fc_reference"]
        m, lo, hi = f["uniform_boost_to_match_fc_linear_extrapolation"]
        L += ["## FastComposer reference (100 NFE)", "",
              f"- FaceNet sim: FastComposer {f['face_sim_median']:.4f} vs LCM base {f['base_face_sim_median']:.4f}; "
              f"CLIP-T FastComposer {f['clip_t_median']:.4f}",
              f"- uniform gain on steps ≥2 that would match FastComposer's FaceNet score, by LINEAR extrapolation "
              f"of ĉ: {m:.2f} [{lo:.2f}, {hi:.2f}] (only trustworthy if H1/H2 show linearity out that far)", ""]
    if gains:
        L += ["## Method (e) gains", ""]
        if not gains["valid"]:
            L += [f"**WARNING: {gains['warning']}**", ""]
        else:
            L += [f"Estimator used: `{gains['estimator_used']}` → "
                  f"`{json.dumps({k: gains[k] for k in ('K', 'timesteps', 'gains')})}`", ""]
        L += ["| estimator | ρ̂₂ | 95% CI | valid | gains |", "|---|---|---|---|---|"]
        for n, c in gains["candidates"].items():
            ci = c.get("rho2_ci95")
            L.append(f"| {n} | {c['rho2_hat']:.4f} | {'' if ci is None else f'[{ci[0]:.4f}, {ci[1]:.4f}]'} | "
                     f"{c['valid']} | {None if c['gains'] is None else np.round(c['gains'], 3).tolist()} |")
        L += ["", f"c_K / r_K (median, should be 1): {gains['cK_over_rK_median (should be 1)']}", ""]
    return "\n".join(L)


def plots(run, res, cfg):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    ts = cfg["timesteps"]
    ros = list(res["readouts"])
    fig, ax = plt.subplots(1, len(ros), figsize=(4.2 * len(ros), 3.4), squeeze=False)
    for a, ro in zip(ax[0], ros):
        t = res["readouts"][ro]["_tests"]
        act, prd, dist = (np.array([x[k] for x in t]) for k in ("actual", "pred_fd", "dist"))
        sc = a.scatter(prd, act, c=dist, s=6, cmap="viridis")
        lim = [min(prd.min(), act.min()), max(prd.max(), act.max())]
        a.plot(lim, lim, "k:", lw=0.8)
        a.set_xlabel("predicted Δ (sum ĉ_k Δg_k)"); a.set_ylabel("actual Δ"); a.set_title(ro)
    fig.colorbar(sc, ax=ax[0][-1], label="max |g − g0|")
    fig.tight_layout(); fig.savefig(os.path.join(run, "h2_prediction.png"), dpi=160); plt.close(fig)

    lat = res["readouts"].get("I_lat")
    if lat and lat.get("rho_immediate_median"):
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
        tt = np.arange(1, 1000)
        for w in (0.01, 0.1, 1.0):
            ax[0].plot(tt, gm.rho_at(tt, w), lw=0.8, label=f"theory w={w}")
        we = lat.get("w_eff_immediate", (float("nan"),))[0]
        if we == we:
            ax[0].plot(tt, gm.rho_at(tt, we), "k--", lw=0.9, label=f"fit w_eff={we:.2g}")
        RI = lat["_rho_imm_all"]
        ax[0].errorbar(ts, np.nanmedian(RI, 0), yerr=[np.nanmedian(RI, 0) - np.nanpercentile(RI, 25, 0),
                                                       np.nanpercentile(RI, 75, 0) - np.nanmedian(RI, 0)],
                       fmt="ko", ms=4, label="measured (immediate)")
        ax[0].set_xlabel("t"); ax[0].set_ylabel("ρ"); ax[0].invert_xaxis(); ax[0].legend(fontsize=7)
        K = cfg["K"]
        ax[1].bar(np.arange(K) - 0.2, lat["c_hat_median"], 0.4, label="ĉ_k measured")
        w = lat["w_eff_fd"][0]
        cth = gm.step_coeffs(np.array(ts), w)
        ax[1].bar(np.arange(K) + 0.2, cth / cth.sum() * np.sum(lat["c_hat_median"]), 0.4,
                  label=f"Gaussian, w_eff={w:.2g}")
        ax[1].set_xticks(range(K), [f"k={k + 1}\nt={t}" for k, t in enumerate(ts)]); ax[1].legend(fontsize=7)
        ax[1].set_ylabel("step response (latent units)")
        fig.tight_layout(); fig.savefig(os.path.join(run, "h2_rho_and_steps.png"), dpi=160); plt.close(fig)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run")
    a = p.parse_args()
    cfg = json.load(open(os.path.join(a.run, "config.json")))
    S = [json.loads(l) for l in open(os.path.join(a.run, "schedules.jsonl"))]
    I = [json.loads(l) for l in open(os.path.join(a.run, "immediate.jsonl"))]
    res = analyse(S, I, cfg)
    gains = gains_for_e(res, cfg)
    if gains:
        with open(os.path.join(a.run, "gains_e.json"), "w") as f:
            json.dump(gains, f, indent=1)
    txt = report(a.run, res, cfg, gains)
    with open(os.path.join(a.run, "summary.md"), "w") as f:
        f.write(txt + "\n")
    print(txt)
    plots(a.run, res, cfg)


if __name__ == "__main__":
    main()
