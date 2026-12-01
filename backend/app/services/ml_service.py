from threading import Lock

import numpy as np

from app.core.database import get_database
from app.core.config import settings

ML_LOCK = Lock()


def to_serializable(value):

    if isinstance(value, np.ndarray):
        return value.tolist()

    if isinstance(value, np.generic):
        return value.item()

    if isinstance(value, dict):
        return {key: to_serializable(item) for key, item in value.items()}

    if isinstance(value, (list, tuple)):
        return [to_serializable(item) for item in value]

    return value


def extract_item_features(report, image=None):

    location = None

    if report.get("latitude") is not None and report.get("longitude") is not None:
        location = (report["latitude"], report["longitude"])

    description = f"{report['title']}. {report['description']}"

    with ML_LOCK:
        if settings.ML_MODE == "lite":
            from app.ml.lite import extract
            return extract(description, image)

        from app.ml.pipeline import process_item
        features = process_item(
            description=description,
            image=image,
            category=report.get("category"),
            location=location,
            item_date=report.get("item_date"),
            enable_ocr=False,
            enable_detection=False,
        )

    return features


def save_item_features(report_id, features):

    database = get_database()

    data = {
        "report_id": str(report_id),
        "image_embedding": features.get("image_embedding"),
        "clip_text_embedding": features.get("clip_text_embedding"),
        "semantic_embedding": features.get("semantic_embedding"),
        "colors": features.get("colors", []),
        "image_hash": features.get("image_hash"),
        "ocr_text": features.get("ocr_text", ""),
        "detections": features.get("detections", []),
        "suggested_categories": features.get("suggested_categories", []),
        "model_version": "lite-v1" if settings.ML_MODE == "lite" else "v1",
    }

    data = to_serializable(data)

    database.table("item_features").upsert(data, on_conflict="report_id").execute()
