from typing import Literal
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
)
from pydantic import ValidationError

from app.core.database import get_database
from app.core.security import get_current_user
from app.schemas.report import ReportCreate
from app.schemas.report_close import ReportClose
from app.services.claim_service import execute_rpc
from app.services.report_service import REPORT_FIELDS, create_report
from app.services.storage_service import get_signed_image_url

router = APIRouter(prefix="/reports", tags=["Reports"])


ACTIVE_STATUSES = ["open", "matched", "claim_pending"]


# --------------------------------------------------
# Report access permissions
# --------------------------------------------------


def can_view_report(database, report, user_id):

    user_id = str(user_id)

    # Report owner
    if report["user_id"] == user_id:
        return True

    # Active reports are visible to authenticated users
    if report["status"] in ACTIVE_STATUSES:
        return True

    # Administrators can access all reports
    role_response = (
        database.table("user_roles").select("role").eq("user_id", user_id).execute()
    )

    is_admin = bool(role_response.data and role_response.data[0]["role"] == "admin")

    if is_admin:
        return True

    # Claimant accessing the linked found report
    submitted_claims = (
        database.table("claims")
        .select("id")
        .eq("report_id", report["id"])
        .eq("claimant_id", user_id)
        .in_("status", ["approved", "completed"])
        .limit(1)
        .execute()
    )

    if submitted_claims.data:
        return True

    # Finder accessing the claimant's linked lost report
    linked_claims = (
        database.table("claims")
        .select("report_id")
        .eq("lost_report_id", report["id"])
        .in_("status", ["approved", "completed"])
        .execute()
    )

    found_report_ids = [claim["report_id"] for claim in linked_claims.data]

    if found_report_ids:
        owned_reports = (
            database.table("reports")
            .select("id")
            .in_("id", found_report_ids)
            .eq("user_id", user_id)
            .eq("report_type", "found")
            .limit(1)
            .execute()
        )

        if owned_reports.data:
            return True

    return False


# --------------------------------------------------
# Create a lost or found report
# --------------------------------------------------


@router.post("", status_code=201)
def submit_report(
    report_type: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    item_date: str = Form(...),
    category: str = Form("other"),
    color: str | None = Form(None),
    location_id: UUID | None = Form(None),
    location_description: str | None = Form(None),
    latitude: float | None = Form(None),
    longitude: float | None = Form(None),
    image: UploadFile | None = File(None),
    user=Depends(get_current_user),
):

    try:
        data = ReportCreate(
            report_type=report_type,
            title=title,
            description=description,
            item_date=item_date,
            category=category,
            color=color,
            location_id=location_id,
            location_description=location_description,
            latitude=latitude,
            longitude=longitude,
        )

    except ValidationError as error:
        raise HTTPException(
            status_code=422,
            detail=error.errors(
                include_context=False,
                include_input=False,
            ),
        )

    return create_report(
        user_id=user.id,
        report_data=data,
        upload=image,
    )


# --------------------------------------------------
# Browse active reports
# --------------------------------------------------


@router.get("")
def list_reports(
    report_type: Literal["lost", "found"] | None = None,
    category: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(get_current_user),
):

    database = get_database()

    query = (
        database.table("reports").select(REPORT_FIELDS).in_("status", ACTIVE_STATUSES)
    )

    if report_type:
        query = query.eq("report_type", report_type)

    if category:
        query = query.eq(
            "category",
            category.strip().lower(),
        )

    response = (
        query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()
    )

    return {
        "items": response.data,
        "limit": limit,
        "offset": offset,
    }


# --------------------------------------------------
# Get the current user's reports
# --------------------------------------------------


@router.get("/mine")
def my_reports(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(get_current_user),
):

    database = get_database()

    response = (
        database.table("reports")
        .select(REPORT_FIELDS)
        .eq("user_id", str(user.id))
        .order("created_at", desc=True)
        .range(offset, offset + limit - 1)
        .execute()
    )

    return {"items": response.data}


# --------------------------------------------------
# Get individual report details
# --------------------------------------------------


@router.get("/{report_id}")
def report_details(
    report_id: UUID,
    user=Depends(get_current_user),
):

    database = get_database()

    response = (
        database.table("reports")
        .select(REPORT_FIELDS + ",user_id")
        .eq("id", str(report_id))
        .execute()
    )

    if not response.data:
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    report = response.data[0]

    if not can_view_report(database, report, user.id):
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    is_owner = report["user_id"] == str(user.id)

    # Do not expose the report owner's private user ID
    report.pop("user_id", None)

    report["is_owner"] = is_owner

    return report


# --------------------------------------------------
# Get report photographs
# --------------------------------------------------


@router.get("/{report_id}/images")
def report_images(
    report_id: UUID,
    user=Depends(get_current_user),
):

    database = get_database()

    result = (
        database.table("reports")
        .select("id,user_id,status")
        .eq("id", str(report_id))
        .execute()
    )

    if not result.data:
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    report = result.data[0]

    if not can_view_report(database, report, user.id):
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    response = (
        database.table("report_images")
        .select("id,storage_path,is_primary")
        .eq("report_id", str(report_id))
        .order("is_primary", desc=True)
        .execute()
    )

    images = []

    for item in response.data:
        images.append(
            {
                "id": item["id"],
                "is_primary": item["is_primary"],
                "url": get_signed_image_url(item["storage_path"]),
            }
        )

    return {"images": images}


# --------------------------------------------------
# Close a report
# --------------------------------------------------


def close_report(
    report_id: UUID,
    data: ReportClose,
    user=Depends(get_current_user),
):

    return execute_rpc(
        "close_item_report",
        {
            "p_actor": str(user.id),
            "p_report": str(report_id),
            "p_reason": data.reason,
        },
    )


# Explicitly resolve annotations before route registration.
# Workaround for the current Python 3.15 / FastAPI /
# Pydantic ForwardRef resolution issue.

close_report.__annotations__ = {
    "report_id": UUID,
    "data": ReportClose,
}


router.patch("/{report_id}/close")(close_report)
