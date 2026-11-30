from pathlib import Path

from app.ml.classifier import classify_image
from app.ml.clip_engine import get_clip_engine
from app.ml.ranking import rank_matches
from app.ml.semantic import get_semantic_engine
from app.ml.similarity import cosine_similarity
from PIL import Image

IMAGE_DIR = Path(__file__).parent / "images"


def main():

    clip = get_clip_engine()

    wallet1 = Image.open(IMAGE_DIR / "wallet1.jpg").convert("RGB")

    wallet2 = Image.open(IMAGE_DIR / "wallet2.jpg").convert("RGB")

    bottle = Image.open(IMAGE_DIR / "bottle.jpg").convert("RGB")

    wallet_vector1 = clip.encode_image(wallet1)
    wallet_vector2 = clip.encode_image(wallet2)
    bottle_vector = clip.encode_image(bottle)

    print("\n--- IMAGE MATCHING ---")

    print("Wallet vs Wallet:", cosine_similarity(wallet_vector1, wallet_vector2))

    print("Wallet vs Bottle:", cosine_similarity(wallet_vector1, bottle_vector))

    print("\n--- TEXT TO IMAGE ---")

    text_vector = clip.encode_text("a photo of a  wallet")

    print("Text vs Wallet:", cosine_similarity(text_vector, wallet_vector1))

    print("Text vs Bottle:", cosine_similarity(text_vector, bottle_vector))

    print("\n--- OBJECT CLASSIFICATION ---")

    print(classify_image(wallet1))

    print("\n--- MATCH RANKING ---")

    candidates = [
        {"id": 1, "name": "Wallet", "embedding": wallet_vector2},
        {"id": 2, "name": "Bottle", "embedding": bottle_vector},
    ]

    print(rank_matches(wallet_vector1, candidates))

    print("\n--- SEMANTIC MATCHING ---")

    semantic = get_semantic_engine()

    a = semantic.encode("Black leather wallet")
    b = semantic.encode("Dark leather purse")
    c = semantic.encode("Blue water bottle")

    print("Wallet vs Purse:", cosine_similarity(a, b))

    print("Wallet vs Bottle:", cosine_similarity(a, c))

    print("\nML tests completed.")

    print("Image shape:", wallet_vector1.shape)
    print("Text shape:", text_vector.shape)


if __name__ == "__main__":
    main()
