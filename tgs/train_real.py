"""Train TGS gains with the proposal's ArcFace + CLIP objective on FFHQ faces."""
import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import onnx
import torch
from onnx2torch import convert
from PIL import Image
from facenet_pytorch import MTCNN
from torch import nn
from torch.nn import functional as F
from torchvision.transforms import functional as TF
from transformers import CLIPModel, CLIPTokenizer

from .conditioning import MARKER
from .model import FastComposer
from .train import GainTrainer, TrainCase, TrainableGains

CLIP_ID = "openai/clip-vit-large-patch14"
CLIP_MEAN = (0.48145466, 0.4578275, 0.40821073)
CLIP_STD = (0.26862954, 0.26130258, 0.27577711)
ARCFACE_TEMPLATE = np.array([
    [38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
    [41.5493, 92.3655], [70.7299, 92.2041],
], dtype=np.float64)


def feature(output):
    return getattr(output, "pooler_output", output)


class ArcFaceImageEncoder(nn.Module):
    """Detect landmarks without gradients, then align pixels with grid_sample."""

    def __init__(self, checkpoint, device):
        super().__init__()
        self.detector = MTCNN(device=device, keep_all=True, post_process=False)
        self.net = convert(onnx.load(str(checkpoint))).eval().requires_grad_(False)
        self.detected = False

    def forward(self, image):
        if len(image) != 1:
            raise ValueError("Training uses one image at a time")
        rgb = ((image.float().clamp(-1, 1) + 1) / 2)
        detached = TF.to_pil_image(rgb[0].detach().cpu())
        boxes, scores, landmarks = self.detector.detect(detached, landmarks=True)
        h, w = rgb.shape[-2:]
        if boxes is not None:
            index = int(np.argmax(scores))
            points = np.asarray(landmarks[index], dtype=np.float64)
            self.detected = True
            design = np.c_[ARCFACE_TEMPLATE, np.ones(5)]
            transform = np.linalg.lstsq(design, points, rcond=None)[0]
            yy, xx = torch.meshgrid(
                torch.arange(112, device=rgb.device), torch.arange(112, device=rgb.device),
                indexing="ij")
            coords = torch.stack((xx, yy, torch.ones_like(xx)), dim=-1).float()
            matrix = torch.as_tensor(transform, device=rgb.device, dtype=torch.float32)
            source = coords @ matrix
            grid = torch.stack((2 * source[..., 0] / (w - 1) - 1,
                                2 * source[..., 1] / (h - 1) - 1), dim=-1)[None]
            crop = F.grid_sample(rgb, grid, align_corners=True, padding_mode="border")
        else:
            self.detected = False
            side = min(h, w)
            crop = F.interpolate(rgb[..., (h-side)//2:(h+side)//2,
                                     (w-side)//2:(w+side)//2], size=(112, 112),
                                 mode="bilinear", align_corners=False)
        # InsightFace's buffalo_l ArcFace ONNX expects RGB in [-1, 1].
        return self.net(crop * 2 - 1).float()


class CLIPImageEncoder(nn.Module):
    def __init__(self, clip):
        super().__init__()
        self.clip = clip

    def forward(self, image):
        x = (image.float().clamp(-1, 1) + 1) / 2
        x = F.interpolate(x, size=(224, 224), mode="bicubic", align_corners=False,
                          antialias=True)
        mean = x.new_tensor(CLIP_MEAN)[None, :, None, None]
        std = x.new_tensor(CLIP_STD)[None, :, None, None]
        pixels = ((x - mean) / std).to(next(self.clip.parameters()).dtype)
        return feature(self.clip.get_image_features(pixel_values=pixels)).float()


def training_examples(root):
    for metadata in sorted(root.glob("0000[0-9]/*.json")):
        image = metadata.with_suffix(".jpg")
        if not image.exists():
            continue
        try:
            item = json.loads(metadata.read_text())
        except (OSError, ValueError):
            continue
        people = [s for s in item.get("segments", []) if s.get("coco_label") == "person"]
        if len(people) != 1:
            continue
        caption = item.get("caption", "")
        segment = people[0]
        start, end = segment.get("start"), segment.get("end")
        if not isinstance(start, int) or not isinstance(end, int) or caption[start:end] != segment.get("word"):
            continue
        prompt = caption[:end] + " " + MARKER + caption[end:]
        yield image, prompt, caption


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--eval-refs", type=Path, required=True)
    p.add_argument("--arcface", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--updates", type=int, default=100)
    p.add_argument("--lambda-clip", type=float, default=1.0)
    p.add_argument("--size", type=int, default=512)
    p.add_argument("--overlap-threshold", type=float, default=0.35)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if not torch.cuda.is_available():
        p.error("GPU required")
    print("gpu", torch.cuda.get_device_name(), flush=True)
    model = FastComposer()
    arcface = ArcFaceImageEncoder(args.arcface, model.device).to(model.device)
    clip = CLIPModel.from_pretrained(CLIP_ID).to(model.device, dtype=torch.float16).eval().requires_grad_(False)
    tokenizer = CLIPTokenizer.from_pretrained(CLIP_ID)
    # Proposal initialization from the measured R2 gain in Thinh's method (e).
    gains = TrainableGains(initial=[0., 1.21, 1., 1.], fixed_prefix=0)
    trainer = GainTrainer(model, gains, arcface, CLIPImageEncoder(clip),
                          clip_weight=args.lambda_clip, backprop_steps=4, size=args.size)
    # Exclude any training face close to one of the 15 evaluation identities.
    eval_embeddings = []
    for path in sorted(args.eval_refs.glob("*.jpg")):
        with Image.open(path) as im:
            x = TF.to_tensor(im.convert("RGB")).to(model.device)[None] * 2 - 1
        with torch.no_grad():
            eval_embeddings.append(F.normalize(arcface(x), dim=-1))
    if len(eval_embeddings) != 15:
        raise RuntimeError(f"Expected 15 evaluation identities; got {len(eval_embeddings)}")
    eval_embeddings = torch.cat(eval_embeddings)
    print("evaluation refs embedded", len(eval_embeddings), flush=True)

    log_path = args.out / "train.jsonl"
    completed = 0
    rejected = 0
    start_time = time.monotonic()
    with log_path.open("w") as log:
        for image_path, prompt, caption in training_examples(args.data):
            if completed >= args.updates:
                break
            with Image.open(image_path) as im:
                reference = im.convert("RGB")
            with torch.no_grad():
                x = TF.to_tensor(reference).to(model.device)[None] * 2 - 1
                target_face = arcface(x)
                if not arcface.detected:
                    rejected += 1
                    continue
                similarity = (F.normalize(target_face, dim=-1) @ eval_embeddings.T).max().item()
                if similarity >= args.overlap_threshold:
                    rejected += 1
                    continue
                tokens = tokenizer(caption, padding=True, truncation=True, return_tensors="pt").to(model.device)
                target_text = feature(clip.get_text_features(**tokens)).float()
                conditioning = model.encode(prompt, [reference], cfg=False)
            case = TrainCase(conditioning, target_face.detach(), target_text.detach(), seed=42 + completed)
            t0 = time.monotonic()
            report = trainer.step(case)
            report.update(step=completed + 1, seconds=time.monotonic()-t0,
                          elapsed=time.monotonic()-start_time, image=str(image_path),
                          face_detected=arcface.detected, eval_max_similarity=similarity,
                          gpu=torch.cuda.get_device_name())
            log.write(json.dumps(report) + "\n")
            log.flush()
            print(json.dumps(report), flush=True)
            completed += 1
            if completed % 10 == 0:
                trainer.save(args.out / "checkpoint.pt")
                gains.export(args.out / "learned.json", name=f"learned_all4_lambda_{args.lambda_clip:g}")
    trainer.save(args.out / "checkpoint.pt")
    gains.export(args.out / "learned.json", name=f"learned_all4_lambda_{args.lambda_clip:g}")
    (args.out / "run.json").write_text(json.dumps(dict(
        updates=completed, rejected=rejected, lambda_clip=args.lambda_clip,
        elapsed_s=time.monotonic()-start_time, gpu=torch.cuda.get_device_name(),
        data=str(args.data), arcface=str(args.arcface), size=args.size,
        trainable_steps=4), indent=2)+"\n")
    if completed != args.updates:
        raise RuntimeError(f"Only {completed} eligible examples found for {args.updates} updates")


if __name__ == "__main__":
    main()
