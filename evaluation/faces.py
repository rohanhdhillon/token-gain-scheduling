"""Record every detected face in every generated image, for failure-mode analysis.

evaluation.score keeps one identity number per image (the weaker subject after
greedy matching), so a missing person, two people merged into one face, a subject
drawn twice and a weak likeness all look alike. This pass keeps each face's box,
detection probability, area and FaceNet cosine similarity to every benchmark
reference, so evaluation.pairs can classify two-subject images offline on a CPU.

Detection and embedding match evaluation.score: the same MTCNN arguments (which
order faces largest first), FaceNet (VGGFace2), and references embedded from
their first detected face. Face 0 here is the face evaluation.score used.

Writes <out>/<config>.jsonl plus <out>/references.json (the similarity order).
Reruns append only missing (case, seed) records, like evaluation.score.
"""
import argparse
import json
import os
from pathlib import Path
import time

import torch
from PIL import Image

from evaluation.score import records_for


class Faces:
    def __init__(self, device, refs_dir):
        from facenet_pytorch import MTCNN, InceptionResnetV1
        self.device = torch.device(device)
        # Constructor arguments are identical to evaluation.score.Scorer (and upstream).
        self.mtcnn = MTCNN(image_size=160, margin=0, min_face_size=20, thresholds=[0.6, 0.7, 0.7],
                           factor=0.709, post_process=True, device=self.device, keep_all=True)
        self.facenet = InceptionResnetV1(pretrained="vggface2").eval().to(self.device)
        self.subjects = sorted(p.stem for p in Path(refs_dir).glob("*.jpg"))
        if not self.subjects:
            raise ValueError(f"No reference JPEGs in {refs_dir}")
        refs = []
        for subject in self.subjects:
            with Image.open(Path(refs_dir) / f"{subject}.jpg") as im:
                found = self.detect([im.convert("RGB")])[0]
            if not found:
                raise ValueError(f"No face detected in reference {subject}")
            refs.append(found[0]["embedding"])
        self.refs = torch.stack(refs)

    @torch.no_grad()
    def detect(self, images):
        """Per image, a list of faces (largest first) with box, probability and embedding."""
        boxes, probs = self.mtcnn.detect(images)
        crops = self.mtcnn.extract(images, boxes, None)
        out = []
        for box, prob, crop in zip(boxes, probs, crops):
            if crop is None:
                out.append([])
                continue
            emb = self.facenet(crop.to(self.device).reshape(-1, 3, 160, 160)).float().cpu()
            out.append([dict(box=b, prob=p, embedding=e) for b, p, e in zip(box, prob, emb)])
        return out

    def records(self, images, records):
        rows = []
        for faces, image, record in zip(self.detect(images), images, records):
            rows.append(dict(
                config=Path(record["_dir"]).parts[-3], case_id=record["case"]["id"], seed=record["seed"],
                subjects=record["case"]["subjects"], safety_flag=record.get("safety_flag"),
                faces=[face_row(f, image.size, self.refs) for f in faces]))
        return rows


def face_row(face, size, refs):
    """Box as detected (it may extend past the frame); area is the visible fraction of the image."""
    x1, y1, x2, y2 = (float(v) for v in face["box"])
    width, height = size
    visible = max(0.0, min(x2, width) - max(x1, 0.0)) * max(0.0, min(y2, height) - max(y1, 0.0))
    sims = (refs @ face["embedding"]).tolist()
    return dict(box=[round(v, 1) for v in (x1, y1, x2, y2)], prob=round(float(face["prob"]), 4),
                area=round(visible / (width * height), 5), sims=[round(s, 4) for s in sims])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", required=True, type=Path, help="Directory holding one folder per configuration")
    p.add_argument("--manifest", required=True, type=Path, help="full.jsonl; refs/ sits next to it")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--configs", nargs="*", help="Configuration folder names (default: all)")
    p.add_argument("--index", type=int, help="Only the configuration at this sorted index (Slurm arrays)")
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--limit", type=int, help="At most this many new images per configuration (testing)")
    args = p.parse_args()

    configs = sorted(d.name for d in args.run.iterdir() if d.is_dir())
    if args.configs:
        missing = set(args.configs) - set(configs)
        if missing:
            p.error(f"Unknown configurations: {sorted(missing)}")
        configs = [c for c in configs if c in args.configs]
    if args.index is not None:
        configs = [configs[args.index]]
    args.out.mkdir(parents=True, exist_ok=True)
    faces = Faces(args.device, args.manifest.parent / "refs")
    (args.out / "references.json").write_text(json.dumps(dict(subjects=faces.subjects)) + "\n")

    for config in configs:
        out_file = args.out / f"{config}.jsonl"
        done = set()
        if out_file.exists():
            for line in out_file.read_text().splitlines():
                if line.strip():
                    row = json.loads(line)
                    done.add((row["case_id"], row["seed"]))
        todo = [r for r in records_for(args.run / config) if (r["case"]["id"], r["seed"]) not in done]
        if args.limit is not None:
            todo = todo[:args.limit]
        start = time.perf_counter()
        with out_file.open("a") as f:
            for i in range(0, len(todo), args.batch):
                batch = todo[i:i + args.batch]
                images = []
                for record in batch:
                    with Image.open(Path(record["_dir"]) / record.get("image", "image.png")) as im:
                        images.append(im.convert("RGB"))
                for row in faces.records(images, batch):
                    f.write(json.dumps(row) + "\n")
                f.flush()
                os.fsync(f.fileno())
        print(f"{config}: recorded faces in {len(todo)} new images ({len(done)} already present) "
              f"in {time.perf_counter() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
