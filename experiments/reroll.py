"""Draw the noise again when a person is missing: a simulation from two runs with per-case noise.

With per-case noise (tgs.run --noise per-case), runs with different seeds give every case independent noise
images. Keeping the first run's image, and taking the second run's when the first fails a check, is what
sampling once more on failure would produce. Two checks:

  faces  fewer than two faces detected: a face count, no identities involved
  both   the two people are not both recognized (evaluation.failures at τ = 0.260). This uses the
         evaluation's own recognizer, so it flatters exactly what it is scored on: an upper bound.

Two-person cases only, on cases every configuration scored unflagged in both runs. Each policy is compared
with the reference configuration's single draw on the same cases, with people-level intervals (subject pairs
resampled, as in experiments.cluster_ci). U-Net passes count the second draw only where it is taken.

  python -m experiments.reroll --first <eval>/fresh42 --second <eval>/fresh43 \\
      --configs c-lcm-k4-cfg1-delay1 tgs-lcm-k4-soft0.5 --reference d-lcm-k4-cfg1.5-delay1 \\
      --out reports/dec3/reroll.md
"""
import argparse
from pathlib import Path

import numpy as np

from evaluation.analyze import load
from evaluation.failures import classify, load as load_faces
from experiments.cluster_ci import cluster_interval

TAU = 0.260
POLICIES = (("one draw", None), ("again if under two faces", "faces"), ("again if not both recognized", "both"))


def outcomes(scores, faces, index, keys):
    """Per case: both present (0 or 100), two or more faces, identity, prompt alignment, U-Net passes."""
    out = dict(both=[], two=[], identity=[], clip_text=[], passes=[])
    for k in keys:
        row, face = scores[k], faces[k]
        out["both"].append(100.0 * (classify(face, index, TAU)[0] == "both present"))
        out["two"].append(len(face["faces"]) >= 2)
        out["identity"].append(row["identity"])
        out["clip_text"].append(row["clip_text"])
        out["passes"].append(row["nfe"])
    return {name: np.array(values, dtype=float) for name, values in out.items()}


def simulate(first, second, check):
    """The chosen image's values per case, and whether a second draw was taken."""
    if check is None:
        again = np.zeros(len(first["both"]), dtype=bool)
    elif check == "faces":
        again = first["two"] == 0
    else:
        again = first["both"] == 0
    chosen = {m: np.where(again, second[m], first[m]) for m in ("both", "identity", "clip_text")}
    chosen["passes"] = first["passes"] + np.where(again, second["passes"], 0)
    return chosen, again


def run(first_dir, second_dir, configs, reference):
    runs = []
    for d in (first_dir, second_dir):
        scores = load(d / "scores")
        faces, index = load_faces(d / "faces")
        runs.append((scores, faces, index))
    everything = list(dict.fromkeys(list(configs) + [reference]))

    def usable(scores, faces, config):
        return {k[0] for k, r in scores[config].items() if r["n_subjects"] == 2 and not r["safety_flag"]
                and k in faces[config]}

    keys = None
    for scores, faces, _ in runs:
        for config in everything:
            found = usable(scores, faces, config)
            keys = found if keys is None else keys & found
    keys = sorted(keys)

    def values(config, i):
        scores, faces, index = runs[i]
        by_case = lambda table: {k[0]: r for k, r in table.items()}
        return outcomes(by_case(scores[config]), by_case(faces[config]), index, keys)

    subjects = {k[0]: r["subjects"] for k, r in runs[0][0][reference].items()}
    clusters = ["+".join(sorted(subjects[k])) for k in keys]
    ref, _ = simulate(values(reference, 0), values(reference, 1), None)
    rng = np.random.default_rng(0)
    rows = []
    for config in configs:
        first, second = values(config, 0), values(config, 1)
        for label, check in POLICIES:
            chosen, again = simulate(first, second, check)
            row = dict(config=config, policy=label, n=len(keys), again=100 * again.mean(),
                       passes=chosen["passes"].mean())
            for m in ("both", "identity", "clip_text"):
                diff = chosen[m] - ref[m]
                row[m] = chosen[m].mean()
                row[f"{m}_diff"] = (diff.mean(), *cluster_interval(diff, clusters, rng))
            rows.append(row)
    return rows, len(keys), len(set(clusters))


def markdown(rows, reference, n, n_clusters):
    def fmt(v, digits):
        mean, low, high = v
        f = f"{{:+.{digits}f}}"
        return f"{f.format(mean)} [{f.format(low)}, {f.format(high)}]".replace("-", "−")

    lines = ["# Drawing the noise again when a person is missing", "",
             f"Two-person cases scored unflagged in both runs by every configuration: {n} cases, {n_clusters} "
             "subject pairs. The first run's image is kept unless it fails the check, then the second run's is "
             "used. Differences are from the reference's single draw on the same cases, with people-level 95% "
             "intervals (subject pairs resampled). \"Again if not both recognized\" checks with the evaluation's "
             "own recognizer, so it is an upper bound for that recognizer's scores.", "",
             f"Reference: `{reference}`, one draw.", "",
             "| Configuration | Policy | Second draws | U-Net passes | Both present | Identity | Prompt alignment | "
             "Δ both present (points) | Δ identity | Δ prompt alignment |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| `{r['config']}` | {r['policy']} | {r['again']:.1f}% | {r['passes']:.2f} | "
                     f"{r['both']:.1f}% | {r['identity']:.3f} | {r['clip_text']:.4f} | {fmt(r['both_diff'], 1)} | "
                     f"{fmt(r['identity_diff'], 3)} | {fmt(r['clip_text_diff'], 4)} |")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--first", required=True, type=Path, help="Eval folder (scores/, faces/) of the first draw")
    p.add_argument("--second", required=True, type=Path, help="The same for the second draw (another seed)")
    p.add_argument("--configs", nargs="+", required=True)
    p.add_argument("--reference", required=True)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    rows, n, n_clusters = run(args.first, args.second, args.configs, args.reference)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(markdown(rows, args.reference, n, n_clusters))
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
