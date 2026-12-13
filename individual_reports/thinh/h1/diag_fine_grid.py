"""H1 sanity check: is the response eps(g) smooth near g=0 and g=1, or does something jump at exactly g=1?

At a few recorded FastComposer states, evaluates eps on a fine grid of gains and prints, for each g,
  dist0 = ||eps(g) - eps(0)|| / ||D||,  dist1 = ||eps(g) - eps(1)|| / ||D||,  eff = <eps(g)-eps(0), D>/||D||^2
with D = eps(1) - eps(0). A smooth response gives dist1 -> 0 continuously as g -> 1 (e.g. ~0.01 at g=0.99);
a bug / discontinuity gives dist1 that stays large right next to 1.
Also checks batch invariance: eps(1) evaluated alone vs inside the batch, and via e_id directly.
"""
import json
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgs_fastcomposer as tgs  # noqa: E402

FC_REPO = "external/fastcomposer"
tgs.add_fc_repo_to_path(FC_REPO)
from evaluation.single_object.data import IMAGE_TO_GENDER_EVAL  # noqa: E402
from h1_affinity import eval_prompts  # noqa: E402

dev = tgs.resolve_device("auto")
fc = tgs.load_fastcomposer(FC_REPO, "external/fastcomposer/model/fastcomposer", tgs.SD15_DEFAULT, dev, torch.float32)
ref = os.path.join(FC_REPO, "data", "celeba_test_single")
G = [0, 0.001, 0.01, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99, 0.999, 1.0, 1.001, 1.01, 1.05, 1.1, 1.25, 1.5, 2.0]
out = []
for subj, pid in [("000001", 0), (sorted(IMAGE_TO_GENDER_EVAL)[5], 20)]:
    prompt = eval_prompts(FC_REPO, IMAGE_TO_GENDER_EVAL[subj])[pid]
    conds = tgs.encode_conditions(fc, prompt, ref, [subj])
    _, states = tgs.fastcomposer_trajectory(fc, conds, 0, record_iters=[5, 25, 45])
    for st in states:
        cond = tgs.gain_embeds(conds["e_txt"], conds["e_id"], G)
        E = tgs.unet_eps(fc.pipe.unet, st.x, st.t, cond, chunk=10).reshape(len(G), -1).double().cpu()
        e0, e1 = E[G.index(0)], E[G.index(1.0)]
        D = e1 - e0
        alone = tgs.unet_eps(fc.pipe.unet, st.x, st.t, conds["e_id"]).reshape(-1).double().cpu()
        print(f"\n{subj} p{pid} iter={st.it} t={st.t}  ||D||={D.norm():.3f}  "
              f"batch-vs-alone ||eps1_batch - eps(e_id)||/||D|| = {(e1 - alone).norm() / D.norm():.2e}")
        print("      g    dist0   dist1   eff_gain  rel_err_line")
        for g, e in zip(G, E):
            d0 = float((e - e0).norm() / D.norm()); d1 = float((e - e1).norm() / D.norm())
            eff = float((e - e0) @ D / D.norm() ** 2)
            rel = float((e - e0 - g * D).norm() / (g * D.norm())) if g else float("nan")
            print(f"  {g:6.3f}  {d0:6.3f}  {d1:6.3f}  {eff:8.3f}  {rel:8.3f}")
            out.append(dict(subject=subj, prompt_id=pid, iter=st.it, t=st.t, g=g, dist0=d0, dist1=d1, eff_gain=eff, rel_err_line=rel))
os.makedirs("runs/cl_h1_diag", exist_ok=True)
with open("runs/cl_h1_diag/fine_grid.jsonl", "w") as f:
    for r in out:
        f.write(json.dumps(r) + "\n")
