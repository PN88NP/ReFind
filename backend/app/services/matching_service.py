import json

import numpy as np

from app.core.database import get_database
from app.core.config import settings
from app.ml.hybrid import calculate_match
from app.services.notification_service import notify_match

MATCH_THRESHOLD = 0.60

ACTIVE_STATUSES = ["open", "matched", "claim_pending"]


def parse_embedding(value):

    if value is None:
        return None

    if isinstance(value, str):
        value = json.loads(value)

    return np.asarray(value, dtype=np.float32)


def get_report(report_id):

    db = get_database()

    response = (
        db.table("reports").select("*").eq("id", str(report_id)).limit(1).execute()
    )

    return response.data[0] if response.data else None


def get_report_features(report):

    db = get_database()

    response = (
        db.table("item_features")
        .select("*")
        .eq("report_id", report["id"])
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    features = response.data[0]

    if settings.ML_MODE == "lite":
        from app.ml.lite import text_vector
        # Derive text features from source text, never compare full-model vectors.
        features["semantic_embedding"] = text_vector(report["title"] + " " + report["description"])
        features["image_embedding"] = None
        features["clip_text_embedding"] = None
    else:
        for key in ["image_embedding", "clip_text_embedding", "semantic_embedding"]:
            features[key] = parse_embedding(features.get(key))
        if features.get("model_version") == "lite-v1":
            return None

    location = None

    if report.get("latitude") is not None and report.get("longitude") is not None:
        location = (report["latitude"], report["longitude"])

    features.update(
        {
            "id": report["id"],
            "name": report["title"],
            "category": report["category"],
            "location": location,
            "date": report["item_date"],
        }
    )

    return features


def iter_candidates(report):

    db = get_database()

    opposite_type = "found" if report["report_type"] == "lost" else "lost"

    page_size = 100
    offset = 0

    while True:
        response = (
            db.table("reports")
            .select("*")
            .eq("report_type", opposite_type)
            .eq("processing_status", "completed")
            .in_("status", ACTIVE_STATUSES)
            .neq("user_id", report["user_id"])
            .order("id")
            .range(offset, offset + page_size - 1)
            .execute()
        )

        for candidate in response.data:
            yield candidate

        if len(response.data) < page_size:
            break

        offset += page_size


def find_matches(report_id):

    db = get_database()

    report = get_report(report_id)

    if not report:
        return []

    if (
        report["processing_status"] != "completed"
        or report["status"] not in ACTIVE_STATUSES
    ):
        return []

    features = get_report_features(report)

    if features is None:
        return []

    results = []

    for candidate in iter_candidates(report):
        candidate_features = get_report_features(candidate)

        if candidate_features is None:
            continue

        if report["report_type"] == "lost":
            lost = report
            found = candidate

            lost_features = features
            found_features = candidate_features

        else:
            lost = candidate
            found = report

            lost_features = candidate_features
            found_features = features

        # A found item should not predate
        # the reported loss.
        if found["item_date"] < lost["item_date"]:
            continue

        # Our sample campus locations have no
        # coordinates. Use location IDs as a
        # fallback for exact location matches.
        if lost_features["location"] is None or found_features["location"] is None:
            if lost.get("location_id") and lost["location_id"] == found.get(
                "location_id"
            ):
                lost_features = {**lost_features, "location": (0.0, 0.0)}

                found_features = {**found_features, "location": (0.0, 0.0)}

        match = calculate_match(lost_features, found_features)

        if match["score"] < MATCH_THRESHOLD:
            continue

        match_data = {
            "lost_report_id": lost["id"],
            "found_report_id": found["id"],
            "score": match["score"],
            "match_level": match["match_level"],
            "evidence_coverage": (match["evidence_coverage"]),
            "breakdown": match["breakdown"],
            "status": "suggested",
        }

        # Preserve previously confirmed or
        # rejected matches.
        (
            db.table("matches")
            .upsert(
                match_data,
                on_conflict=("lost_report_id,found_report_id"),
                ignore_duplicates=True,
            )
            .execute()
        )

        response = (
            db.table("matches")
            .select("*")
            .eq("lost_report_id", lost["id"])
            .eq("found_report_id", found["id"])
            .single()
            .execute()
        )

        saved_match = response.data

        if saved_match["status"] != "suggested":
            continue

        notify_match(saved_match, lost, found)

        results.append(saved_match)

    results.sort(key=lambda item: item["score"], reverse=True)

    return results


def evaluate_claim_pair(lost_report_id, found_report_id):

    lost = get_report(lost_report_id)
    found = get_report(found_report_id)

    if not lost or not found:
        return {
            "available": False,
            "reason": "Linked reports are unavailable",
        }

    if lost["report_type"] != "lost" or found["report_type"] != "found":
        return {
            "available": False,
            "reason": "Invalid report pair",
        }

    if lost["item_date"] > found["item_date"]:
        return {
            "available": False,
            "reason": "Inconsistent report dates",
        }

    lost_features = get_report_features(lost)
    found_features = get_report_features(found)

    if lost_features is None or found_features is None:
        return {
            "available": False,
            "reason": "ML features are not yet available",
        }

    if lost_features["location"] is None or found_features["location"] is None:
        if lost.get("location_id") and lost["location_id"] == found.get("location_id"):
            lost_features = {
                **lost_features,
                "location": (0.0, 0.0),
            }

            found_features = {
                **found_features,
                "location": (0.0, 0.0),
            }

    evaluation = calculate_match(lost_features, found_features)

    return {
        "available": True,
        "score": evaluation["score"],
        "match_level": evaluation["match_level"],
        "evidence_coverage": evaluation["evidence_coverage"],
        "breakdown": evaluation["breakdown"],
        "automatic_approval": False,
    }
