import imagehash
from PIL import Image

from app.ml.preprocessing import prepare_image
from app.ml.semantic import get_semantic_engine
from app.ml.similarity import cosine_similarity


def generate_image_hash(image: Image.Image):

    image = prepare_image(image)

    return str(imagehash.phash(image))


def compare_image_hashes(hash_a, hash_b):

    a = imagehash.hex_to_hash(hash_a)
    b = imagehash.hex_to_hash(hash_b)

    distance = a - b

    similarity = 1 - (distance / a.hash.size)

    return {
        "hamming_distance": int(distance),
        "similarity": round(float(similarity), 4),
        "possible_duplicate": bool(distance <= 6),
    }


def compare_descriptions(text_a, text_b):

    engine = get_semantic_engine()

    vector_a = engine.encode(text_a)
    vector_b = engine.encode(text_b)

    score = cosine_similarity(vector_a, vector_b)

    return {"similarity": round(score, 4), "possible_duplicate": score >= 0.90}
