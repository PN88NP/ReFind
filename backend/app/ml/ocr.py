import re
from functools import lru_cache

import numpy as np
from PIL import Image

from app.ml.preprocessing import prepare_image


@lru_cache(maxsize=1)
def get_ocr_reader():

    import easyocr

    print("Loading EasyOCR...")

    reader = easyocr.Reader(["en"], gpu=False, quantize=False)

    print("EasyOCR loaded")

    return reader


def extract_text(image: Image.Image):

    reader = get_ocr_reader()

    image = prepare_image(image)

    detections = reader.readtext(np.array(image), detail=1)

    results = []

    for box, text, confidence in detections:
        if confidence < 0.4:
            continue

        results.append(
            {
                "text": text.strip(),
                "confidence": round(float(confidence), 4),
                "box": [[float(x), float(y)] for x, y in box],
            }
        )

    return results


def extract_combined_text(image: Image.Image):

    detections = extract_text(image)

    return " ".join(item["text"] for item in detections)


def ocr_similarity(text_a, text_b):

    tokens_a = set(re.findall(r"\w+", text_a.lower()))

    tokens_b = set(re.findall(r"\w+", text_b.lower()))

    if not tokens_a or not tokens_b:
        return None

    intersection = tokens_a & tokens_b
    union = tokens_a | tokens_b

    return len(intersection) / len(union)
