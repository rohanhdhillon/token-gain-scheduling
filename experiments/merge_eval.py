"""Pool evaluation.score or evaluation.faces outputs of several runs into one folder.

  python -m experiments.merge_eval --kind scores --out <eval>/core-pooled/scores \\
      --from <eval>/knobs <eval>/knobs-s43 <eval>/core-s44 [--configs ...] [--holdout]

Each source folder holds scores/ or faces/. Records of the same configuration are concatenated, keyed by
(case, seed), so runs with different seeds add rows and a later source replaces a repeated (case, seed).
--holdout keeps only cases with none of experiments.search's five dev subjects. The output folder is replaced.
"""
import argparse
import json
from pathlib import Path
import shutil

from experiments.search import DEV


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--kind", choices=("scores", "faces"), required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--from", dest="sources", type=Path, nargs="+", required=True)
    p.add_argument("--configs", nargs="*")
    p.add_argument("--holdout", action="store_true")
    args = p.parse_args()
    if args.out.exists():
        shutil.rmtree(args.out)
    args.out.mkdir(parents=True)
    rows = {}
    for src in args.sources:
        d = src / args.kind
        if args.kind == "faces" and (d / "references.json").exists():
            shutil.copy(d / "references.json", args.out / "references.json")
        for f in sorted(d.glob("*.jsonl")):
            if args.configs and f.stem not in args.configs:
                continue
            for line in f.read_text().splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                if args.holdout and set(DEV) & set(r["subjects"]):
                    continue
                rows.setdefault(f.stem, {})[(r["case_id"], r["seed"])] = line
    for config, lines in rows.items():
        (args.out / f"{config}.jsonl").write_text("\n".join(lines.values()) + "\n")
    print({c: len(v) for c, v in rows.items()})


if __name__ == "__main__":
    main()
