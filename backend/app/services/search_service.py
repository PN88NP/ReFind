from app.core.database import get_database
from app.ml.hybrid import embedding_similarity
from app.core.config import settings
from app.services.matching_service import ACTIVE_STATUSES, get_report_features
from app.services.ml_service import ML_LOCK


def calculate_search_score(query_features, item_features):

    if settings.ML_MODE == "lite":
        from app.ml.lite import hash_similarity, color_similarity
        text = embedding_similarity(query_features.get("semantic"), item_features.get("semantic_embedding"))
        visual = hash_similarity(query_features.get("image_hash"), item_features.get("image_hash"))
        color = color_similarity(query_features.get("colors"), item_features.get("colors"))
        scores = [(text, .5), (visual, .4), (color, .1)]
        valid = [(s,w) for s,w in scores if s is not None]
        return sum(s*w for s,w in valid)/sum(w for s,w in valid) if valid else 0.0
    comparisons = [
        (
            embedding_similarity(
                query_features.get("semantic"), item_features.get("semantic_embedding")
            ),
            0.45,
        ),
        (
            embedding_similarity(
                query_features.get("clip_text"),
                item_features.get("image_embedding"),
                minimum=0.10,
                maximum=0.35,
            ),
            0.30,
        ),
        (
            embedding_similarity(
                query_features.get("image"), item_features.get("image_embedding")
            ),
            0.70,
        ),
        (
            embedding_similarity(
                item_features.get("clip_text_embedding"),
                query_features.get("image"),
                minimum=0.10,
                maximum=0.35,
            ),
            0.30,
        ),
    ]

    total = 0.0
    weights = 0.0

    for score, weight in comparisons:
        if score is None:
            continue

        total += score * weight
        weights += weight

    if weights == 0:
        return 0.0

    return total / weights


def smart_search(query=None, image=None, report_type=None, category=None, top_k=20):

    db = get_database()

    query_features = {"semantic": None, "clip_text": None, "image": None}

    if settings.ML_MODE == "lite":
        from app.ml.lite import text_vector, image_hash, colors
        if query: query_features["semantic"] = text_vector(query)
        if image is not None:
            query_features["image_hash"] = image_hash(image)
            query_features["colors"] = colors(image)
    else:
        from app.ml.clip_engine import get_clip_engine
        from app.ml.semantic import get_semantic_engine
        with ML_LOCK:
            if query:
                query_features["semantic"] = get_semantic_engine().encode(query)
                query_features["clip_text"] = get_clip_engine().encode_text(query)
            if image is not None:
                query_features["image"] = get_clip_engine().encode_image(image)

    results = []
    offset = 0
    page_size = 100

    while True:
        db_query = (
            db.table("reports")
            .select("*")
            .in_("status", ACTIVE_STATUSES)
            .eq("processing_status", "completed")
        )

        if report_type:
            db_query = db_query.eq("report_type", report_type)

        if category:
            db_query = db_query.eq("category", category.strip().lower())

        response = db_query.order("id").range(offset, offset + page_size - 1).execute()

        for report in response.data:
            features = get_report_features(report)

            if features is None:
                continue

            score = calculate_search_score(query_features, features)

            results.append(
                {
                    "id": report["id"],
                    "title": report["title"],
                    "description": report["description"],
                    "report_type": report["report_type"],
                    "category": report["category"],
                    "item_date": report["item_date"],
                    "status": report["status"],
                    "score": round(score, 4),
                }
            )

        if len(response.data) < page_size:
            break

        offset += page_size

    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:top_k]


def find_duplicate_reports(user_id, description, report_type, image=None):

    db = get_database()

    if settings.ML_MODE == "lite":
        from app.ml.lite import text_vector as encode, image_hash as generate_image_hash, compare_hashes as compare_image_hashes
        text_vector = encode(description)
    else:
        from app.ml.semantic import get_semantic_engine
        from app.ml.duplicate import compare_image_hashes, generate_image_hash
        with ML_LOCK:
            text_vector = get_semantic_engine().encode(description)
    image_hash = generate_image_hash(image) if image is not None else None

    response = (
        db.table("reports")
        .select("*")
        .eq("user_id", str(user_id))
        .eq("report_type", report_type)
        .in_("status", ACTIVE_STATUSES)
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )

    duplicates = []

    for report in response.data:
        features = get_report_features(report)

        if features is None:
            continue

        text_score = embedding_similarity(
            text_vector, features.get("semantic_embedding")
        )

        image_result = None

        if image_hash and features.get("image_hash"):
            image_result = compare_image_hashes(image_hash, features["image_hash"])

        duplicate = (text_score is not None and text_score >= 0.90) or (
            image_result is not None and image_result["possible_duplicate"]
        )

        if duplicate:
            duplicates.append(
                {
                    "id": report["id"],
                    "title": report["title"],
                    "text_similarity": (
                        round(text_score, 4) if text_score is not None else None
                    ),
                    "image_comparison": image_result,
                }
            )

    return duplicates
