"""Personalized images in a few guidance-free steps, with live key/value gain control.

Upload one or two face photos and write a prompt that names each person with a
subject word (man, woman, boy, girl, person, ...) in the same order as the photos.
The app inserts FastComposer's image markers, samples with the LCM-LoRA in K
single-pass steps, and applies the subject-token gains after the text-only steps:
the key gain sets where each subject's token attends, the value gain how strongly
it injects identity. Optionally it also runs original FastComposer (50 PNDM steps,
CFG 5, 102 U-Net evaluations) on the same seed for comparison.

  python -m demo.app                      # http://127.0.0.1:7860
  python -m demo.app --smoke out/         # headless check: generate and save, no server
On Engaging, cluster/demo.sbatch runs it on a GPU node and prints the SSH tunnel command.
"""
import argparse
from pathlib import Path
import re
import time

import torch
from PIL import Image

from tgs.conditioning import MARKER
from tgs.config import preset

SUBJECT = re.compile(r"\b(man|woman|boy|girl|person|child|kid|lady|guy|gentleman)\b", re.I)
ORIGINAL = preset("a")


def mark(prompt, n):
    """Put the image marker right after the first n subject words, in order."""
    count = 0

    def add(match):
        nonlocal count
        if count >= n:
            return match.group(0)
        count += 1
        return f"{match.group(0)} {MARKER}"

    marked = SUBJECT.sub(add, prompt.strip())
    if count < n:
        raise ValueError(f"Name {n} person{'s' if n > 1 else ''} with words like 'man' or 'woman' "
                         f"in the order of the photos (found {count}).")
    return " ".join(marked.split())


def schedule(steps, key, value):
    """Text-only gains for the layout steps, then constant key and value gains."""
    config = preset("c", steps=steps)
    gains = torch.zeros(config.steps, 2)
    gains[config.delay:, 0] = key
    gains[config.delay:, 1] = value
    return config, gains


class Demo:
    def __init__(self, device=None):
        from tgs.model import FastComposer
        device = device or ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available()
                            else "cpu")
        dtype = torch.float32 if device == "cpu" else torch.float16
        self.model = FastComposer(device, dtype)
        self.device = self.model.device

    def warmup(self):
        """Run each sampler once before the first visitor, so the timings shown are steady-state."""
        blank = Image.new("RGB", (224, 224), (128, 128, 128))
        for photos, prompt in (([blank], "a man"), ([blank, blank], "a man and a man")):  # both input shapes
            self.generate(photos, prompt, 4, 1.0, 1.0, 0, compare=self.device.type == "cuda")

    def _sync(self):
        if self.device.type == "cuda":
            torch.cuda.synchronize(self.device)
        elif self.device.type == "mps":
            torch.mps.synchronize()

    def generate(self, photos, prompt, steps, key, value, seed, compare):
        refs = [p.convert("RGB") for p in photos if p is not None]
        if not refs:
            raise ValueError("Upload at least one face photo.")
        marked = mark(prompt, len(refs))
        config, gains = schedule(int(steps), float(key), float(value))
        results = []
        with torch.inference_mode():
            self._sync()
            start = time.perf_counter()
            cond = self.model.encode(marked, refs)
            latents, trace = self.model.sample(cond, self.model.configure(config), config, int(seed), gains=gains)
            image, flagged = self.model.image(latents)
            self._sync()
            results.append((image, flagged, trace.nfe, time.perf_counter() - start))
            if compare:
                start = time.perf_counter()
                cond = self.model.encode(marked, refs, cfg=True)
                latents, trace = self.model.sample(cond, self.model.configure(ORIGINAL), ORIGINAL, int(seed))
                image, flagged = self.model.image(latents)
                self._sync()
                results.append((image, flagged, trace.nfe, time.perf_counter() - start))
        return marked, results


def caption(name, flagged, nfe, seconds):
    note = " The safety checker blacked this image out." if flagged else ""
    return f"**{name}**: {nfe} U-Net evaluations, {seconds:.2f} s.{note}"


