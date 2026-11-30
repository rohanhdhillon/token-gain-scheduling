"""Score generated images for identity preservation and prompt alignment.

Follows FastComposer's released evaluation (evaluation/single_object/
single_object_evaluation.py at the pinned upstream commit):

* Identity: MTCNN face detection (same thresholds), FaceNet InceptionResnetV1
  (VGGFace2) embeddings, cosine similarity clipped at zero. A single-subject
  image uses its largest detected face. An image without a face scores 0.
* Two subjects: every detected face is compared with both references, faces are
  greedily matched one-to-one (upstream ``greedy_matching``) and the image
  scores the minimum over the two subjects. A subject left without a face
  scores 0, so an image with fewer than two faces scores 0.
* Prompt alignment: cosine similarity between OpenAI CLIP ViT-L/14 embeddings
  of the image and ``prompt_text`` (the prompt with subject markers removed).

Each configuration is written to ``<out>/<config>.jsonl``. Reruns append only
missing (case, seed) records, so an interrupted job can simply be resubmitted.
"""
import argparse
import json
import os
from pathlib import Path
import time

import numpy as np
import torch
from PIL import Image
from torchvision.transforms import functional as TF

CLIP_MODEL = "openai/clip-vit-large-patch14"
CLIP_MEAN = (0.48145466, 0.4578275, 0.40821073)
CLIP_STD = (0.26862954, 0.26130258, 0.27577711)
# Copied from each result.json so analysis does not need the image tree.
CARRIED = ("nfe", "unet_calls", "elapsed_s", "peak_allocated_bytes", "gpu", "safety_flag")


def greedy_min(sim):
    """Upstream greedy one-to-one matching of faces (rows) to subjects (columns).

    Returns per-subject scores in reference order (0 for unmatched subjects).
    """
    sim = np.array(sim, dtype=np.float64)
    n_faces, n_subjects = sim.shape
    scores = np.zeros(n_subjects)
    for _ in range(min(n_faces, n_subjects)):
        i, j = np.unravel_index(np.argmax(sim), sim.shape)
        scores[j] = max(sim[i, j], 0.0)
        sim[i, :] = -np.inf
        sim[:, j] = -np.inf
    return scores


class Scorer:
    def __init__(self, device):
        from facenet_pytorch import MTCNN, InceptionResnetV1
        from transformers import CLIPModel, CLIPTokenizer

        self.device = torch.device(device)
        # Constructor arguments are identical to upstream's evaluator.
        self.detector = MTCNN(image_size=160, margin=0, min_face_size=20,
                              thresholds=[0.6, 0.7, 0.7], factor=0.709,
                              post_process=True, device=self.device, keep_all=True)
        self.facenet = InceptionResnetV1(pretrained="vggface2").eval().to(self.device)
        self.clip = CLIPModel.from_pretrained(CLIP_MODEL).eval().to(self.device)
        self.tokenizer = CLIPTokenizer.from_pretrained(CLIP_MODEL)
        self.references = {}

    @torch.no_grad()
    def faces(self, images):
        """Normalized FaceNet embeddings of all faces, largest first, per image."""
        crops = self.detector(images)
        out = []
        for crop in crops:
            if crop is None:
                out.append(None)
            else:
                emb = self.facenet(crop.to(self.device).reshape(-1, 3, 160, 160))
                out.append(emb.float().cpu())
        return out

    def reference(self, path):
        if path not in self.references:
            with Image.open(path) as im:
                emb = self.faces([im.convert("RGB")])[0]
            if emb is None:
                raise ValueError(f"No face detected in reference {path}")
            self.references[path] = emb[:1]
        return self.references[path]

    @torch.no_grad()
    def clip_scores(self, images, texts):
        pixels = []
        for im in images:
            x = TF.to_tensor(im)
            x = TF.resize(x, 224, interpolation=TF.InterpolationMode.BICUBIC, antialias=True)
            x = TF.center_crop(x, 224)
            pixels.append(TF.normalize(x, CLIP_MEAN, CLIP_STD))
        pixels = torch.stack(pixels).to(self.device)
        tokens = self.tokenizer(texts, padding=True, truncation=True, return_tensors="pt").to(self.device)
        img = self.clip.get_image_features(pixel_values=pixels)
        txt = self.clip.get_text_features(**tokens)
        img = getattr(img, "pooler_output", img)
        txt = getattr(txt, "pooler_output", txt)
        img = img / img.norm(dim=-1, keepdim=True)
        txt = txt / txt.norm(dim=-1, keepdim=True)
        return (img * txt).sum(-1).float().cpu().tolist()

    def score(self, images, records, ref_paths):
        embeddings = self.faces(images)
        clip = self.clip_scores(images, [r["prompt_text"] for r in records])
        rows = []
        for emb, text_sim, record, refs in zip(embeddings, clip, records, ref_paths):
            ref = torch.cat([self.reference(p) for p in refs])
            n_faces = 0 if emb is None else len(emb)
            if emb is None:
                per_subject = [0.0] * len(refs)
            elif len(refs) == 1:
                per_subject = [max(float(emb[0] @ ref[0]), 0.0)]
            else:
                per_subject = greedy_min((emb @ ref.T).numpy()).tolist()
            rows.append(dict(
                config=Path(record["_dir"]).parts[-3], case_id=record["case"]["id"],
                seed=record["seed"], subjects=record["case"]["subjects"],
                n_subjects=len(refs), faces=n_faces, identity=min(per_subject),
                identity_per_subject=per_subject, clip_text=text_sim,
                **{k: record.get(k) for k in CARRIED}))
        return rows


def records_for(config_dir):
    for path in sorted(config_dir.glob("*/*/result.json")):
        record = json.loads(path.read_text())
        record["_dir"] = str(path.parent)
        yield record


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", required=True, type=Path, help="Directory holding one folder per configuration")
    p.add_argument("--manifest", required=True, type=Path, help="full.jsonl; references resolve relative to it")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--configs", nargs="*", help="Configuration folder names (default: all)")
    p.add_argument("--index", type=int, help="Score only the configuration at this sorted index (Slurm arrays)")
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--limit", type=int, help="Score at most this many new images per configuration (testing)")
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
    refs_root = args.manifest.parent
    scorer = Scorer(args.device)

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
        start, n = time.perf_counter(), 0
        with out_file.open("a") as f:
            for i in range(0, len(todo), args.batch):
                batch = todo[i:i + args.batch]
                images = []
                for record in batch:
                    with Image.open(Path(record["_dir"]) / record.get("image", "image.png")) as im:
                        images.append(im.convert("RGB"))
                refs = [[str(refs_root / r) for r in record["case"]["references"]] for record in batch]
                for row in scorer.score(images, batch, refs):
                    f.write(json.dumps(row) + "\n")
                f.flush()
                os.fsync(f.fileno())
                n += len(batch)
        print(f"{config}: scored {n} new images ({len(done)} already present) "
              f"in {time.perf_counter() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
