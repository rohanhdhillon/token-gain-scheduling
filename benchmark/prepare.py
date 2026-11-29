"""Build matched single and pair manifests from the FastComposer evaluation subjects."""
import argparse
from hashlib import sha1
from itertools import combinations
import json
from pathlib import Path
import urllib.request
from benchmark.upstream_prompts import IMAGE_TO_GENDER_EVAL, get_combinations

REV = "b9304a2e7d09ffe4036ebd8ed5656bb08d6a8ca9"
MARK = "<|image|>"
# Appendix C.2, FastComposer. Substitutions make both subject slots explicit.
PAIR_STYLES = [
    "a painting of {} together in the style of Banksy",
    "a painting of {} together in the style of Vincent Van Gogh",
    "a watercolor painting of {} together", "a street art mural of {} together",
    "a black and white photograph of {} together", "a pointillism painting of {} together",
    "a Japanese woodblock print of {} together",
]
PAIR_ACTIONS = ["gardening in the backyard", "cooking a meal", "sitting in a park",
                "working out at the gym", "baking cookies", "posing for a selfie",
                "making funny faces for a photo booth", "playing a musical duet"]
PAIR_CONTEXTS = ["in the jungle", "in the snow", "on the beach", "with a city in the background",
                 "with a mountain in the background", "with a blue house in the background"]


def cases():
    for prompts, subject in get_combinations(MARK, is_fastcomposer=True):
        for i, prompt in enumerate(prompts[:30]):
            yield row([subject], i, prompt)
    for a, b in combinations(sorted(IMAGE_TO_GENDER_EVAL), 2):
        people = f"a {IMAGE_TO_GENDER_EVAL[a]} {MARK} and a {IMAGE_TO_GENDER_EVAL[b]} {MARK}"
        prompts = [style.format(people) for style in PAIR_STYLES]
        prompts.extend(f"a photo of {people} {action} together" for action in PAIR_ACTIONS)
        prompts.extend(f"a photo of {people} together {scene}" for scene in PAIR_CONTEXTS)
        for i, prompt in enumerate(prompts):
            yield row([a, b], i, prompt)


def row(subjects, index, prompt):
    return dict(id=f"{'-'.join(subjects)}-p{index:02d}", subjects=subjects, prompt=prompt,
                references=[f"refs/{s}.jpg" for s in subjects])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("data"))
    parser.add_argument("--manifest-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if not args.manifest_only:
        (args.out / "refs").mkdir(exist_ok=True)
        refs = json.loads(Path(__file__).with_name("references.json").read_text())
        for subject, desc in refs.items():
            path = args.out / "refs" / f"{subject}.jpg"
            url = f"https://raw.githubusercontent.com/mit-han-lab/fastcomposer/{REV}/{desc['path']}"
            if path.exists():
                data = path.read_bytes()
            else:
                with urllib.request.urlopen(url, timeout=60) as response:
                    data = response.read()
            header = f"blob {len(data)}\0".encode()
            if sha1(header + data).hexdigest() != desc["blob"]:
                raise ValueError(f"Reference does not match upstream Git blob: {subject}")
            if not path.exists():
                path.write_bytes(data)
    all_cases = list(cases())
    for name, subset in [("full", all_cases), ("smoke", [all_cases[0], all_cases[450]])]:
        (args.out / f"{name}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in subset))
    print(f"{len(all_cases)} cases, including 450 singles and 2205 pairs")


if __name__ == "__main__":
    main()