def build(demo, examples_dir=None):
    import gradio as gr

    def run(photo1, photo2, prompt, steps, key, value, seed, compare):
        try:
            marked, results = demo.generate([photo1, photo2], prompt, steps, key, value, seed, compare)
        except ValueError as error:
            raise gr.Error(str(error))
        (img, flag, nfe, sec), *rest = results
        out = [img, caption(f"TGS, {int(steps)} steps", flag, nfe, sec) + f"  \nPrompt sent: `{marked}`"]
        if rest:
            img2, flag2, nfe2, sec2 = rest[0]
            out += [img2, caption("Original FastComposer", flag2, nfe2, sec2) + f" ({sec2 / sec:.1f}x slower)"]
        else:
            out += [None, ""]
        return out

    with gr.Blocks(title="Token-Gain Scheduling") as ui:
        gr.Markdown("# Token-Gain Scheduling\nPersonalized images from your photos in a few guidance-free steps. "
                    "Name each person with a word like *man* or *woman*, in the order of the photos.")
        with gr.Row():
            photo1 = gr.Image(type="pil", label="Person 1")
            photo2 = gr.Image(type="pil", label="Person 2 (optional)")
        prompt = gr.Textbox(label="Prompt", value="a photo of a man cooking a meal")
        with gr.Row():
            steps = gr.Slider(2, 8, value=4, step=1, label="Steps (K)")
            key = gr.Slider(0, 3, value=1, step=0.25, label="Key gain: where the subject attends")
            value = gr.Slider(0, 2, value=1, step=0.25, label="Value gain: how much identity it injects")
            seed = gr.Number(value=42, precision=0, label="Seed")
        compare = gr.Checkbox(label="Also run original FastComposer (50 steps + CFG, 102 evaluations)")
        go = gr.Button("Generate", variant="primary")
        with gr.Row():
            with gr.Column():
                tgs_image = gr.Image(label="TGS")
                tgs_note = gr.Markdown()
            with gr.Column():
                fc_image = gr.Image(label="Original FastComposer")
                fc_note = gr.Markdown()
        if examples_dir:
            refs = sorted(Path(examples_dir).glob("*.jpg"))[:4]
            if len(refs) >= 2:
                gr.Examples([[str(refs[0]), None, "a man wearing a red hat"],
                             [str(refs[0]), str(refs[1]), "a photo of a man and a man playing chess together"]],
                            [photo1, photo2, prompt])
        go.click(run, [photo1, photo2, prompt, steps, key, value, seed, compare],
                 [tgs_image, tgs_note, fc_image, fc_note])
    return ui


def smoke(demo, out, refs_dir):
    """Headless end-to-end check: one and two subjects, gains on and off, plus the original sampler."""
    out.mkdir(parents=True, exist_ok=True)
    refs = sorted(Path(refs_dir).glob("*.jpg"))
    photos = [Image.open(refs[0]), Image.open(refs[3])]
    cases = [([photos[0]], "a man, smiling, wearing a red hat", 4, 1.0, 1.0, True),
             ([photos[0]], "a man wearing a red hat", 4, 1.5, 0.75, False),
             (photos, "a photo of a man and a woman cooking a meal together", 4, 1.0, 1.0, False),
             (photos, "a photo of a man and a woman cooking a meal together", 8, 1.0, 1.0, False)]
    for i, (ps, prompt, steps, key, value, compare) in enumerate(cases):
        marked, results = demo.generate(ps, prompt, steps, key, value, 42, compare)
        for j, (image, flagged, nfe, seconds) in enumerate(results):
            image.save(out / f"case{i}-{'tgs' if j == 0 else 'original'}.png")
            print(f"case {i} [{marked}] {'TGS' if j == 0 else 'original'}: nfe={nfe} {seconds:.2f}s "
                  f"flagged={flagged}", flush=True)
    build(demo, refs_dir)  # the interface must build without a server
    print("interface built", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=7860)
    p.add_argument("--device")
    p.add_argument("--examples", type=Path, help="Folder of reference JPEGs to offer as examples")
    p.add_argument("--smoke", type=Path, help="Generate test images into this folder and exit")
    args = p.parse_args()
    demo = Demo(args.device)
    if args.smoke:
        smoke(demo, args.smoke, args.examples)
        return
    demo.warmup()
    build(demo, args.examples).queue().launch(server_name=args.host, server_port=args.port)


if __name__ == "__main__":
    main()
