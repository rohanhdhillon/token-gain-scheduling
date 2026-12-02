"""First-named subject or identity: who takes over a two-subject image?

Compares a run with its order-swapped twin (experiments.swap): case "A-B-pNN" names A
first, its twin "B-A-pNN" names B first, with the same people, template and seed.
Both images are classified as in evaluation.failures with one fixed threshold. When
one subject is lost (missing, or replaced by a copy of the other) in both orders, a
pure position effect loses the same prompt slot both times and a pure identity effect
loses the same person both times.

  python -m experiments.order --original <eval>/handset/faces --swapped <eval>/swapped/faces \\
      --tau 0.260 --out reports/order
"""
import argparse
import json
import math
from pathlib import Path
import re

from evaluation.failures import classify, config_label, load

PAIR_ID = re.compile(r"(\w+)-(\w+)-(p\d+)")


def wilson(k, n, z=1.96):
    """95% Wilson interval for a proportion k/n (cases are independent, so no bootstrap is needed)."""
    if n == 0:
        return float("nan"), float("nan")
    p, d = k / n, 1 + z * z / n
    centre, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)  # clamp rounding at k = 0 or n


def twins(original, swapped):
    """(row, twin row) for every two-subject case present in both runs."""
    for (case, seed), row in original.items():
        match = PAIR_ID.fullmatch(case)
        if match and len(row["subjects"]) == 2:
            twin = swapped.get((f"{match.group(2)}-{match.group(1)}-{match.group(3)}", seed))
            if twin is not None:
                yield row, twin


def outcome(row, index, tau):
    cls, details = classify(row, index, tau)
    return cls, details.get("missing_slot")


def summarize(original, swapped, index, tau):
    pairs = list(twins(original, swapped))
    by_order = []
    for name, side in (("as listed", 0), ("swapped", 1)):
        rows = [p[side] for p in pairs]
        results = [outcome(r, index, tau) for r in rows]
        n = len(results)
        by_order.append(dict(
            order=name, n=n,
            both=sum(c == "both present" for c, _ in results) / n,
            second_lost=sum(s == 1 for _, s in results) / n,
            first_lost=sum(s == 0 for _, s in results) / n,
            first_twice=sum(c == "duplicated" and s == 1 for c, s in results) / n,
            second_twice=sum(c == "duplicated" and s == 0 for c, s in results) / n))
    same_slot = same_person = 0
    for row, twin in pairs:
        _, a = outcome(row, index, tau)
        _, b = outcome(twin, index, tau)
        if a is None or b is None:
            continue
        lost_a, lost_b = row["subjects"][a], twin["subjects"][b]
        same_slot += a == b
        same_person += lost_a == lost_b
    return by_order, dict(cases=len(pairs), both_orders_lose_one=same_slot + same_person,
                          same_slot=same_slot, same_person=same_person)


def report(results, tau):
    L = ["# First-named subject or identity", "",
         f"Each two-subject case is generated twice, naming either person first (same people, template and seed). "
         f"Faces are recognized at FaceNet similarity ≥ τ = {tau:.3f}. A subject is *lost* when it is not drawn, "
         "drawn unrecognizably, merged into the other subject's face, or replaced by a second copy of the other.", "",
         "| Configuration | Order | Images | Both present | Second-named lost | First-named lost | "
         "First-named drawn twice | Second-named drawn twice |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for config, (by_order, _) in results.items():
        for r in by_order:
            L.append(f"| {config_label(config)} | {r['order']} | {r['n']} | {100 * r['both']:.1f}% | "
                     f"{100 * r['second_lost']:.1f}% | {100 * r['first_lost']:.1f}% | {100 * r['first_twice']:.1f}% | "
                     f"{100 * r['second_twice']:.1f}% |")
    L += ["", "When a subject is lost in both orders of a case, which one is it? A pure position effect loses the "
          "same prompt slot both times; a pure identity effect loses the same person. Brackets are 95% Wilson intervals.",
          "", "| Configuration | Cases losing one subject in both orders | Same prompt slot both times | Same person both times |",
          "|---|---:|---:|---:|"]
    for config, (_, c) in results.items():
        n = c["both_orders_lose_one"]
        if n:
            cells = []
            for k in (c["same_slot"], c["same_person"]):
                lo, hi = wilson(k, n)
                cells.append(f"{100 * k / n:.0f}% [{100 * lo:.0f}, {100 * hi:.0f}]")
            L.append(f"| {config_label(config)} | {n} | {cells[0]} | {cells[1]} |")
    return "\n".join(L) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--original", required=True, type=Path, help="evaluation.faces output for the listed order")
    p.add_argument("--swapped", required=True, type=Path, help="evaluation.faces output for the swapped run")
    p.add_argument("--tau", required=True, type=float, help="Recognition threshold, e.g. from evaluation.failures")
    p.add_argument("--out", type=Path, default=Path("reports/order"))
    args = p.parse_args()
    original, index = load(args.original)
    swapped, swapped_index = load(args.swapped)
    if index != swapped_index:
        raise SystemExit("The two runs list different reference identities")
    results = {c: summarize(original[c], swapped[c], index, args.tau) for c in sorted(swapped) if c in original}
    if not results:
        raise SystemExit("No configuration appears in both runs")
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "order.md").write_text(report(results, args.tau))
    (args.out / "order.json").write_text(json.dumps({c: dict(orders=o, consistency=s) for c, (o, s) in results.items()},
                                                    indent=1) + "\n")
    print(f"Wrote {args.out}/order.md")


if __name__ == "__main__":
    main()
