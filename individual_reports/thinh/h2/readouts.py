"""Image readouts for H2, matching FastComposer's evaluation protocol
(external/fastcomposer/evaluation/single_object/single_object_evaluation.py):

  FaceSim  : MTCNN (keep_all, 160px, thresholds .6/.7/.7) -> first face -> InceptionResnetV1(vggface2)
             cosine similarity to the reference face, clipped at 0; 0 if no face is found (FC convention).
             `found` is returned too so analysis can also drop no-face images.
  ClipText : CLIP ViT-L/14 image-text cosine similarity to the prompt (image token removed).

Install facenet-pytorch with `pip install facenet-pytorch --no-deps` (its pinned deps would replace torch).
"""
from __future__ import annotations

from typing import List, Sequence, Tuple

import torch
from PIL import Image


class FaceSim:
    def __init__(self, device):
        from facenet_pytorch import MTCNN, InceptionResnetV1

        self.device = torch.device(device)
        self.detector = MTCNN(image_size=160, margin=0, min_face_size=20, thresholds=[0.6, 0.7, 0.7],
                              factor=0.709, post_process=True, device=self.device, keep_all=True)
        self.net = InceptionResnetV1(pretrained="vggface2").eval().to(self.device)

    @torch.no_grad()
    def embed(self, img: Image.Image):
        faces = self.detector(img)
        if faces is None:
            return None
        return self.net(faces[:1].to(self.device).reshape(1, 3, 160, 160))[0]

    @torch.no_grad()
    def reference(self, img: Image.Image) -> torch.Tensor:
        e = self.embed(img)
        if e is None:
            raise RuntimeError("no face detected in the reference image")
        return e

    @torch.no_grad()
    def __call__(self, imgs: Sequence[Image.Image], ref: torch.Tensor) -> Tuple[List[float], List[bool]]:
        sims, found = [], []
        for im in imgs:
            e = self.embed(im)
            if e is None:
                sims.append(0.0); found.append(False)
            else:
                sims.append(max(float(e @ ref), 0.0)); found.append(True)
        return sims, found


class ClipText:
    def __init__(self, device, name: str = "openai/clip-vit-large-patch14"):
        from transformers import CLIPModel, CLIPProcessor

        self.device = torch.device(device)
        self.model = CLIPModel.from_pretrained(name).eval().to(self.device)
        self.proc = CLIPProcessor.from_pretrained(name)

    @torch.no_grad()
    def __call__(self, imgs: Sequence[Image.Image], text: str) -> List[float]:
        inp = self.proc(text=[text], images=list(imgs), return_tensors="pt", padding=True).to(self.device)
        im = self.model.get_image_features(pixel_values=inp["pixel_values"])
        tx = self.model.get_text_features(input_ids=inp["input_ids"], attention_mask=inp["attention_mask"])
        im = im / im.norm(dim=-1, keepdim=True)
        tx = tx / tx.norm(dim=-1, keepdim=True)
        return (im @ tx.T)[:, 0].float().cpu().tolist()
