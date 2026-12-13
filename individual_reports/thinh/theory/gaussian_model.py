"""Closed-form Gaussian model of conditioning schedules (Token-Gain Scheduling, R1-R3).

One feature direction, clean data x0 | c ~ N(mu_c, w). VP forward process
    x_t = a_t x0 + s_t xi,   a_t = sqrt(abar_t),  s_t = sqrt(1 - abar_t).
All results are stated in derivations.md; this module implements them and the
discrete samplers used to check them numerically.
"""
from __future__ import annotations

import numpy as np

# ----------------------------------------------------------------------------
# Noise schedule (Stable Diffusion v1.5: scaled_linear, 1000 steps)
# ----------------------------------------------------------------------------

def sd15_alphas_cumprod(T: int = 1000, beta_start: float = 0.00085, beta_end: float = 0.012) -> np.ndarray:
    betas = np.linspace(beta_start ** 0.5, beta_end ** 0.5, T, dtype=np.float64) ** 2
    return np.cumprod(1.0 - betas)


ABAR = sd15_alphas_cumprod()
FINAL_ABAR = float(ABAR[0])  # SD1.5 uses set_alpha_to_one=False -> final "prev" alpha is abar[0]


def snr(abar):
    abar = np.asarray(abar, dtype=np.float64)
    return abar / (1.0 - abar)


def rho(abar, w):
    """rho_t = a_t sqrt(w) / sigma_t = (1 + 1/(gamma_t w))^(-1/2) = corr(x0, x_t)."""
    return (1.0 + 1.0 / (snr(abar) * np.asarray(w, dtype=np.float64))) ** -0.5


def rho_at(t, w):
    return rho(ABAR[np.asarray(t)], w)


# ----------------------------------------------------------------------------
# Sampler timesteps
# ----------------------------------------------------------------------------

def ddim_timesteps(n: int, T: int = 1000, steps_offset: int = 1) -> np.ndarray:
    """diffusers DDIMScheduler 'leading' spacing used by SD1.5 (981, 961, ..., 1 for n=50)."""
    ratio = T // n
    return (np.arange(0, n) * ratio)[::-1] + steps_offset


def pndm_timesteps(n: int, T: int = 1000, steps_offset: int = 1) -> np.ndarray:
    """diffusers PNDMScheduler with skip_prk_steps=True (what FastComposer runs). n+1 entries,
    the second timestep is repeated (981, 961, 961, 941, ...)."""
    ratio = T // n
    ts = np.arange(0, n) * ratio + steps_offset
    plms = np.concatenate([ts[:-1], ts[-2:-1], ts[-1:]])[::-1]
    return plms


def lcm_timesteps(K: int, convention: str = "linspace", original_steps: int = 50, T: int = 1000) -> np.ndarray:
    """LCMScheduler timesteps. Two conventions exist across diffusers releases:
    'skip'     : origin[::-skip][:K]                    -> K=4: 999, 759, 519, 279
    'linspace' : origin[::-1][floor(linspace(0,50,K))]  -> K=4: 999, 759, 499, 259
    Always confirm against pipe.scheduler.timesteps in the environment you actually use."""
    k = T // original_steps
    origin = np.arange(1, original_steps + 1) * k - 1
    if convention == "skip":
        skip = len(origin) // K
        return origin[::-skip][:K]
    if convention == "linspace":
        idx = np.floor(np.linspace(0, len(origin), K, endpoint=False)).astype(int)
        return origin[::-1][idx]
    raise ValueError(convention)


# ----------------------------------------------------------------------------
# Optimal (Bayes) denoiser of the Gaussian model -- affine in x and in mu
# ----------------------------------------------------------------------------

def x0_hat(x, abar, mu, w):
    a = np.sqrt(abar)
    sig2 = abar * w + (1.0 - abar)
    return mu + (a * w / sig2) * (x - a * mu)


def eps_hat(x, abar, mu, w):
    a, s = np.sqrt(abar), np.sqrt(1.0 - abar)
    return (x - a * x0_hat(x, abar, mu, w)) / s


def ode_map_to_zero(x, abar, mu, w):
    """Exact probability-flow-ODE map x_t -> x_0 (the ideal consistency function):
    x_0 - mu = (sqrt(w)/sigma_t) (x_t - a_t mu)."""
    a = np.sqrt(abar)
    sig = np.sqrt(abar * w + (1.0 - abar))
    return mu + (np.sqrt(w) / sig) * (x - a * mu)


# ----------------------------------------------------------------------------
# Closed-form results
# ----------------------------------------------------------------------------

def kappa_ode(t_tau, w):
    """R1: fraction of the identity mean shift reached when conditioning starts at t_tau
    under deterministic (PF-ODE) sampling."""
    return 1.0 - rho_at(t_tau, w)


def kappa_sde(t_tau, w):
    """R1': same, under the reverse SDE / ancestral sampling (noise re-injection)."""
    return 1.0 - rho_at(t_tau, w) ** 2


def step_coeffs(ts, w):
    """R2: c_k = (1 - rho_k) prod_{j>k} rho_j for a K-step consistency sampler.
    Final identity shift = Delta * sum_k g_k c_k."""
    r = rho_at(np.asarray(ts), w)
    r = np.atleast_1d(r)
    K = len(r)
    c = np.empty(K)
    for k in range(K):
        c[k] = (1.0 - r[k]) * np.prod(r[k + 1:])
    return c


