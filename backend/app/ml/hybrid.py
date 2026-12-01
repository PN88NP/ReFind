import numpy as np

from app.core.config import settings
from app.ml.context import category_similarity, date_similarity, location_similarity

from app.ml.similarity import cosine_similarity

WEIGHTS = {
    "visual": 0.25,
    "cross_modal": 0.15,
    "semantic": 0.25,
    "location": 0.10,
    "date": 0.10,
    "color": 0.05,
    "category": 0.05,
    "ocr": 0.05,
}


def normalize_score(score, minimum, maximum):

    value = (score - minimum) / (maximum - minimum)

    return float(np.clip(value, 0, 1))


def embedding_similarity(vector_a, vector_b, minimum=0.0, maximum=1.0):

    if vector_a is None or vector_b is None:
        return None

    score = cosine_similarity(vector_a, vector_b)

    return normalize_score(score, minimum, maximum)


def calculate_match(lost, found):

    if settings.ML_MODE == "lite":
        from app.ml.lite import color_similarity, hash_similarity
    else:
        from app.ml.color import color_similarity
    from app.ml.ocr import ocr_similarity
    scores = {}

    scores["visual"] = embedding_similarity(
        lost.get("image_embedding"),
        found.get("image_embedding"),
        minimum=0.0,
        maximum=1.0,
    )

    if settings.ML_MODE == "lite":
        scores["visual"] = hash_similarity(lost.get("image_hash"), found.get("image_hash"))

    cross_scores = []

    pairs = [
        (lost.get("clip_text_embedding"), found.get("image_embedding")),
        (found.get("clip_text_embedding"), lost.get("image_embedding")),
    ]

    for text_vector, image_vector in pairs:
        score = embedding_similarity(
            text_vector, image_vector, minimum=0.10, maximum=0.35
        )

        if score is not None:
            cross_scores.append(score)

    scores["cross_modal"] = float(np.mean(cross_scores)) if cross_scores else None

    scores["semantic"] = embedding_similarity(
        lost.get("semantic_embedding"), found.get("semantic_embedding")
    )

    scores["location"] = location_similarity(
        lost.get("location"), found.get("location")
    )

    scores["date"] = date_similarity(lost.get("date"), found.get("date"))

    scores["color"] = color_similarity(lost.get("colors"), found.get("colors"))

    scores["category"] = category_similarity(
        lost.get("category"), found.get("category")
    )

    scores["ocr"] = ocr_similarity(
        lost.get("ocr_text") or "", found.get("ocr_text") or ""
    )

    weighted_sum = 0.0
    available_weight = 0.0

    for feature, score in scores.items():
        if score is None:
            continue

        weight = WEIGHTS[feature]

        weighted_sum += weight * score
        available_weight += weight

    evidence_available = any(
        scores[key] is not None for key in ("visual", "cross_modal", "semantic")
    )

    if settings.ML_MODE == "lite" and max(scores.get("visual") or 0, scores.get("semantic") or 0) < 0.25:
        evidence_available = False

    if available_weight == 0 or not evidence_available:
        final_score = 0.0
        match_level = "Insufficient evidence"

    else:
        final_score = weighted_sum / available_weight

        if final_score >= 0.80:
            match_level = "High similarity"
        elif final_score >= 0.60:
            match_level = "Moderate similarity"
        elif final_score >= 0.40:
            match_level = "Low similarity"
        else:
            match_level = "Weak similarity"

    return {
        "score": round(final_score, 4),
        "match_level": match_level,
        "evidence_coverage": round(available_weight, 4),
        "breakdown": {
            key: round(value, 4) if value is not None else None
            for key, value in scores.items()
        },
    }


def rank_hybrid_matches(lost_item, found_items, top_k=10):

    results = []

    for item in found_items:
        match = calculate_match(lost_item, item)

        results.append({"id": item.get("id"), "name": item.get("name"), **match})

    results.sort(key=lambda x: (x["score"], x["evidence_coverage"]), reverse=True)

    return results[:top_k]
