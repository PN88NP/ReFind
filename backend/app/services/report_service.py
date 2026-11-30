import logging
from uuid import uuid4

from fastapi import HTTPException

from app.core.database import get_database
from app.services.matching_service import find_matches
from app.services.ml_service import extract_item_features, save_item_features
from app.services.storage_service import (
    delete_report_image,
    upload_report_image,
    validate_image,
)

logger = logging.getLogger(__name__)


REPORT_FIELDS = (
    "id,report_type,title,description,"
    "category,color,location_description,"
    "location_id,item_date,status,"
    "processing_status,created_at,updated_at"
)


def create_report(user_id, report_data, upload=None):

    database = get_database()

    image = None
    image_bytes = None
    storage_path = None

    if upload is not None:
        image, image_bytes = validate_image(upload)

    report = report_data.model_dump(mode="json")

    report_id = str(uuid4())

    report.update(
        {
            "id": report_id,
            "user_id": str(user_id),
            "status": "open",
            "processing_status": "processing",
        }
    )

    if report.get("location_id"):
        response = (
            database.table("campus_locations")
            .select("id,latitude,longitude")
            .eq("id", report["location_id"])
            .execute()
        )

        if not response.data:
            raise HTTPException(status_code=400, detail="Invalid campus location")

        location = response.data[0]

        if report.get("latitude") is None:
            report["latitude"] = location["latitude"]

            report["longitude"] = location["longitude"]

    try:
        database.table("reports").insert(report).execute()

        if image_bytes is not None:
            storage_path = upload_report_image(user_id, report_id, image_bytes)

            database.table("report_images").insert(
                {
                    "report_id": report_id,
                    "storage_path": storage_path,
                    "is_primary": True,
                }
            ).execute()

    except Exception:
        logger.exception("Failed to create report")

        if storage_path:
            try:
                delete_report_image(storage_path)
            except Exception:
                logger.exception("Image cleanup failed")

        try:
            (
                database.table("reports")
                .delete()
                .eq("id", report_id)
                .eq("user_id", str(user_id))
                .execute()
            )

        except Exception:
            logger.exception("Report cleanup failed")

        raise HTTPException(status_code=500, detail="Could not create report")

    try:
        features = extract_item_features(report, image)

        save_item_features(report_id, features)

        (
            database.table("reports")
            .update({"processing_status": "completed"})
            .eq("id", report_id)
            .execute()
        )

        report["processing_status"] = "completed"

        suggested_categories = features.get("suggested_categories", [])

    except Exception:
        logger.exception("ML processing failed for report %s", report_id)

        (
            database.table("reports")
            .update({"processing_status": "failed"})
            .eq("id", report_id)
            .execute()
        )

        report["processing_status"] = "failed"

        suggested_categories = []

    matches = []

    matching_status = "not_run"

    if report["processing_status"] == "completed":
        try:
            matches = find_matches(report_id)

            matching_status = "completed"

        except Exception:
            logger.exception("Automatic matching failed for %s", report_id)

            matching_status = "failed"

    return {
        "id": report_id,
        "report_type": report["report_type"],
        "title": report["title"],
        "category": report["category"],
        "status": report["status"],
        "processing_status": report["processing_status"],
        "suggested_categories": (suggested_categories),
        "match_count": len(matches),
        "matching_status": matching_status,
        "message": "Report created",
    }
