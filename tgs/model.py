"""Load the released FastComposer checkpoint before applying the SD1.5 LCM adapter."""
from copy import deepcopy
from pathlib import Path
import torch
from .attention import enable_split_key_value
from .conditioning import Conditioning, MARKER, PostFusion, marked_ids, reference_pixels, restore
from .sampler import denoise

BASE = "stable-diffusion-v1-5/stable-diffusion-v1-5"
CLIP = "openai/clip-vit-large-patch14"
FC = "mit-han-lab/fastcomposer"
LCM = "latent-consistency/lcm-lora-sdv1-5"


class FastComposer:
    def __init__(self, device="cuda", dtype=torch.float16, base=BASE, checkpoint=None,
                 vision_config=CLIP, adapter=LCM):
        from diffusers import StableDiffusionPipeline
        from huggingface_hub import hf_hub_download
        from transformers import CLIPVisionConfig, CLIPVisionModelWithProjection

        self.device, self.dtype = torch.device(device), dtype
        pipe = StableDiffusionPipeline.from_pretrained(base, torch_dtype=dtype,
                                                       use_safetensors=True)
        self.pipe = pipe
        self.scheduler_config = dict(pipe.scheduler.config)
        cfg = CLIPVisionConfig.from_pretrained(vision_config)
        cfg.projection_dim = pipe.text_encoder.config.hidden_size
        self.vision = CLIPVisionModelWithProjection(cfg).to(dtype=dtype)
        self.fusion = PostFusion(cfg.projection_dim).to(dtype=dtype)
        ckpt = checkpoint or hf_hub_download(FC, "pytorch_model.bin")
        state = torch.load(ckpt, map_location="cpu", weights_only=True)
        restore(pipe.unet, state, "unet.")
        restore(pipe.text_encoder.text_model, state, "text_encoder.")
        restore(self.vision, state, "image_encoder.")
        restore(self.fusion, state, "postfuse_module.")
        del state
        self.tokenizer = deepcopy(pipe.tokenizer)
        self.tokenizer.add_tokens([MARKER], special_tokens=True)
        self.marker_id = self.tokenizer.convert_tokens_to_ids(MARKER)
        self.adapter = adapter
        self.adapter_loaded = False
        self.adapter_enabled = False
        self.checkpoint = str(Path(ckpt).resolve())
        self.pipe.to(self.device)
        for module in (pipe.unet, pipe.vae, pipe.text_encoder, self.vision, self.fusion):
            module.to(self.device).eval().requires_grad_(False)
        # Accept separate key and value gains. Other calls run the original processors.
        enable_split_key_value(pipe.unet)

    def configure(self, config):
        from diffusers import DPMSolverMultistepScheduler, LCMScheduler, PNDMScheduler
        use_adapter = config.scheduler == "lcm"
        if use_adapter and not self.adapter_loaded:
            self.pipe.load_lora_weights(self.adapter, adapter_name="lcm",
                                        weight_name="pytorch_lora_weights.safetensors")
            self.pipe.unet.requires_grad_(False)
            self.adapter_loaded = self.adapter_enabled = True
        if use_adapter != self.adapter_enabled:
            if use_adapter:
                self.pipe.enable_lora()
            else:
                self.pipe.disable_lora()
            self.adapter_enabled = use_adapter
        if use_adapter:
            return LCMScheduler.from_config(self.scheduler_config)
        if config.scheduler == "dpmpp":
            return DPMSolverMultistepScheduler.from_config(
                self.scheduler_config, algorithm_type="dpmsolver++", solver_order=2)
        return PNDMScheduler.from_config(self.scheduler_config)

    @torch.no_grad()
    def encode(self, prompt, references, cfg=False):
        ids, pos = marked_ids(self.tokenizer, prompt, self.marker_id, len(references))
        ids = torch.tensor([ids], device=self.device)
        text = self.pipe.text_encoder(ids).last_hidden_state
        pixels = torch.stack([reference_pixels(im, self.vision.config.image_size) for im in references])
        images = self.vision(pixel_values=pixels.to(self.device, self.dtype)).image_embeds
        fused = self.fusion(text, images, pos)
        negative = None
        if cfg:
            tok = self.pipe.tokenizer
            ids = tok("", padding="max_length", max_length=tok.model_max_length,
                      return_tensors="pt").input_ids.to(self.device)
            negative = self.pipe.text_encoder(ids).last_hidden_state
        return Conditioning(text, fused, tuple(pos), negative)

    def sample(self, cond, scheduler, config, seed, size=512, gains=None, on_step=None,
               backprop_steps=None, per_subject=False):
        # A CPU generator gives identical initial noise for each matched case.
        # Diffusers' LCM scheduler also accepts it for its stochastic reinjections.
        generator = torch.Generator(device="cpu").manual_seed(seed)
        scale = self.pipe.vae_scale_factor
        if size <= 0 or size % scale:
            raise ValueError(f"size must be a positive multiple of {scale}")
        shape = (1, self.pipe.unet.config.in_channels, size // scale, size // scale)
        initial = torch.randn(shape, generator=generator, dtype=torch.float32).to(self.device, self.dtype)
        return denoise(self.pipe.unet, scheduler, initial, cond, config, generator, gains, on_step,
                       backprop_steps=backprop_steps, per_subject=per_subject)

    def decode(self, latents):
        """Differentiable VAE output in [-1,1] nominal range for downstream losses."""
        return self.pipe.vae.decode(latents / self.pipe.vae.config.scaling_factor).sample

    def image(self, latents):
        image = self.decode(latents)
        image, flagged = self.pipe.run_safety_checker(image, self.device, self.dtype)
        denormalize = [True] if flagged is None else [not flag for flag in flagged]
        pil = self.pipe.image_processor.postprocess(image, output_type="pil",
                                                    do_denormalize=denormalize)[0]
        return pil, (None if flagged is None else bool(flagged[0]))