def transfer(gains, ts, w):
    """T_g(w) = sum_k g_k c_k(w): identity transfer in units of Delta."""
    return float(np.dot(np.asarray(gains, dtype=np.float64), step_coeffs(ts, w)))


def transfer_fastcomposer(s, t_tau, w):
    """Identity transfer of FastComposer (CFG scale s, ODE sampler, identity from t_tau):
    s * (1 - rho_tau), in units of Delta = mu_id - mu_txt (Lemma 1 + R1)."""
    return s * kappa_ode(t_tau, w)


def r2_init_gains(ts, w, first_identity_step: int = 1):
    """Proposal's initialisation: g = 0 before the first identity step j, g_j = 1/(1-rho_j),
    g_k = 1 afterwards -> recovers exactly Delta (the un-amplified identity mean)."""
    r = np.atleast_1d(rho_at(np.asarray(ts), w))
    g = np.ones(len(ts))
    g[:first_identity_step] = 0.0
    g[first_identity_step] = 1.0 / (1.0 - r[first_identity_step])
    return g


def fit_gains(ts, w_grid, target_fn, fixed_zero=(0,), ridge: float = 1e-4, prior: float = 1.0):
    """Least-squares filter design: choose g so that sum_k g_k c_k(w) ~= target(w) over w_grid.
    Gains listed in fixed_zero are pinned to 0 (delayed conditioning). Small ridge toward `prior`."""
    K = len(ts)
    C = np.stack([step_coeffs(ts, w) for w in w_grid])  # [W, K]
    y = np.array([target_fn(w) for w in w_grid])
    free = [k for k in range(K) if k not in fixed_zero]
    A = C[:, free]
    lhs = A.T @ A + ridge * np.eye(len(free))
    rhs = A.T @ y + ridge * prior * np.ones(len(free))
    gf = np.linalg.solve(lhs, rhs)
    g = np.zeros(K)
    g[free] = gf
    resid = C @ g - y
    return g, float(np.sqrt(np.mean(resid ** 2)) / np.sqrt(np.mean(y ** 2)))


def estimate_rho_from_immediate_response(r_k, r_ref, rho_ref: float = 0.0):
    """H2 estimator. In the model, d x0_hat^(k) / d g_k = (1 - rho_k) Delta for EVERY sample.
    Given the measured immediate response r_k (projected on the identity direction) at step k and a
    reference response r_ref at a step whose rho_ref is ~0 (t=999), rho_k = 1 - (1-rho_ref) r_k/r_ref."""
    return 1.0 - (1.0 - rho_ref) * (np.asarray(r_k) / r_ref)


# ----------------------------------------------------------------------------
# Discrete samplers on the Gaussian model (for numerical verification)
# ----------------------------------------------------------------------------

def ddim_sample(x, ts, mu_schedule, w, eta=0.0, rng=None, cfg=None):
    """DDIM(eta) with the exact Gaussian denoiser.
    mu_schedule[i]: conditional mean used at step i (or a pair (mu_uncond, mu_cond) if cfg is a scale).
    Returns x0_hat at the last step (what the decoder would see)."""
    x = np.array(x, dtype=np.float64, copy=True)
    for i, t in enumerate(ts):
        ab = ABAR[t]
        ab_prev = ABAR[ts[i + 1]] if i + 1 < len(ts) else FINAL_ABAR
        if cfg is None:
            e = eps_hat(x, ab, mu_schedule[i], w)
        else:
            mu_u, mu_c = mu_schedule[i]
            e_u, e_c = eps_hat(x, ab, mu_u, w), eps_hat(x, ab, mu_c, w)
            e = e_u + cfg * (e_c - e_u)
        x0 = (x - np.sqrt(1 - ab) * e) / np.sqrt(ab)
        if i + 1 == len(ts):
            return x0
        sigma = eta * np.sqrt((1 - ab_prev) / (1 - ab)) * np.sqrt(1 - ab / ab_prev)
        x = np.sqrt(ab_prev) * x0 + np.sqrt(np.maximum(1 - ab_prev - sigma ** 2, 0.0)) * e
        if eta > 0:
            x = x + sigma * rng.standard_normal(x.shape)
    return x


def consistency_sample(x, ts, gains, mu_txt, delta, w, rng):
    """K-step multistep consistency sampling (LCM) with the ideal consistency function
    (exact ODE map) and token gain g_k -> conditional mean mu_txt + g_k * delta."""
    x = np.array(x, dtype=np.float64, copy=True)
    x0 = None
    for k, t in enumerate(ts):
        mu_k = mu_txt + gains[k] * delta
        x0 = ode_map_to_zero(x, ABAR[t], mu_k, w)
        if k + 1 < len(ts):
            ab_next = ABAR[ts[k + 1]]
            x = np.sqrt(ab_next) * x0 + np.sqrt(1 - ab_next) * rng.standard_normal(x.shape)
    return x0


def text_phase_state(n, t, mu_txt, w, rng):
    """Samples of the text-only marginal at time t (the 'subject-independent state')."""
    ab = ABAR[t]
    return np.sqrt(ab) * mu_txt + np.sqrt(ab * w + 1 - ab) * rng.standard_normal(n)
