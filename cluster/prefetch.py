from huggingface_hub import hf_hub_download, snapshot_download
from tgs.model import BASE, FC, LCM, CLIP

if __name__ == "__main__":
    snapshot_download(BASE, allow_patterns=[
        "model_index.json", "scheduler/scheduler_config.json", "feature_extractor/preprocessor_config.json",
        "tokenizer/*", "*/config.json", "unet/diffusion_pytorch_model.safetensors",
        "vae/diffusion_pytorch_model.safetensors", "text_encoder/model.safetensors",
        "safety_checker/model.safetensors",
    ])
    hf_hub_download(CLIP, "config.json")
    hf_hub_download(FC, "pytorch_model.bin")
    hf_hub_download(LCM, "pytorch_lora_weights.safetensors")
    # Evaluation models: CLIP ViT-L/14 for prompt alignment and FaceNet (VGGFace2,
    # downloaded into $TORCH_HOME) for identity. MTCNN weights ship with the package.
    snapshot_download(CLIP, allow_patterns=["*.json", "*.txt", "model.safetensors"])
    from facenet_pytorch import InceptionResnetV1
    InceptionResnetV1(pretrained="vggface2")
