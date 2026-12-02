"""Gain-schedule ablation summary (experiments.ablation) on synthetic score files."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from evaluation.analyze import load
from experiments.ablation import kind, references, short, summarize

C_REF, D_REF = "c-lcm-k4-cfg1-delay1", "d-lcm-k4-cfg1.5-delay1"


def row(config, case, subjects, identity, clip, nfe, flag=False):
    return dict(config=config, case_id=case, seed=42, subjects=["x"] * subjects, n_subjects=subjects,
                faces=subjects, identity=identity, identity_per_subject=[identity], clip_text=clip, nfe=nfe,
                unet_calls=4, elapsed_s=0.2, peak_allocated_bytes=2**32, gpu="NVIDIA H100", safety_flag=flag)


class Ablation(unittest.TestCase):
    def test_names(self):
        self.assertEqual((short("tgs-lcm-k4-k1.5_v0.75"), kind("tgs-lcm-k4-k1.5_v0.75")),
                         ("k1.5_v0.75", "key/value gains (TGS-2K)"))
        self.assertEqual(kind("tgs-lcm-k4-g1.25"), "shared gain (TGS-K)")
        schedules = {"ramp": [0, 0.5, 1, 1], "ramp_v": [[0, 0], [1, 0.5], [1, 1], [1, 1]]}
        self.assertEqual((kind("tgs-lcm-k4-ramp", schedules), kind("tgs-lcm-k4-ramp_v", schedules)),
                         ("shared gain (TGS-K)", "key/value gains (TGS-2K)"))
        self.assertEqual((short(C_REF), short(D_REF)), ("(c) no CFG", "(d) CFG 1.5"))
        self.assertEqual(references(["tgs-lcm-k8-k1.5", "d-lcm-k8-cfg1.5-delay2", "c-lcm-k8-cfg1-delay2"]),
                         ["c-lcm-k8-cfg1-delay2", "d-lcm-k8-cfg1.5-delay2"])

    def test_paired_differences_and_flags(self):
        rng = np.random.default_rng(0)
        with tempfile.TemporaryDirectory() as tmp:
            scores = Path(tmp)
            configs = {C_REF: (0.0, 4), D_REF: (0.03, 8), "tgs-lcm-k4-k1.5": (0.02, 4)}
            bases = 0.5 + 0.05 * rng.standard_normal(80)  # one value per case, shared by every configuration
            for name, (lift, nfe) in configs.items():
                rows = []
                for i, base in enumerate(bases):
                    s = 1 if i < 30 else 2
                    flag = name == "tgs-lcm-k4-k1.5" and i == 5
                    rows.append(row(name, f"k{i}", s, base + lift, 0.2, nfe, flag))
                (scores / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            summary, paired, counts = summarize(load(scores))
            self.assertEqual(counts, dict(cases=80, flagged=1, steps="4", references=[C_REF, D_REF]))
            tgs = next(r for r in summary if r["config"] == "tgs-lcm-k4-k1.5" and r["split"] == "single")
            self.assertEqual(tgs["n"], 29)
            self.assertAlmostEqual(tgs["flag_rate"], 1 / 30)
            vs_c = next(p for p in paired if p["config"] == "tgs-lcm-k4-k1.5" and p["baseline"] == C_REF
                        and p["split"] == "pair")
            self.assertGreater(vs_c["d_identity"], 0)
            self.assertAlmostEqual(vs_c["d_identity"], 0.02, places=6)


if __name__ == "__main__":
    unittest.main()
