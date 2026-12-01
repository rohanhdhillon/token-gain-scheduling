"""H1 metrics: is eps_theta(x_t, t, e(g)) affine in the token gain g?

Given eps(g) for a grid of gains at ONE fixed state (x_t, t) -- the grid must contain 0 and 1 --
and optionally eps_null (empty prompt), compute:

per gain g
  rel_err_line  ||eps(g) - [eps(0) + g D]|| / (|g| ||D||),  D = eps(1) - eps(0)
                (deviation from the line through the two anchors, relative to the predicted
                 displacement; normalising by ||eps|| instead would hide everything under the noise)
  eff_gain      <eps(g) - eps(0), D> / ||D||^2       (= g if affine; < g means saturation)
  cos_to_delta  cos(eps(g) - eps(0), D)              (= 1 if the response keeps its direction)
  norm_ratio    ||eps(g) - eps(0)|| / (|g| ||D||)

per state
  r2_fit_<lo>_<hi>  R^2 of the least-squares affine fit over gains in [lo, hi]
  curvature         ||C|| / ||B|| of the quadratic fit eps(g) ~ A + g B + g^2 C on the full grid
  delta_norm, text_guidance_norm (||eps_txt - eps_null||), identity_to_text_ratio
  cfg@s: R3 test. one-pass TGS  eps(s) + (s-1)(eps_txt - eps_null)  vs two-pass CFG
         eps_null + s (eps_id - eps_null):
           err_vs_identity_term = ||diff|| / ||s D||   (== rel_err_line(s), reported for clarity)
           err_vs_guidance      = ||diff|| / ||cfg - eps_null||
           cos_guidance         = cos(onepass - eps_null, cfg - eps_null)
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

import torch


def _idx(grid: Sequence[float], value: float) -> Optional[int]:
    for i, g in enumerate(grid):
        if abs(g - value) < 1e-9:
            return i
    return None


def _r2_affine(G: torch.Tensor, E: torch.Tensor) -> float:
    gc = G - G.mean()
    Ec = E - E.mean(0, keepdim=True)
    B = (gc[:, None] * Ec).sum(0) / (gc ** 2).sum()
    res = Ec - gc[:, None] * B[None]
    ss_tot = (Ec ** 2).sum()
    return float(1 - (res ** 2).sum() / ss_tot) if ss_tot > 0 else float("nan")


def affinity_metrics(
    eps: torch.Tensor,
    g_grid: Sequence[float],
    eps_null: Optional[torch.Tensor] = None,
    fit_ranges: Sequence[Tuple[float, float]] = ((0.0, 1.5), (0.0, 3.0), (0.0, 6.0)),
    cfg_scales: Sequence[float] = (1.5, 2.0, 3.0, 5.0),
) -> Tuple[List[Dict], Dict]:
    g_grid = [float(g) for g in g_grid]
    i0, i1 = _idx(g_grid, 0.0), _idx(g_grid, 1.0)
    if i0 is None or i1 is None:
        raise ValueError("g_grid must contain 0 and 1")
    E = eps.reshape(len(g_grid), -1).detach().cpu().double()  # CPU: MPS has no float64
    G = torch.tensor(g_grid, dtype=torch.float64, device=E.device)
    e0, e1 = E[i0], E[i1]
    D = e1 - e0
    Dn = D.norm()

    per_g = []
    for j, g in enumerate(g_grid):
        dev = E[j] - e0
        res = E[j] - (e0 + g * D)
        rec = {"g": g, "eff_gain": float(dev @ D / Dn ** 2)}
        if g != 0:
            rec["rel_err_line"] = float(res.norm() / (abs(g) * Dn))
            rec["norm_ratio"] = float(dev.norm() / (abs(g) * Dn))
            rec["cos_to_delta"] = float(dev @ D / (dev.norm() * Dn + 1e-30))
        else:
            rec["rel_err_line"] = rec["norm_ratio"] = rec["cos_to_delta"] = float("nan")
        per_g.append(rec)

    st: Dict = {"delta_norm": float(Dn), "eps_txt_norm": float(e0.norm())}
    for lo, hi in fit_ranges:
        m = (G >= lo - 1e-9) & (G <= hi + 1e-9)
        if int(m.sum()) >= 3:
            st[f"r2_fit_{lo:g}_{hi:g}"] = _r2_affine(G[m], E[m])
    X = torch.stack([torch.ones_like(G), G, G ** 2], 1)
    coef = torch.linalg.lstsq(X, E).solution  # [3, D]
    st["curvature"] = float(coef[2].norm() / (coef[1].norm() + 1e-30))

    if eps_null is not None:
        en = eps_null.reshape(-1).detach().cpu().double()
        tg = e0 - en
        st["text_guidance_norm"] = float(tg.norm())
        st["identity_to_text_ratio"] = float(Dn / (tg.norm() + 1e-30))
        for s in cfg_scales:
            js = _idx(g_grid, s)
            if js is None:
                continue
            cfg = en + s * (e1 - en)
            onepass = E[js] + (s - 1) * tg
            diff = (onepass - cfg).norm()
            st[f"cfg{s:g}_err_vs_identity_term"] = float(diff / (s * Dn))
            st[f"cfg{s:g}_err_vs_guidance"] = float(diff / ((cfg - en).norm() + 1e-30))
            a, b = onepass - en, cfg - en
            st[f"cfg{s:g}_cos_guidance"] = float(a @ b / (a.norm() * b.norm() + 1e-30))
    return per_g, st


def nanmedian(xs):
    xs = sorted(x for x in xs if x is not None and not math.isnan(x))
    if not xs:
        return float("nan")
    n = len(xs)
    return xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2])
