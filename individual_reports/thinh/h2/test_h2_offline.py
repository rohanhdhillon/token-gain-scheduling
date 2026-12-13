"""Offline end-to-end test of H2 (CPU, no downloads):  python thinh/h2/test_h2_offline.py

Drives h2_response.measure_unit + analyze_h2.analyse with a fake U-Net that returns the IDEAL
consistency function of the Gaussian model (feature variance w). In that model every H2 quantity is
known in closed form, so the whole measurement + estimation pipeline must recover it:
  c_hat_k = c_k / sum_{k>=2} c_k          rho_hat (R2 inversion of c_hat) = rho_k
  rho_hat (immediate) = rho_k     (both rho estimators given the true rho_1, which data cannot identify)
  additivity and fd prediction exact (R^2 = 1)
  w_eff = w                       gains_e: g2 = 1/(1 - rho_hat_2)
"""
from __future__ import annotations

import math
import os
import sys
from types import SimpleNamespace

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "h1"), os.path.join(HERE, "..", "theory")):
    sys.path.insert(0, p)
import analyze_h2 as an  # noqa: E402
import gaussian_model as gm  # noqa: E402
import h2_response as h2  # noqa: E402
import tgs_fastcomposer as tgs  # noqa: E402

W, MU_TXT, DELTA_ID = 0.3, 0.0, 1.0


def gaussian_world():
    abar = torch.tensor(gm.ABAR, dtype=torch.float32)

    def fake_unet(x, t, encoder_hidden_states):
        t = int(t)
        mu = encoder_hidden_states[:, 0, 0].view(-1, 1, 1, 1).float()
        a, s = abar[t].sqrt(), (1 - abar[t]).sqrt()
        sig = (abar[t] * W + 1 - abar[t]).sqrt()
        f = mu + (math.sqrt(W) / sig) * (x.float() - a * mu)
        return SimpleNamespace(sample=(x.float() - a * f) / s)

    fc = SimpleNamespace(device=torch.device("cpu"), dtype=torch.float32,
                         pipe=SimpleNamespace(scheduler=SimpleNamespace(alphas_cumprod=abar),
                                              unet=SimpleNamespace(config=SimpleNamespace(in_channels=4))))
    e_txt = torch.zeros(1, 77, 768); e_txt[0, 0, 0] = MU_TXT
    e_id = torch.zeros(1, 77, 768); e_id[0, 0, 0] = MU_TXT + DELTA_ID
    return fc, fake_unet, {"e_txt": e_txt, "e_id": e_id}


def run(K, rho1):
    fc, unet, conds = gaussian_world()
    ts = tgs.lcm_timesteps(K)
    g0 = [0.0] + [1.0] * (K - 1)
    tests = h2.default_test_schedules(K, ts)
    cfg = {"K": K, "delta": 0.25, "g0_resolved": g0, "timesteps": ts, "rho1_assumed": rho1}
    S, I = [], []
    for seed in range(3):
        rows, imm, unit, x0, _ = h2.measure_unit(fc, unet, conds, seed, ts, g0, 0.25, tests, chunk=64, decode=False)
        meta = {"subject": "s", "prompt_id": 0, "seed": seed}
        S += [{**meta, **r} for r in rows]
        I += [{**meta, **r} for r in imm]
    n_sched = len(h2.build_schedules(K, g0, 0.25, tests))
    assert len(S) == 3 * n_sched
    return an.analyse(S, I, cfg), cfg, ts


def check(K):
    ts0 = tgs.lcm_timesteps(K)
    rho = np.atleast_1d(gm.rho_at(np.array(ts0), W))
    res, cfg, ts = run(K, rho1=float(rho[0]))   # give the estimators the true rho_1 -> exact recovery
    lat = res["readouts"]["I_lat"]
    c = gm.step_coeffs(np.array(ts), W)
    np.testing.assert_allclose(lat["c_hat_median"], c / c[1:].sum(), atol=2e-3)  # units: I(base) = 1
    np.testing.assert_allclose(lat["rho_fd_median"], rho, atol=5e-3)
    np.testing.assert_allclose(lat["rho_immediate_median"], rho, atol=3e-3)
    np.testing.assert_allclose(lat["rho_late_median"], rho, atol=3e-3)   # needs no rho_1 at all
    assert abs(lat["cK_over_rK_median"] - 1) < 1e-3
    for key in ("additivity", "fd_prediction_all"):
        assert lat[key]["r2"] > 0.9999, (key, lat[key])
    assert lat["theory_prediction"]["r2"] > 0.99, lat["theory_prediction"]
    assert abs(math.log(lat["w_eff_fd"][0] / W)) < 0.1, lat["w_eff_fd"]
    assert abs(math.log(lat["w_eff_immediate"][0] / W)) < 0.1, lat["w_eff_immediate"]
    g = an.gains_for_e(res, cfg)
    expect_rho2 = rho[1]
    assert g["valid"] and g["estimator_used"] == "late_anchored", g
    for n in ("late_anchored", "immediate", "fd_inversion"):
        assert abs(g["candidates"][n]["rho2_hat"] - expect_rho2) < 3e-3, (n, g["candidates"][n])
    assert abs(g["rho2_hat"] - expect_rho2) < 3e-3 and abs(g["gains"][1] - 1 / (1 - expect_rho2)) < 1e-2, g
    print(f"   K={K}: c_hat={np.round(lat['c_hat_median'], 4).tolist()} vs theory {np.round(c / c[1:].sum(), 4).tolist()}")
    print(f"         rho_fd={np.round(lat['rho_fd_median'], 4).tolist()} vs rho {np.round(rho, 4).tolist()}")
    print(f"         fd-prediction R2={lat['fd_prediction_all']['r2']:.6f}  theory-prediction R2="
          f"{lat['theory_prediction']['r2']:.5f}  w_eff={lat['w_eff_fd'][0]:.3f}  gains_e={np.round(g['gains'], 4).tolist()}")


def test_estimators_exact():
    ts = np.array(tgs.lcm_timesteps(4))
    for w in (0.01, 0.3, 2.0):
        rho = np.atleast_1d(gm.rho_at(ts, w))
        c = gm.step_coeffs(ts, w)
        r_est, D = an.rho_from_fd(c / c.sum(), rho1=rho[0])   # exact given the true rho_1
        np.testing.assert_allclose(r_est, rho, atol=1e-6)
        np.testing.assert_allclose(D, 1 / c.sum(), rtol=1e-6)  # c normalised so I(ref) = 1
        r0, _ = an.rho_from_fd(c / c.sum(), rho1=0.0)        # default assumption: small bias only
        assert np.all(np.abs(r0[1:] - rho[1:]) < 0.03), (w, r0, rho)  # bias from rho_1 := 0 (0.021 at w=2)
        np.testing.assert_allclose(an.coeffs_from_rho(rho), c, atol=1e-12)


def test_h2_end_to_end_K4():
    check(4)


def test_h2_end_to_end_K8():
    check(8)


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print(f"ok  {t.__name__}")
    print(f"{len(tests)} tests passed")
