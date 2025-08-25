# src/encoders/clip_en.py
import torch
from transformers import CLIPTokenizer, CLIPModel

class ClipTextEncoder:
    def __init__(self, model_name: str = "openai/clip-vit-base-patch32", device: str | None = None):
        self.tokenizer = CLIPTokenizer.from_pretrained(model_name)
        self.model = CLIPModel.from_pretrained(model_name)  # dùng pytorch_model.bin
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()

    def encode(self, text_en: str):
        inputs = self.tokenizer([text_en], padding=True, truncation=True, return_tensors="pt").to(self.device)
        with torch.no_grad():
            feats = self.model.get_text_features(**inputs)
            feats = feats / feats.norm(dim=1, keepdim=True)
        return feats.cpu().numpy()
