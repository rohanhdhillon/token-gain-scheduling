# Token-Gain Scheduling: closed-form analysis (R1–R3)

Owner: Thinh. Code: [gaussian_model.py](gaussian_model.py) implements every formula below, and
[check_theory.py](check_theory.py) verifies each one numerically under the SD v1.5 noise schedule.
Its output is in [out/report.txt](out/report.txt), [out/closed_form_schedules.json](out/closed_form_schedules.json)
and [out/theory_figures.png](out/theory_figures.png).

---

## 0. Setup and assumptions

**Forward process (VP, SD v1.5).**
$x_t = a_t x_0 + s_t\xi$, $\xi\sim\mathcal N(0,I)$, $a_t=\sqrt{\bar\alpha_t}$, $s_t=\sqrt{1-\bar\alpha_t}$,
with SNR $\gamma_t = a_t^2/s_t^2$. In continuous time, $\dot a_t = -\tfrac12\beta_t a_t$.

**Data model.** Given a condition $c$, the clean latent is Gaussian with a condition-dependent mean
and a shared covariance:
$$x_0\mid c\ \sim\ \mathcal N(\mu_c,\ \Sigma).$$
Everything below is linear and diagonal in the eigenbasis of $\Sigma$. So it suffices to study one
eigendirection ("feature") with variance $w$ and scalar means. Large $w$ means a coarse, high-variance
direction (pose, layout, background). Small $w$ means a fine, low-variance direction (identity detail).

