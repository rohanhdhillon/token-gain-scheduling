"""Numerically verify R1-R3 (derivations.md) under the SD1.5 noise schedule and emit the
closed-form tables / initial gain schedules used downstream (method (e), Brian's init).

    python thinh/theory/check_theory.py            # prints report, writes thinh/theory/out/
Requires numpy; matplotlib optional (figures).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gaussian_model as gm  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
N_MC = 400_000
W_TEST = [0.01, 0.1, 1.0]
CFG_S = 5.0
FC_DELAY_ITERS = 11  # FastComposer start_merge_step=10 -> iterations 0..10 are text-only


def line(s=""):
    print(s)
    REPORT.append(s)


REPORT: list[str] = []


def check_r1(rng):
    line("== R1: late conditioning, deterministic vs stochastic sampler ==")
    line("kappa = (E[x0] - mu_txt)/Delta;  theory ODE: 1-rho_tau,  SDE: 1-rho_tau^2")
    mu_txt, delta = 0.3, 1.0
    rows = []
    for n_steps in (50, 500):
        ts = gm.ddim_timesteps(n_steps)
        for frac in (0.1, 0.22, 0.4, 0.6):
            i_sw = int(round(frac * n_steps))
            tau = int(ts[i_sw])
            for w in W_TEST:
                for eta, theory in ((0.0, gm.kappa_ode(tau, w)), (1.0, gm.kappa_sde(tau, w))):
                    mus = [mu_txt if i < i_sw else mu_txt + delta for i in range(n_steps)]
                    x = gm.text_phase_state(N_MC, ts[0], mu_txt, w, rng)  # exact text marginal at t_0
                    x0 = gm.ddim_sample(x, ts, mus, w, eta=eta, rng=rng)
                    kap = (x0.mean() - mu_txt) / delta
                    rows.append((n_steps, tau, w, eta, kap, float(theory), x0.var() / w))
    line(f"{'steps':>5} {'tau':>4} {'w':>5} {'eta':>3} {'kappa_sim':>9} {'theory':>7} {'|err|':>6} {'Var/w':>6}")
    for r in rows:
        line(f"{r[0]:5d} {r[1]:4d} {r[2]:5.2f} {r[3]:3.0f} {r[4]:9.4f} {r[5]:7.4f} {abs(r[4]-r[5]):6.4f} {r[6]:6.3f}")
    errs = [abs(r[4] - r[5]) for r in rows if r[0] == 500]
    line(f"max |err| at 500 steps: {max(errs):.4f} (discretisation + Monte Carlo)")
    line("Var/w < 1 at small w is NOT a mean effect: the decoded x0_hat is a posterior mean at t=1, which")
    line("shrinks variance by rho_1^2 (=0.86 at w=0.01), plus first-order discretisation error at 50 steps.")
    line()
    return rows


def check_lemma1(rng):
    line("== Lemma 1: CFG(s) on (mu_null, mu_c)  ==  unguided sampling of mean mu_null + s(mu_c - mu_null) ==")
    ts = gm.ddim_timesteps(50)
    mu_n, mu_c, w = -0.2, 0.5, 0.3
    x = rng.standard_normal(10_000)
    a = gm.ddim_sample(x, ts, [(mu_n, mu_c)] * 50, w, cfg=CFG_S)
    b = gm.ddim_sample(x, ts, [mu_n + CFG_S * (mu_c - mu_n)] * 50, w)
    line(f"max |difference| over 10k paths: {np.abs(a - b).max():.2e}  (exact up to float error)")
    line()


def check_fastcomposer_transfer(rng):
    line("== FastComposer identity transfer (CFG s=5, 50-step ODE sampler, 11-iteration delay) ==")
    line("identity component of E[x0] in units of Delta; theory s*(1-rho_tau)")
    ts = gm.ddim_timesteps(50)
    tau = int(ts[FC_DELAY_ITERS])
    mu_n, mu_txt, delta = 0.0, 0.3, 1.0
    out = {}
    for w in W_TEST:
        sched = [(mu_n, mu_txt) if i < FC_DELAY_ITERS else (mu_n, mu_txt + delta) for i in range(50)]
        base = mu_n + CFG_S * (mu_txt - mu_n)  # effective text-phase mean under CFG (Lemma 1)
        x = gm.text_phase_state(N_MC, ts[0], base, w, rng)
        x0 = gm.ddim_sample(x, ts, sched, w, cfg=CFG_S)
        sim = (x0.mean() - base) / delta
        th = gm.transfer_fastcomposer(CFG_S, tau, w)
        out[w] = th
        line(f"w={w:5.2f}  tau={tau}  sim={sim:7.4f}  theory={th:7.4f}")
    line(f"(PNDM, which FastComposer actually runs, repeats a timestep: first identity eval is at "
         f"t={gm.pndm_timesteps(50)[FC_DELAY_ITERS]} instead of {tau}.)")
    line()
    return tau


def check_r2(rng):
    line("== R2: K-step consistency sampler with per-step gains ==")
    line("identity shift / Delta: Monte Carlo vs closed form sum_k g_k c_k; output variance / w")
    mu_txt, delta = 0.3, 1.0
    for K in (4, 8):
        ts = gm.lcm_timesteps(K, "linspace")
        for w in W_TEST:
            for g in (np.r_[0, np.ones(K - 1)], rng.uniform(0, 3, K)):
                x = gm.text_phase_state(N_MC, ts[0], mu_txt, w, rng)
                x0 = gm.consistency_sample(x, ts, g, mu_txt, delta, w, rng)
                sim = (x0.mean() - mu_txt) / delta
                th = gm.transfer(g, ts, w)
                line(f"K={K} w={w:5.2f} g={np.array2string(g, precision=2, separator=',')}: "
                     f"sim={sim:7.4f} theory={th:7.4f} Var/w={x0.var()/w:5.3f}")
    line()


def tables(tau_fc):
    line("== Closed-form tables ==")
    line(f"FastComposer target uses tau={tau_fc} (PNDM, start_merge_step=10), CFG s={CFG_S}")
    data = {"fastcomposer": {"cfg_scale": CFG_S, "tau": tau_fc, "start_merge_step": FC_DELAY_ITERS - 1},
            "schedules": []}
    w_grid = np.logspace(-2, 0, 41)
    for conv in ("linspace", "skip"):
        for K in (2, 4, 8):
            ts = gm.lcm_timesteps(K, conv)
            line(f"-- K={K}, LCM timesteps ({conv}): {ts.tolist()}")
            entry = {"K": K, "lcm_convention": conv, "timesteps": ts.tolist(), "per_w": {}}
            for w in W_TEST:
                r = np.atleast_1d(gm.rho_at(ts, w))
                c = gm.step_coeffs(ts, w)
                naive = gm.transfer(np.r_[0, np.ones(K - 1)], ts, w) if K > 1 else float("nan")
                g_init = gm.r2_init_gains(ts, w)
                fc = gm.transfer_fastcomposer(CFG_S, tau_fc, w)
                line(f"   w={w:5.2f} rho={np.round(r,3).tolist()}  c={np.round(c,3).tolist()}")
                line(f"            naive(0,1,..1) transfer={naive:.3f}   FastComposer target={fc:.3f}"
                     f"   R2 init g={np.round(g_init,3).tolist()}")
                entry["per_w"][str(w)] = {"rho": r.tolist(), "c": c.tolist(), "naive_transfer": naive,
                                          "fastcomposer_transfer": fc, "r2_init_gains": g_init.tolist()}
            fits = {}
            for name, target in (("match_plain_identity", lambda w: 1.0),
                                 ("match_fastcomposer", lambda w: gm.transfer_fastcomposer(CFG_S, tau_fc, w))):
                g, rel = gm.fit_gains(ts, w_grid, target)
                fits[name] = {"gains": g.tolist(), "rel_rmse": rel}
                line(f"   LS fit over w in [0.01,1] to {name}: g={np.round(g,3).tolist()}  rel.RMSE={rel:.3f}")
            entry["fits"] = fits
            data["schedules"].append(entry)
    line()
    return data, w_grid


def figures(tau_fc, w_grid, data):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        line("(matplotlib not available: skipping figures)")
        return
    t = np.arange(1, 1000)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for w, col in zip(W_TEST, ("#1f77b4", "#ff7f0e", "#2ca02c")):
        ax[0].plot(t, gm.kappa_ode(t, w), color=col, label=f"ODE, w={w}")
        ax[0].plot(t, gm.kappa_sde(t, w), color=col, ls="--", label=f"SDE, w={w}")
    ax[0].axvline(tau_fc, color="k", lw=0.8, ls=":")
    ax[0].text(tau_fc, 0.02, " FastComposer\n switch", fontsize=7)
    ax[0].set_xlabel("conditioning start time τ")
    ax[0].set_ylabel("identity transfer κ(τ)")
    ax[0].set_title("R1: late conditioning")
    ax[0].legend(fontsize=6)
    ws = w_grid
    ts4 = gm.lcm_timesteps(4, "linspace")
    fits4 = next(s for s in data["schedules"] if s["K"] == 4 and s["lcm_convention"] == "linspace")["fits"]
    ax[1].plot(ws, [gm.transfer_fastcomposer(CFG_S, tau_fc, w) for w in ws], "k", label="FastComposer (s=5, 100 NFE)")
    ax[1].plot(ws, [gm.transfer([0, 1, 1, 1], ts4, w) for w in ws], label="LCM K=4, g=(0,1,1,1)")
    ax[1].plot(ws, [gm.transfer(gm.r2_init_gains(ts4, 0.1), ts4, w) for w in ws], label="R2 init (w=0.1)")
    ax[1].plot(ws, [gm.transfer(fits4["match_fastcomposer"]["gains"], ts4, w) for w in ws], "--",
               label="LS fit to FastComposer")
    ax[1].set_xscale("log")
    ax[1].set_xlabel("feature variance w")
    ax[1].set_ylabel("transfer T(w) [units of Δ]")
    ax[1].set_title("R2: schedule as a filter over features")
    ax[1].legend(fontsize=6)
    fig.tight_layout()
    path = os.path.join(OUT, "theory_figures.png")
    fig.savefig(path, dpi=160)
    line(f"figure: {path}")


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(0)
    check_r1(rng)
    check_lemma1(rng)
    check_fastcomposer_transfer(rng)
    # Targets use the switch time of the sampler FastComposer actually runs (PNDM): t=781.
    tau_fc = int(gm.pndm_timesteps(50)[FC_DELAY_ITERS])
    check_r2(rng)
    data, w_grid = tables(tau_fc)
    with open(os.path.join(OUT, "closed_form_schedules.json"), "w") as f:
        json.dump(data, f, indent=1)
    figures(tau_fc, w_grid, data)
    with open(os.path.join(OUT, "report.txt"), "w") as f:
        f.write("\n".join(REPORT) + "\n")


if __name__ == "__main__":
    main()
