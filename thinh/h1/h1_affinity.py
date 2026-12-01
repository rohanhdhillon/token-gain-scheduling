"""H1 experiment: does the FastComposer U-Net respond affinely to the subject-token gain g?

For each (subject, prompt, seed):
  1. run the ORIGINAL FastComposer sampler (PNDM 50 steps, CFG 5, start_merge_step 10) and record
     the latents x_t fed to the U-Net at selected iterations (text phase and identity phase);
  2. optionally run a K-step LCM-LoRA trajectory with token gains (the TGS setting) and record its states;
  3. at every recorded (x_t, t), evaluate eps(x_t, t, e(g)) for the whole gain grid + the empty prompt
     in one batched U-Net call, and compute the affinity metrics of h1_metrics.py.

Outputs (in --out_dir): per_g.jsonl, per_state.jsonl, conditions.jsonl, config.json, images/ (opt).
Analyse with analyze_h1.py.

Example (smoke test, ~2 min on one A6000):
  python thinh/h1/h1_affinity.py --fc_repo external/fastcomposer \
      --finetuned_model_path external/fastcomposer/model/fastcomposer --smoke --out_dir runs/h1_smoke
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import platform
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h1_metrics  # noqa: E402
import tgs_fastcomposer as tgs  # noqa: E402


def floats(s):
    return [float(x) for x in s.split(",") if x.strip()]


def ints(s):
    return [int(x) for x in s.split(",") if x.strip()]


def parse():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--fc_repo", default="external/fastcomposer")
    p.add_argument("--finetuned_model_path", default="external/fastcomposer/model/fastcomposer")
    p.add_argument("--pretrained", default=tgs.SD15_DEFAULT)
    p.add_argument("--reference_folder", default=None, help="default: <fc_repo>/data/celeba_test_single")
    p.add_argument("--subjects", default="all", help="comma list of CelebA ids or 'all' (15 held-out subjects)")
    p.add_argument("--prompt_ids", default="0,10,20,30",
                   help="indices into FastComposer's 40 eval prompts (0-9 accessory, 10-19 style, 20-29 action, 30-39 context)")
    p.add_argument("--seeds", default="0,1")
    p.add_argument("--g_grid", default="0,0.25,0.5,0.75,1,1.25,1.5,2,2.5,3,4,5,6")
    p.add_argument("--record_iters", default="0,5,10,11,13,16,20,25,30,35,40,45,50",
                   help="PNDM iterations (0..50) whose U-Net inputs are probed; 0-10 = text phase")
    p.add_argument("--steps", type=int, default=50)
    p.add_argument("--guidance_scale", type=float, default=5.0)
    p.add_argument("--start_merge_step", type=int, default=10)
    p.add_argument("--dtype", default="fp32", choices=["fp32", "fp16", "bf16"],
                   help="fp32 recommended: fp16 rounding is comparable to small curvature effects")
    p.add_argument("--unet_batch", type=int, default=16)
    p.add_argument("--lcm_lora", default=None,
                   help="'hub' (latent-consistency/lcm-lora-sdv1-5) or a local .safetensors; enables LCM states")
    p.add_argument("--lora_scale", type=float, default=1.0)
    p.add_argument("--lcm_K", type=int, default=4)
    p.add_argument("--lcm_convention", default="linspace", choices=["linspace", "skip"])
    p.add_argument("--lcm_gains", default=None, help="default: 0 then 1s (delayed conditioning)")
    p.add_argument("--skip_fc", action="store_true", help="only probe LCM states")
    p.add_argument("--gain_target", default="both", choices=["both", "key", "value"],
                   help="apply g to the subject token in K and V (default), or only K / only V (other side at g=1)")
    p.add_argument("--save_images", action="store_true")
    p.add_argument("--smoke", action="store_true", help="1 subject, 1 prompt, 1 seed, 4 states")
    p.add_argument("--out_dir", default="runs/h1")
    p.add_argument("--device", default="auto", help="auto: cuda > mps > cpu")
    return p.parse_args()


def eval_prompts(fc_repo: str, cls: str):
    tgs.add_fc_repo_to_path(fc_repo)
    from evaluation.single_object import data as evd
    tok = tgs.IMAGE_TOKEN
    # FastComposer's eval swaps argument order so prompts read "a man <|image|> wearing a red hat"
    return (evd.get_accessory_prompts(tok, cls) + evd.get_style_prompts(tok, cls)
            + evd.get_action_prompts(tok, cls) + evd.get_context_prompts(tok, cls))


def done_keys(path):
    keys = set()
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                r = json.loads(line)
                keys.add((r["subject"], r["prompt_id"], r["seed"], r["traj"]))
    return keys


def main():
    a = parse()
    if a.smoke:
        a.subjects, a.prompt_ids, a.seeds, a.record_iters = "000001", "0", "0", "5,11,25,45"
    os.makedirs(a.out_dir, exist_ok=True)
    dtype = {"fp32": torch.float32, "fp16": torch.float16, "bf16": torch.bfloat16}[a.dtype]
    g_grid = floats(a.g_grid)
    assert 0.0 in g_grid and 1.0 in g_grid, "g_grid must contain 0 and 1"
    ref = a.reference_folder or os.path.join(a.fc_repo, "data", "celeba_test_single")

    tgs.add_fc_repo_to_path(a.fc_repo)
    from evaluation.single_object.data import IMAGE_TO_GENDER_EVAL
    subjects = sorted(IMAGE_TO_GENDER_EVAL) if a.subjects == "all" else a.subjects.split(",")

    t0 = time.time()
    a.device = tgs.resolve_device(a.device)
    fc = tgs.load_fastcomposer(a.fc_repo, a.finetuned_model_path, a.pretrained, a.device, dtype)
    print(f"[load] FastComposer in {time.time()-t0:.0f}s")

    if a.gain_target != "both":
        print(f"[kv] split processor on {tgs.install_kv_split(fc.pipe.unet)} cross-attention layers; gain on {a.gain_target} only")
    unet_lcm, lcm_ts, lcm_gains, lora_info = None, None, None, None
    if a.lcm_lora:
        path = a.lcm_lora
        if path == "hub":
            from huggingface_hub import hf_hub_download
            path = hf_hub_download("latent-consistency/lcm-lora-sdv1-5", "pytorch_lora_weights.safetensors")
        unet_lcm = copy.deepcopy(fc.pipe.unet)
        lora_info = tgs.merge_lora_into_unet(unet_lcm, path, scale=a.lora_scale)
        lcm_ts = tgs.lcm_timesteps(a.lcm_K, a.lcm_convention)
        lcm_gains = floats(a.lcm_gains) if a.lcm_gains else [0.0] + [1.0] * (a.lcm_K - 1)
        assert len(lcm_gains) == a.lcm_K
        print(f"[lcm] timesteps={lcm_ts} gains={lcm_gains}")

    with open(os.path.join(a.out_dir, "config.json"), "w") as f:
        json.dump({**vars(a), "subjects_resolved": subjects, "lcm_timesteps": lcm_ts, "lcm_gains_resolved": lcm_gains,
                   "lora_info": lora_info, "torch": torch.__version__, "python": platform.python_version(),
                   "gpu": torch.cuda.get_device_name() if torch.cuda.is_available() else None}, f, indent=1)

    f_g = open(os.path.join(a.out_dir, "per_g.jsonl"), "a")
    f_s_path = os.path.join(a.out_dir, "per_state.jsonl")
    done = done_keys(f_s_path)
    f_s = open(f_s_path, "a")
    f_c = open(os.path.join(a.out_dir, "conditions.jsonl"), "a")
    if a.save_images:
        os.makedirs(os.path.join(a.out_dir, "images"), exist_ok=True)

    def probe(unet, st, conds, meta):
        e_null = conds["e_null"] if a.gain_target == "both" else torch.cat([conds["e_null"]] * 2, 1)
        cond = torch.cat([tgs.target_embeds(conds["e_txt"], conds["e_id"], g_grid, a.gain_target), e_null])
        eps = tgs.unet_eps(unet, st.x, st.t, cond, chunk=a.unet_batch)
        per_g, per_state = h1_metrics.affinity_metrics(eps[:-1], g_grid, eps[-1])
        base = {**meta, "traj": st.traj, "iter": st.it, "t": st.t, "phase": st.phase, "gain_target": a.gain_target}
        for r in per_g:
            f_g.write(json.dumps({**base, **r}) + "\n")
        f_s.write(json.dumps({**base, **per_state}) + "\n")

    record = ints(a.record_iters)
    n_total = len(subjects) * len(ints(a.prompt_ids)) * len(ints(a.seeds))
    n = 0
    for subj in subjects:
        cls = IMAGE_TO_GENDER_EVAL[subj]
        prompts = eval_prompts(a.fc_repo, cls)
        for pid in ints(a.prompt_ids):
            prompt = prompts[pid]
            conds = tgs.encode_conditions(fc, prompt, ref, [subj])
            f_c.write(json.dumps({"subject": subj, "prompt_id": pid, "prompt": prompt,
                                  "max_offtoken_diff": conds["max_offtoken_diff"],
                                  "subject_token_delta_norm": conds["subject_token_delta_norm"]}) + "\n")
            if conds["max_offtoken_diff"] > 1e-3:
                print(f"[warn] e_id and e_txt differ off the subject token by {conds['max_offtoken_diff']:.3g} "
                      f"for '{prompt}' (tokenisation mismatch?)")
            for seed in ints(a.seeds):
                n += 1
                meta = {"subject": subj, "prompt_id": pid, "seed": seed}
                tic = time.time()
                if not a.skip_fc and (subj, pid, seed, "fc") not in done:
                    lat, states = tgs.fastcomposer_trajectory(fc, conds, seed, a.steps, a.guidance_scale,
                                                              a.start_merge_step, record)
                    if a.save_images:
                        tgs.decode(fc, lat)[0].save(os.path.join(a.out_dir, "images", f"fc_{subj}_p{pid}_s{seed}.png"))
                    for st in states:
                        probe(fc.pipe.unet, st, conds, meta)
                if unet_lcm is not None and (subj, pid, seed, "lcm") not in done:
                    x0, states, _ = tgs.lcm_trajectory(fc, unet_lcm, conds, seed, lcm_gains, lcm_ts)
                    if a.save_images:
                        tgs.decode(fc, x0)[0].save(os.path.join(a.out_dir, "images", f"lcm_{subj}_p{pid}_s{seed}.png"))
                    for st in states:
                        probe(unet_lcm, st, conds, meta)
                for fh in (f_g, f_s, f_c):
                    fh.flush()
                print(f"[{n}/{n_total}] subject={subj} prompt={pid} seed={seed}  {time.time()-tic:.1f}s  '{prompt}'")
    for fh in (f_g, f_s, f_c):
        fh.close()
    print(f"[done] {time.time()-t0:.0f}s -> {a.out_dir}. Next: python thinh/h1/analyze_h1.py {a.out_dir}")


if __name__ == "__main__":
    main()