Conditions used: $\varnothing$ (empty prompt), txt (prompt with the plain class word), id (prompt with
FastComposer's fused token). Write
$$\Delta = \mu_{\text{id}}-\mu_{\text{txt}} \qquad(\text{the identity shift}).$$

| | Assumption | Tested by |
|---|---|---|
| **A1** | Shared covariance $\Sigma$ across conditions (conditioning moves only the mean) | limitation, §8 |
| **A2** | Token gain acts affinely on the mean: $e(g)=e_{\text{txt}}+g(e_{\text{id}}-e_{\text{txt}})\ \Rightarrow\ \mu(g)=\mu_{\text{txt}}+g\Delta$ | **H1** (the ε-space version, §7) |
| **A3** | The network is the Bayes-optimal denoiser of this model | limitation |
| **A4** | "Subject-independent state": when identity conditioning starts at $\tau$, $x_\tau$ is distributed as the text-only marginal at $\tau$ | holds by construction of the delay |

**Key quantities.** The noisy marginal is $x_t\mid c\sim\mathcal N(a_t\mu_c,\sigma_t^2)$ with
$\sigma_t^2=a_t^2w+s_t^2$. Define
$$\boxed{\rho_t=\frac{a_t\sqrt w}{\sigma_t}=\Big(1+\frac{1}{\gamma_t w}\Big)^{-1/2}=\operatorname{corr}(x_0,x_t).}$$
$\rho_t$ rises from $\approx0$ (pure noise) to $1$ (clean). It is the fraction of the feature that is
already decided at time $t$, and it is larger for larger $w$: coarse features are decided earlier.
This is the "outline first, details later" effect of Wang & Vastola [12].

**Optimal denoiser (Tweedie).**
$$\hat x_0(x_t;\mu)=\mu+\frac{a_tw}{\sigma_t^2}(x_t-a_t\mu),\qquad
\hat\epsilon(x_t;\mu)=\frac{x_t-a_t\hat x_0}{s_t}.$$
Both are **affine in $\mu$**, with coefficients that do not depend on $\mu$:
$\partial\hat x_0/\partial\mu = 1-\rho_t^2$.

**Exact ODE map / ideal consistency function.** The probability-flow ODE of $\mathcal N(\mu,w)$ maps
$$f_t(x;\mu)=\mu+\frac{\sqrt w}{\sigma_t}\,(x-a_t\mu)\qquad(x_t\mapsto x_0).$$
This is affine in $\mu$ with $\partial f_t/\partial\mu = 1-\rho_t$.

*Proof.* Let $y_t=x_t-a_t\mu$. The VP PF-ODE is $\dot x=-\tfrac12\beta(x+\nabla\log p_t)$ with
$\nabla\log p_t=-y/\sigma_t^2$. Together with $\dot a=-\tfrac12\beta a$ this gives
$\dot y=\tfrac12\beta\,y\,(1/\sigma_t^2-1)$. Since $1-\sigma_t^2=a_t^2(1-w)$ and
$\tfrac{d}{dt}\sigma_t^2=\beta a_t^2(1-w)$, we get $\tfrac{d}{dt}\log\sigma_t=\tfrac12\beta(1/\sigma_t^2-1)$.
So $\dot y=y\,\tfrac{d}{dt}\log\sigma_t$, i.e. $y_t\propto\sigma_t$. Finally $\sigma_0=\sqrt w$. ∎

---

## 1. Lemma 1: CFG is mean extrapolation

Because $\hat\epsilon$ is affine in $\mu$ with $\mu$-independent coefficients, any affine combination
of predictions whose weights sum to 1 is the prediction at the combined mean:
$$\hat\epsilon_\varnothing+s(\hat\epsilon_c-\hat\epsilon_\varnothing)=\hat\epsilon\big(x_t;\ \mu_\varnothing+s(\mu_c-\mu_\varnothing)\big).$$
So under A1 and A3, **sampling with CFG scale $s$ is exactly unguided sampling of
$\mathcal N(\mu_\varnothing+s(\mu_c-\mu_\varnothing),w)$**, at every step and with any sampler.
*Check:* the two samplers agree to $10^{-14}$.

## 2. R3: CFG decomposition, and an identity term computable in one pass

This is an exact algebraic identity, for any network:
$$\epsilon_\varnothing+s(\epsilon_{\text{id}}-\epsilon_\varnothing)
=\underbrace{\epsilon_{\text{txt}}+s(\epsilon_{\text{id}}-\epsilon_{\text{txt}})}_{\text{identity amplification}}
+\underbrace{(s-1)(\epsilon_{\text{txt}}-\epsilon_\varnothing)}_{\text{generic text guidance}}.$$
Under A2, $\epsilon(e(g))=\epsilon_{\text{txt}}+g(\epsilon_{\text{id}}-\epsilon_{\text{txt}})$. The
identity term is then **one forward pass at gain $g=s$**:
$$\epsilon_{\text{CFG}}(s)=\epsilon(e(s))+(s-1)(\epsilon_{\text{txt}}-\epsilon_\varnothing).$$
The second term does not depend on the subject. It is the part that a guidance-distilled sampler
(LCM-LoRA) has already absorbed. In mean terms (Lemma 1), FastComposer's identity phase targets
$\mu_\varnothing+s(\mu_{\text{txt}}-\mu_\varnothing)+s\Delta$. The identity component is $s\Delta$:
**FastComposer amplifies the identity shift $s=5\times$.**

The gap between one-pass and two-pass is exactly the departure from affinity at $g=s$:
$\epsilon_{\text{TGS}}-\epsilon_{\text{CFG}}=\epsilon(e(s))-[\epsilon_{\text{txt}}+s(\epsilon_{\text{id}}-\epsilon_{\text{txt}})]$.
This is the quantity H1 measures (§7).

## 3. R1: late conditioning acts as a filter on features

**Theorem R1 (deterministic sampler).** Assume A1, A3 and A4, with conditioning switching from txt
to id at time $\tau$ and the PF-ODE used for $t\le\tau$. Then, for every sample,
$$x_0=\mu_{\text{txt}}+\kappa_\tau\Delta+\frac{\sqrt w}{\sigma_\tau}\big(x_\tau-a_\tau\mu_{\text{txt}}\big),
\qquad \boxed{\kappa^{\text{ODE}}_\tau=1-\rho_\tau},$$
so $\mathbb E[x_0]=\mu_{\text{txt}}+(1-\rho_\tau)\Delta$ and $\operatorname{Var}x_0=w$.
*Proof.* Apply the ODE map $f_\tau(\cdot;\mu_{\text{id}})$ to $x_\tau$, then take the expectation
under $x_\tau\sim\mathcal N(a_\tau\mu_{\text{txt}},\sigma_\tau^2)$:
$\mathbb E[x_0]-\mu_{\text{id}}=\frac{\sqrt w}{\sigma_\tau}a_\tau(\mu_{\text{txt}}-\mu_{\text{id}})=-\rho_\tau\Delta$. ∎

Two things follow:
- The standardized "layout" part of $x_\tau$ carries through unchanged (pathwise, $\operatorname{corr}(x_0,x_\tau)=1$). Only the mean moves, by $\kappa\Delta$.
- The transfer $1-\rho_\tau(w)$ is a **low-pass filter in $w$**. Fine, low-variance features
  (identity) get nearly all of the shift. Coarse, high-variance features (layout set by the prompt)
  get little of it. This is the closed-form reason the delay keeps the layout while keeping the identity.

**Theorem R1′ (stochastic sampler, a prediction for H3).** Under the reverse SDE, or ancestral
sampling, from $\tau$:
$x_0\mid x_\tau\sim p_{\text{id}}(x_0\mid x_\tau)=\mathcal N\big(\hat x_0(x_\tau;\mu_{\text{id}}),\,w(1-\rho_\tau^2)\big)$. Hence
$$\boxed{\kappa^{\text{SDE}}_\tau=1-\rho_\tau^2\ \ge\ \kappa^{\text{ODE}}_\tau},\qquad
\operatorname{corr}(x_0,x_\tau)=\rho_\tau\ (<1).$$
At the same delay, re-injecting noise transfers **more identity** and keeps **less of the layout**.
H3 predicts the first half; the second half is the cost to report alongside it.

Numbers ($\tau=781$, FastComposer's actual first identity step under PNDM):

| $w$ | 0.01 | 0.1 | 1 |
|---|---|---|---|
| $\kappa^{\text{ODE}}$ | 0.979 | 0.933 | 0.792 |
| $\kappa^{\text{SDE}}$ | 1.000 | 0.996 | 0.957 |

*Check (500-step DDIM, η=0 and η=1):* $|\kappa_{\text{sim}}-\kappa_{\text{theory}}|\le0.008$ across
4 switch times and 3 variances.

## 4. R2: few-step consistency sampler, gains, and compounding

A $K$-step consistency (LCM) sampler at times $t_1>\dots>t_K$ alternates two operations:
$\hat x_0^{(k)}=f_{t_k}(x_{t_k};\mu_k)$, then re-noising
$x_{t_{k+1}}=a_{t_{k+1}}\hat x_0^{(k)}+s_{t_{k+1}}\xi_k$. With token gain $g_k$, A2 gives
$\mu_k=\mu_{\text{txt}}+g_k\Delta$. Write $\rho_k=\rho_{t_k}$ and
$d_k=\mathbb E[\hat x_0^{(k)}]-\mu_{\text{txt}}$, starting from $d_0=0$ (A4 at $t_1\approx T$).

**Theorem R2.**
1. *Variance is invariant:* $\operatorname{Var}\hat x_0^{(k)}=w$ for every $k$ and every gain schedule.
   (By induction: $\operatorname{Var}x_{t_k}=a^2w+s^2=\sigma^2_{t_k}$, and $f$ scales it by $w/\sigma^2$.)
   **In this model, gains move only the mean and cannot distort variance.**
2. *Recursion:* $d_k=(1-\rho_k)\,g_k\Delta+\rho_k\,d_{k-1}$. This follows from $\partial f/\partial\mu=1-\rho$ and the slope $\sqrt w/\sigma$ on $x$.
3. *Closed form (linear in the gains):*
$$\boxed{d_K=\Delta\sum_{k=1}^K g_k\,c_k,\qquad c_k=(1-\rho_k)\prod_{j>k}\rho_j.}$$

**Corollaries.**
- **Additivity.** The effect of a schedule is the sum of per-step effects. $c_k=\partial d_K/\partial g_k$ is exactly the finite-difference response H2 measures.
- **Compounding law.** $\sum_k c_k=1-\prod_k\rho_k$ (telescoping). With a delay up to step $j$ and $g=1$ after it, the transfer is $1-\prod_{k\ge j}\rho_k$. That is *larger* than the ODE value $1-\rho_{t_j}$ for the same switch time, because each re-noising forgets part of the text-phase state. For example, at $K{=}4$, $w{=}1$: 0.902 vs 0.771.
- **Exact recovery.** From $d_{j-1}=0$, the gain $g_j=1/(1-\rho_j)$ gives $d_j=\Delta$. And $g_k=1$ is a fixed point of the recursion ($d=\Delta\Rightarrow d'=\Delta$). This is the proposal's initialization $g=(0,\ 1/(1-\rho_2),\ 1,\dots)$.
- **Fractional delay.** $g_j\in(0,1)$ interpolates between "start at $j$" and "start at $j+1$". So a 4-step sampler is no longer limited to 25% increments.

*Check (Monte Carlo, 400k samples):* closed form vs simulation agree to $\le10^{-3}$ for $K=4,8$, 3
variances, and the delayed schedule plus random gains in $[0,3]$. Variance$/w=1.00\pm0.004$.

## 5. Transfer functions: what should TGS match?

Combining Lemma 1, R1 and R2, each method has a **transfer function** $T(w)$: the identity shift it
produces in feature direction $w$, in units of $\Delta$.

| Method | $T(w)$ |
|---|---|
| (a) FastComposer: CFG $s$, ODE sampler, identity from $\tau$ | $s\,(1-\rho_\tau(w))$ |
| (c) LCM, $g=(0,1,\dots,1)$, no CFG | $1-\prod_{k\ge2}\rho_k(w)$ |
| (e)/(f) TGS | $\sum_k g_k\,c_k(w)$, a $K$-tap filter with "basis responses" $c_k(w)$ |

Values from [out/report.txt](out/report.txt) ($s=5$, $\tau=781$; $K=4$ at LCM steps 999, 759, 499, 259):

| $w$ | 0.01 | 0.1 | 1 |
|---|---|---|---|
| (a) FastComposer | 4.89 | 4.66 | 3.96 |
| (c) naive LCM, K=4 | 1.00 | 0.99 | 0.90 |
| R2 init, K=4 (from $\rho_2$ at that $w$) | 1.00 | 1.00 | 1.00 |

Choosing gains is **filter design**: least-squares fit of $\sum_k g_kc_k(w)$ to a target over
$w\in[0.01,1]$ (`fit_gains`):

| Target | K=4 gains | rel. RMSE |
|---|---|---|
| plain identity, $T\equiv1$ | (0, 1.38, 0.89, 1.02) | 0.003 |
| FastComposer, $T=s(1-\rho_\tau)$ | (0, 4.22, 4.21, 5.01) | <0.001 |
| K=8, FastComposer | (0, 1.27, 2.00, 3.17, 3.86, 4.31, 4.55, 4.99) | <0.001 |

**What this means for the project (team decision needed):**
1. **H0 prediction.** Naive few-step (c) under-transfers identity about **4–5×** relative to (a),
   measured in mean-shift units. This is the quantitative form of "the amplification is gone."
2. **The proposal's R2 initialization recovers $\Delta$, not FastComposer's $5\Delta$.** It gives
   $g_2\approx1.0$–$1.3$. If FastComposer's fidelity really comes from the 5× amplification, the
   matching gains are **about 4–5, outside H1's planned range $[0,3]$**. So H1 should test up to
   $g\approx6$ (the H1 script does), and Brian should consider initializing at the
   FastComposer-matching fit as well as the R2 init.
   In the real network, ArcFace similarity saturates and CFG at 5 also adds generic guidance. So the
   true optimum is probably in between, and the learned gains (f) settle it.
3. **Which baseline delay?** The repo's demo script uses `start_merge_step=10` (first identity
   step at $t=781$). Its single-subject evaluation script uses `alpha_=0.5` (first identity step at
   $t=481$, giving $T_{FC}(1)=2.25$ instead of 3.96). The proposal states 11 steps. Rohan and Joyce
   should fix one setting for baseline (a), because it changes the target.
4. **LCM timesteps differ across diffusers versions.** K=4 gives 999, 759, **499, 259** (newer
   linspace convention) or 999, 759, **519, 279** (older skip convention). Both are tabulated in the
   JSON; use whichever `pipe.scheduler.timesteps` prints in the shared environment.

## 6. Measuring ρ in the real model (input to H2 and method (e))

1. **Immediate response (preferred).** In the model, $\partial\hat x_0^{(k)}/\partial g_k=(1-\rho_k)\Delta$ holds for
   **every sample**, not only on average. Measure $r_k=\langle\hat x_0^{(k)}(g_k{+}\delta)-\hat x_0^{(k)}(g_k{-}\delta),u\rangle/2\delta$
   along a unit identity direction $u$. A good choice of $u$ is the normalized final-latent
   difference between a $g{=}1$ run and a $g{=}0$ run with the same seed. The reference step $t_1=999$
   has $\rho_1\le0.07$, so
   $$\hat\rho_k=1-(1-\rho_1)\,r_k/r_1\ \approx\ 1-r_k/r_1$$ (`estimate_rho_from_immediate_response`).
   Then $g_2=1/(1-\hat\rho_2)$ for method (e).
2. **Final-output response.** Estimate $\hat c_k$ by central differences on the decoded output. R2
   inverts by a forward ratio recursion,
   $\hat c_k/\hat c_{k+1}=\frac{(1-\rho_k)\rho_{k+1}}{1-\rho_{k+1}}\Rightarrow
   \rho_{k+1}=\frac{q}{1+q},\ q=\frac{\hat c_k}{\hat c_{k+1}(1-\rho_k)}$,
   and then $\Delta=\hat c_K/(1-\rho_K)$.
   **Identifiability:** the $K$ responses fix only $K$ of the $K{+}1$ unknowns
   $(\rho_1,\dots,\rho_K,\Delta)$, because $\sum_k c_k=\Delta(1-\prod_k\rho_k)$ holds identically.
   So $\rho_1$ (at $t=999$, at most 0.07 in theory) must be *assumed* by both estimators. Assuming
   $\rho_1=0$ biases $\hat\rho_2$ by at most about 0.02 for $w\le2$, and `gains_e.json` reports the
   sensitivity. Early $\rho_k$ from this route are noise-sensitive because the early $\hat c_k$ are
   tiny. Agreement between estimators 1 and 2 on the later steps is a direct test of R2.
3. **One-parameter test.** Fit a single effective $w$ so that $1-\rho_{t_k}(w)\approx r_k/r_1$
   across $k$. A good fit with one $w$ supports the Gaussian picture; a poor fit means the feature
   mixture matters.

## 7. What H1 tests, precisely

R3 needs only **local affinity of the network output in $g$** at the states the sampler actually
visits: $\epsilon_\theta(x_t,t,e(g))\approx\epsilon_\theta(x_t,t,e(0))+g\,[\epsilon_\theta(x_t,t,e(1))-\epsilon_\theta(x_t,t,e(0))]$.
This is weaker than A2 and can be checked with forward passes only. LCM's output
$c_{\text{skip}}x_t+c_{\text{out}}\,\hat x_0(\epsilon)$ is affine in $\epsilon$ for a fixed $x_t$, so
affinity of $\epsilon$ is the same as affinity of the consistency output. One measurement covers
both samplers.

*Mechanism to watch for.* The token enters cross-attention through $K=W_k e$ and $V=W_v e$. The
value path is linear in $g$. The key path passes through a softmax, so attention mass on the subject
token grows non-linearly and saturates with $g$. Expect affinity to hold near $g\in[0,1.5]$ and bend
further out. The bend tells Ray whether separate key and value gains (TGS-2K) are needed.

## 8. Limitations of the model (state these in the report)

- **Shared covariance (A1).** In reality CFG also shrinks variance (sharper samples). That effect sits in the generic-guidance term, which the analysis assigns to LCM-LoRA.
- **Single Gaussian.** No multimodality, so it cannot model identity blending between two subjects (Ray's ablation).
- **Ideal denoiser and ideal consistency function (A3).** LCM-LoRA is a distilled approximation of the ODE map.
- **Starting noise.** $x_T\sim\mathcal N(0,I)$ ignores the text mean at $t_1$. This adds an error of order $\rho_{t_1}\mu_{\text{txt}}$ ($\rho_{999}\le0.07$), which is visible in the checks if you start from pure noise.
- **Mean shift vs. metric.** The analysis predicts mean shifts in latent space. ArcFace and FaceNet are non-linear, saturating readouts of them.
