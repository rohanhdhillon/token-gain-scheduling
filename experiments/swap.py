"""Swap the subject order of every two-subject case, to separate prompt position from identity.

Case "A-B-pNN", whose prompt names A then B, becomes "B-A-pNN" with the subject words,
the subjects and the references exchanged: the same two people and template, with the
other person named first. Single-subject cases are left out.

  python -m experiments.swap --manifest $TGS_WORK/data/full.jsonl --out $TGS_WORK/data/swapped.jsonl
"""
import argparse
import json
from pathlib import Path
import re

MARKER = "<|image|>"  # tgs.conditioning.MARKER, without importing torch
SUBJECT = re.compile(r"(\w+) " + re.escape(MARKER))
PAIR_ID = re.compile(r"(\w+)-(\w+)-(p\d+)")


def swap(item):
    words = SUBJECT.findall(item["prompt"])
    match = PAIR_ID.fullmatch(item["id"])
    if len(words) != 2 or len(item["subjects"]) != 2 or len(item["references"]) != 2 or not match:
        raise ValueError(f"Not a two-subject case: {item['id']}")
    if tuple(match.group(1, 2)) != tuple(item["subjects"]):
        raise ValueError(f"Case ID does not list the subjects in order: {item['id']}")
    swapped = iter(words[::-1])
    prompt = SUBJECT.sub(lambda m: f"{next(swapped)} {MARKER}", item["prompt"])
    first, second = item["subjects"]
    return dict(item, id=f"{second}-{first}-{match.group(3)}", prompt=prompt, subjects=[second, first],
                references=item["references"][::-1])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    items = [json.loads(line) for line in args.manifest.read_text().splitlines() if line.strip()]
    pairs = [swap(item) for item in items if len(item["subjects"]) == 2]
    if args.out.resolve().parent != args.manifest.resolve().parent:
        raise SystemExit("Write the swapped manifest next to the original, so its reference paths resolve")
    args.out.write_text("".join(json.dumps(item) + "\n" for item in pairs))
    print(f"{args.out}: {len(pairs)} swapped two-subject cases")


if __name__ == "__main__":
    main()
