from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.core.database import get_database
from app.core.security import get_current_user
from app.services.matching_service import ACTIVE_STATUSES, find_matches, get_report

router = APIRouter(prefix="/matches", tags=["Matches"])


def require_report_owner(report_id, user_id):

    report = get_report(report_id)

    if not report or report["user_id"] != str(user_id):
        raise HTTPException(status_code=404, detail="Report not found")

    return report


def matches_for_report(report):

    db = get_database()

    column = "lost_report_id" if report["report_type"] == "lost" else "found_report_id"

    opposite_column = (
        "found_report_id" if report["report_type"] == "lost" else "lost_report_id"
    )

    response = (
        db.table("matches")
        .select("*")
        .eq(column, report["id"])
        .order("score", desc=True)
        .limit(100)
        .execute()
    )

    results = []

    for match in response.data:
        opposite = get_report(match[opposite_column])

        if not opposite:
            continue

        if opposite["status"] not in ACTIVE_STATUSES and match["status"] == "suggested":
            continue

        match["matched_item"] = {
            "id": opposite["id"],
            "title": opposite["title"],
            "description": opposite["description"],
            "category": opposite["category"],
            "item_date": opposite["item_date"],
            "status": opposite["status"],
            "report_type": opposite["report_type"],
        }

        results.append(match)

    return results


@router.get("/mine")
def my_matches(user=Depends(get_current_user)):

    db = get_database()

    response = (
        db.table("reports")
        .select("id,report_type")
        .eq("user_id", str(user.id))
        .execute()
    )

    results = []

    for report in response.data:
        results.extend(matches_for_report(report))

    results.sort(key=lambda item: item["score"], reverse=True)

    return {"matches": results}


@router.get("/report/{report_id}")
def report_matches(report_id: UUID, user=Depends(get_current_user)):

    report = require_report_owner(report_id, user.id)

    return {"matches": matches_for_report(report)}


@router.post("/refresh/{report_id}")
def refresh_matches(report_id: UUID, user=Depends(get_current_user)):

    report = require_report_owner(report_id, user.id)

    find_matches(report_id)

    return {"matches": matches_for_report(report)}
