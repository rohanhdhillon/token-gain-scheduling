"""H2 experiment: do per-step finite-difference responses (Theorem R2) predict what a whole
token-gain schedule does? Also measures rho_k, from which method (e)'s gains are computed.

Setting: FastComposer U-Net + LCM-LoRA, K-step consistency sampler, NO CFG, gain g_k on the subject
token at step k. For every unit = (subject, prompt, seed), all schedules share the same noise
(common random numbers), so differences between schedules come from the gains alone.

Per unit we run (K=4: 37 schedules x 4 steps, batched):
  zero     g = 0                    readout origin
  ref      g = 1                    no delay (gain also at t=999)
  base     g0 (default 0,1,...,1)   operating point; latent readout unit: D = x0(base) - x0(zero)
  fd±k     g0 ± delta e_k           central finite differences  -> c_hat_k        (Theorem R2)
  pair k,l g0 + delta (e_k + e_l)   additivity check
  tests    ~20 held-out schedules   prediction test (delays, uniform boosts, step-2 boosts, the R2 init,
                                    the FastComposer-matching fit from the theory, random schedules)
plus "immediate" responses: d x0_hat^(k) / d g_k at the base trajectory's state x_{t_k}
                                    -> rho_hat_k = 1 - (1-rho_1) r_k / r_1    (derivations.md section 6)

Readouts for every schedule: latent projection on D (units: ref = 1), FaceNet similarity to the
reference (FastComposer protocol), CLIP-T. Optional --fc_reference adds the original FastComposer
image (50-step PNDM, CFG 5) per unit for the "what should gains target" question.

Outputs in --out_dir: schedules.jsonl, immediate.jsonl, units.jsonl, config.json, latents/ (opt), images/ (opt).
Analyse with analyze_h2.py.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import platform
import sys
import time
from typing import Dict, List, Optional, Sequence

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "h1"))
sys.path.insert(0, os.path.join(HERE, "..", "theory"))
import gaussian_model as gm  # noqa: E402
import tgs_fastcomposer as tgs  # noqa: E402

FC_TAU = 781  # FastComposer's first identity step under PNDM with start_merge_step=10


# -----------------------------------------------------------------------------
# Schedules
# -----------------------------------------------------------------------------

def default_test_schedules(K: int, timesteps: Sequence[int], seed: int = 0) -> Dict[str, List[float]]:
    rng = np.random.default_rng(seed)
    S: Dict[str, List[float]] = {}
    for j in range(2, K):
        S[f"delay{j}"] = [0.0] * j + [1.0] * (K - j)
    for a in (0.5, 1.5, 2.0, 3.0):
        S[f"uniform{a:g}"] = [0.0] + [a] * (K - 1)
    for a in (1.5, 2.0, 3.0):
        S[f"step2x{a:g}"] = [0.0, a] + [1.0] * (K - 2)
    S["last_x2"] = [0.0] + [1.0] * (K - 2) + [2.0]
    S["theory_r2_init_w1"] = gm.r2_init_gains(np.array(timesteps), 1.0).tolist()
    g_fc, _ = gm.fit_gains(np.array(timesteps), np.logspace(-2, 0, 41),
                           lambda w: gm.transfer_fastcomposer(5.0, FC_TAU, w))
    S["theory_match_fc"] = g_fc.tolist()
    for i in range(6):
        S[f"rand{i}"] = [0.0] + rng.uniform(0, 3, K - 1).round(3).tolist()
    for i in range(2):
        S[f"rand_nodelay{i}"] = rng.uniform(0, 2, K).round(3).tolist()
    return S


def build_schedules(K: int, g0: Sequence[float], delta: float, tests: Dict[str, List[float]]):
    """-> list of dicts {name, kind, gains, k, l}."""
    g0 = list(map(float, g0))
    out = [dict(name="zero", kind="zero", gains=[0.0] * K),
           dict(name="ref", kind="ref", gains=[1.0] * K),
           dict(name="base", kind="base", gains=g0)]
    for k in range(K):
        for sgn in (+1, -1):
            g = g0.copy(); g[k] += sgn * delta
            out.append(dict(name=f"fd{'+' if sgn > 0 else '-'}{k + 1}", kind="fd", gains=g, k=k, sign=sgn))
    for k in range(K):
        for l in range(k + 1, K):
            g = g0.copy(); g[k] += delta; g[l] += delta
            out.append(dict(name=f"pair{k + 1}{l + 1}", kind="pair", gains=g, k=k, l=l))
    for name, g in tests.items():
        assert len(g) == K, (name, g)
        out.append(dict(name=name, kind="test", gains=[float(x) for x in g]))
    return out


# -----------------------------------------------------------------------------
# One unit
# -----------------------------------------------------------------------------

@torch.no_grad()
def measure_unit(fc, unet, conds, seed: int, timesteps: Sequence[int], g0: Sequence[float], delta: float,
                 tests: Dict[str, List[float]], chunk: int = 8, face=None, face_ref=None, clip=None,
                 text: Optional[str] = None, decode: bool = True):
    K = len(timesteps)
    scheds = build_schedules(K, g0, delta, tests)
    G = torch.tensor([s["gains"] for s in scheds], dtype=torch.float32)
    x0, xs, _ = tgs.lcm_sample_batch(fc, unet, conds, seed, G, timesteps, chunk=chunk, return_steps=True)
    x0 = x0.float()
    idx = {s["name"]: i for i, s in enumerate(scheds)}
    z, r, b = x0[idx["zero"]], x0[idx["ref"]], x0[idx["base"]]
    # Identity direction = base - zero (delay kept, so it isolates identity). The all-ones `ref` run also
    # applies the gain at t=999, which overrides the prompt layout (smoke test: the hat disappears) and
    # would make the direction mostly "layout". Units: I_lat(zero) = 0, I_lat(base) = 1.
    D = (b - z).flatten()
    Dn2 = float(D @ D)
    Dr = (r - z).flatten()

    rows = []
    for i, s in enumerate(scheds):
        dv = (x0[i] - z).flatten()
        rows.append({**s, "I_lat": float(dv @ D) / Dn2,
                     "lat_resid": float((dv - (dv @ D) / Dn2 * D).norm() / Dn2 ** 0.5),
                     "I_lat_refdir": float(dv @ Dr) / float(Dr @ Dr)})

    # immediate responses d x0_hat^(k)/d g_k at the base trajectory's states
    abar = fc.pipe.scheduler.alphas_cumprod.to(fc.device, torch.float32)
    imm = []
    for k, t in enumerate(timesteps):
        xk = xs[k][idx["base"]][None].expand(2, -1, -1, -1)
        gk = torch.tensor([g0[k] - delta, g0[k] + delta], device=fc.device)
        cond = tgs.gain_embeds(conds["e_txt"].float(), conds["e_id"].float(), gk)
        d = tgs.lcm_denoise(unet, xk, int(t), cond, abar, fc.dtype, chunk)
        J = ((d[1] - d[0]) / (2 * delta)).flatten()
        imm.append({"k": k + 1, "t": int(t), "r_proj": float(J @ D) / Dn2,
                    "r_norm": float(J.norm()) / Dn2 ** 0.5,
                    "cos_to_D": float(J @ D) / (float(J.norm()) * Dn2 ** 0.5 + 1e-30)})

    images = None
    if decode and (face is not None or clip is not None):
        images = tgs.decode(fc, x0)
        if face is not None:
            sims, found = face(images, face_ref)
            for row, s_, f_ in zip(rows, sims, found):
                row["face_sim"], row["face_found"] = s_, f_
        if clip is not None:
            for row, c_ in zip(rows, clip(images, text)):
                row["clip_t"] = c_
    unit = {"D_norm": Dn2 ** 0.5, "ref_minus_zero_norm": float(Dr.norm()),
            "cos_base_ref_dirs": float(D @ Dr) / (Dn2 ** 0.5 * float(Dr.norm()) + 1e-30)}
    return rows, imm, unit, x0, images


# -----------------------------------------------------------------------------
# Runner
# -----------------------------------------------------------------------------

def floats(s):
    return [float(x) for x in s.split(",") if x.strip()]


def ints(s):
    return [int(x) for x in s.split(",") if x.strip()]


def parse():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--fc_repo", default="external/fastcomposer")
    p.add_argument("--finetuned_model_path", default="external/fastcomposer/model/fastcomposer")
    p.add_argument("--pretrained", default=tgs.SD15_DEFAULT)
    p.add_argument("--reference_folder", default=None)
    p.add_argument("--subjects", default="all")
    p.add_argument("--prompt_ids", default="0,10,20,30")
    p.add_argument("--seeds", default="0,1")
    p.add_argument("--K", type=int, default=4)
    p.add_argument("--lcm_convention", default="linspace", choices=["linspace", "skip"])
    p.add_argument("--g0", default=None, help="operating point, default 0,1,...,1")
    p.add_argument("--delta", type=float, default=0.25)
    p.add_argument("--tests_json", default=None, help="optional {name: [g_1..g_K]} replacing the default tests")
    p.add_argument("--lcm_lora", default="hub", help="'hub' or path to LCM-LoRA .safetensors")
    p.add_argument("--lora_scale", type=float, default=1.0)
    p.add_argument("--fc_reference", action="store_true", help="also score the original FastComposer image")
    p.add_argument("--fc_steps", type=int, default=50)
    p.add_argument("--fc_start_merge_step", type=int, default=10)
    p.add_argument("--dtype", default="fp16", choices=["fp32", "fp16"], help="fp16 for T4")
    p.add_argument("--chunk", type=int, default=8, help="U-Net batch size (T4 fp16: 8 is safe)")
    p.add_argument("--no_readouts", action="store_true", help="latent readouts only (no decode/FaceNet/CLIP)")
    p.add_argument("--save_latents", action="store_true")
    p.add_argument("--save_images", default="first", choices=["none", "first", "all"])
    p.add_argument("--smoke", action="store_true", help="1 subject, 1 prompt, 1 seed")
    p.add_argument("--out_dir", default="runs/h2")
    p.add_argument("--device", default="auto", help="auto: cuda > mps > cpu")
    return p.parse_args()


def main():
    a = parse()
    if a.smoke:
        a.subjects, a.prompt_ids, a.seeds = "000001", "0", "0"
    os.makedirs(a.out_dir, exist_ok=True)
    dtype = {"fp32": torch.float32, "fp16": torch.float16}[a.dtype]
    ref_dir = a.reference_folder or os.path.join(a.fc_repo, "data", "celeba_test_single")
    K = a.K
    ts = tgs.lcm_timesteps(K, a.lcm_convention)
    g0 = floats(a.g0) if a.g0 else [0.0] + [1.0] * (K - 1)
    tests = json.load(open(a.tests_json)) if a.tests_json else default_test_schedules(K, ts)

    tgs.add_fc_repo_to_path(a.fc_repo)
    from evaluation.single_object.data import IMAGE_TO_GENDER_EVAL
    sys.path.insert(0, os.path.join(HERE, "..", "h1"))
    from h1_affinity import eval_prompts
    subjects = sorted(IMAGE_TO_GENDER_EVAL) if a.subjects == "all" else a.subjects.split(",")

    t0 = time.time()
    a.device = tgs.resolve_device(a.device)
    fc = tgs.load_fastcomposer(a.fc_repo, a.finetuned_model_path, a.pretrained, a.device, dtype)
    lora_path = a.lcm_lora
    if lora_path == "hub":
        from huggingface_hub import hf_hub_download
        lora_path = hf_hub_download("latent-consistency/lcm-lora-sdv1-5", "pytorch_lora_weights.safetensors")
    unet = copy.deepcopy(fc.pipe.unet) if a.fc_reference else fc.pipe.unet  # in place saves ~1.7 GB
    lora_info = tgs.merge_lora_into_unet(unet, lora_path, scale=a.lora_scale)

    face = clip = None
    if not a.no_readouts:
        from readouts import ClipText, FaceSim
        # MTCNN uses ops that are not all implemented on Apple MPS: keep FaceNet on the CPU there
        face, clip = FaceSim("cpu" if a.device == "mps" else a.device), ClipText(a.device)
    print(f"[load] {time.time() - t0:.0f}s  K={K} timesteps={ts} g0={g0} delta={a.delta} tests={len(tests)}")

    with open(os.path.join(a.out_dir, "config.json"), "w") as f:
        json.dump({**vars(a), "timesteps": ts, "g0_resolved": g0, "tests": tests, "subjects_resolved": subjects,
                   "lora_info": lora_info, "torch": torch.__version__, "python": platform.python_version(),
                   "gpu": torch.cuda.get_device_name() if torch.cuda.is_available() else None}, f, indent=1)

    paths = {k: os.path.join(a.out_dir, f"{k}.jsonl") for k in ("schedules", "immediate", "units")}
    done = set()
    if os.path.exists(paths["units"]):
        for line in open(paths["units"]):
            r = json.loads(line)
            done.add((r["subject"], r["prompt_id"], r["seed"]))
    fh = {k: open(p, "a") for k, p in paths.items()}
    for d in ("latents", "images"):
        os.makedirs(os.path.join(a.out_dir, d), exist_ok=True)

    from PIL import Image
    units = [(s, p, sd) for s in subjects for p in ints(a.prompt_ids) for sd in ints(a.seeds)]
    for n, (subj, pid, seed) in enumerate(units, 1):
        if (subj, pid, seed) in done:
            continue
        tic = time.time()
        prompt = eval_prompts(a.fc_repo, IMAGE_TO_GENDER_EVAL[subj])[pid]
        text = " ".join(prompt.replace(tgs.IMAGE_TOKEN, "").split())
        conds = tgs.encode_conditions(fc, prompt, ref_dir, [subj])
        face_ref = None
        if face is not None:
            import glob
            ref_img = sorted(glob.glob(os.path.join(ref_dir, subj, "*.jpg")) + glob.glob(os.path.join(ref_dir, subj, "*.png")))[0]
            face_ref = face.reference(Image.open(ref_img).convert("RGB"))
        rows, imm, unit, x0, images = measure_unit(fc, unet, conds, seed, ts, g0, a.delta, tests, a.chunk,
                                                    face, face_ref, clip, text, decode=not a.no_readouts)
        meta = {"subject": subj, "prompt_id": pid, "seed": seed}
        if a.fc_reference:
            lat, _ = tgs.fastcomposer_trajectory(fc, conds, seed, a.fc_steps, 5.0, a.fc_start_merge_step, [])
            img = tgs.decode(fc, lat)
            row = {"name": "fastcomposer", "kind": "fc_reference", "gains": None}
            if face is not None:
                s_, f_ = face(img, face_ref); row["face_sim"], row["face_found"] = s_[0], f_[0]
                row["clip_t"] = clip(img, text)[0]
            rows.append(row)
            if images is not None:
                images = images + img
        for r in rows:
            fh["schedules"].write(json.dumps({**meta, **r}) + "\n")
        for r in imm:
            fh["immediate"].write(json.dumps({**meta, **r}) + "\n")
        if a.save_latents:
            np.savez_compressed(os.path.join(a.out_dir, "latents", f"{subj}_p{pid}_s{seed}.npz"),
                                x0=x0.half().cpu().numpy(), names=np.array([r["name"] for r in rows if r["kind"] != "fc_reference"]))
        if images is not None and (a.save_images == "all" or (a.save_images == "first" and n == 1)):
            for r, im in zip(rows, images):
                im.save(os.path.join(a.out_dir, "images", f"{subj}_p{pid}_s{seed}_{r['name']}.jpg"), quality=90)
        fh["units"].write(json.dumps({**meta, **unit, "prompt": prompt, "seconds": time.time() - tic,
                                      "max_offtoken_diff": conds["max_offtoken_diff"]}) + "\n")
        for f in fh.values():
            f.flush()
        print(f"[{n}/{len(units)}] {subj} p{pid} s{seed}  {time.time() - tic:.1f}s  '{text}'")
    for f in fh.values():
        f.close()
    print(f"[done] {time.time() - t0:.0f}s -> {a.out_dir}. Next: python thinh/h2/analyze_h2.py {a.out_dir}")


if __name__ == "__main__":
    main()
