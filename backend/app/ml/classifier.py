from functools import lru_cache

import numpy as np
from PIL import Image

from app.ml.clip_engine import get_clip_engine
from app.ml.similarity import cosine_similarity

CATEGORIES = {
    "wallet": ["wallet", "leather wallet", "money purse", "folded cash wallet"],
    "backpack": ["backpack", "school bag"],
    "water bottle": ["water bottle", "drinking bottle"],
    "mobile phone": ["smartphone", "mobile phone"],
    "laptop": ["laptop", "notebook computer"],
    "charger": ["charger", "power adapter"],
    "earphones": ["earphones", "wireless earbuds"],
    "headphones": ["headphones", "headset"],
    "keys": ["keys", "keychain"],
    "identity card": ["identity card", "student ID"],
    "notebook": ["notebook", "writing notebook"],
    "textbook": ["textbook", "printed book"],
    "umbrella": ["umbrella"],
    "watch": ["wristwatch", "smartwatch"],
    "glasses": ["eyeglasses", "spectacles"],
    "calculator": ["calculator"],
    "pen": ["pen", "writing pen"],
    "clothing": ["clothing", "garment"],
    "lunch box": ["lunch box", "food container"],
}


TEMPLATES = [
    "a photo of a {}",
    "a close-up photo of a {}",
    "a photo of a {} on a table",
    "a photo of a lost {}",
]


@lru_cache(maxsize=1)
def get_category_embeddings():

    engine = get_clip_engine()

    embeddings = {}

    for category, descriptions in CATEGORIES.items():
        vectors = []

        for description in descriptions:
            for template in TEMPLATES:
                prompt = template.format(description)

                vector = engine.encode_text(prompt)

                vectors.append(vector)

        average = np.mean(vectors, axis=0)

        average /= max(np.linalg.norm(average), 1e-12)

        embeddings[category] = average

    return embeddings


def classify_image(image: Image.Image, top_k: int = 3):

    engine = get_clip_engine()

    image_vector = engine.encode_image(image)

    category_embeddings = get_category_embeddings()

    results = []

    for category, text_vector in category_embeddings.items():
        score = cosine_similarity(image_vector, text_vector)

        results.append({"category": category, "similarity": round(score, 4)})

    results.sort(key=lambda item: item["similarity"], reverse=True)

    return results[:top_k]
