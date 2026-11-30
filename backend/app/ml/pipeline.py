from app.ml.classifier import classify_image
from app.ml.clip_engine import get_clip_engine
from app.ml.color import extract_colors
from app.ml.detector import detect_objects
from app.ml.duplicate import generate_image_hash
from app.ml.ocr import extract_combined_text
from app.ml.preprocessing import prepare_image
from app.ml.semantic import get_semantic_engine


def process_item(
    description,
    image=None,
    category=None,
    location=None,
    item_date=None,
    enable_ocr=False,
    enable_detection=False,
):

    if not description.strip():
        raise ValueError("Description cannot be empty")

    clip = get_clip_engine()
    semantic = get_semantic_engine()

    features = {
        "description": description,
        "category": category,
        "location": location,
        "date": item_date,
        "clip_text_embedding": clip.encode_text(description),
        "semantic_embedding": semantic.encode(description),
        "image_embedding": None,
        "colors": [],
        "image_hash": None,
        "ocr_text": "",
        "detections": [],
        "suggested_categories": [],
    }

    if image is not None:
        image = prepare_image(image)

        features["image_embedding"] = clip.encode_image(image)

        features["colors"] = extract_colors(image)

        features["image_hash"] = generate_image_hash(image)

        features["suggested_categories"] = classify_image(image)

        if enable_ocr:
            features["ocr_text"] = extract_combined_text(image)

        if enable_detection:
            features["detections"] = detect_objects(image)

    return features
