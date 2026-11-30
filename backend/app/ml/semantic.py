from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class SemanticEngine:
    def __init__(self):

        print("Loading semantic model...")

        self.model = SentenceTransformer(MODEL_NAME, device="cpu")

        print("Semantic model loaded")

    def encode(self, text: str) -> np.ndarray:

        if not text.strip():
            raise ValueError("Text cannot be empty")

        return self.model.encode(text, convert_to_numpy=True, normalize_embeddings=True)


@lru_cache(maxsize=1)
def get_semantic_engine():
    return SemanticEngine()
