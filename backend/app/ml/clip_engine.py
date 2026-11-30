from functools import lru_cache

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

MODEL_NAME = "openai/clip-vit-base-patch32"


class CLIPEngine:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Loading CLIP on {self.device}...")

        self.model = CLIPModel.from_pretrained(MODEL_NAME).to(self.device)

        self.processor = CLIPProcessor.from_pretrained(MODEL_NAME)

        self.model.eval()

        print("CLIP loaded successfully")

    @staticmethod
    def normalize(features):
        if not isinstance(features, torch.Tensor):
            features = features.pooler_output

        features = F.normalize(features, p=2, dim=-1)

        return features.cpu().numpy()[0]

    @torch.inference_mode()
    def encode_image(self, image: Image.Image) -> np.ndarray:

        image = image.convert("RGB")

        inputs = self.processor(images=image, return_tensors="pt").to(self.device)

        features = self.model.get_image_features(**inputs)

        return self.normalize(features)

    @torch.inference_mode()
    def encode_text(self, text: str) -> np.ndarray:

        if not text.strip():
            raise ValueError("Text cannot be empty")

        inputs = self.processor(
            text=[text], return_tensors="pt", padding=True, truncation=True
        ).to(self.device)

        features = self.model.get_text_features(**inputs)

        return self.normalize(features)


@lru_cache(maxsize=1)
def get_clip_engine():
    return CLIPEngine()
