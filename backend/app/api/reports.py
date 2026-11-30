from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.core.database import get_database
from app.core.security import get_current_user
from app.schemas.report import ReportCreate
from app.services.claim_service import execute_rpc
from app.services.report_service import REPORT_FIELDS, create_report
from app.services.storage_service import get_signed_image_url

router = APIRouter(prefix="/reports", tags=["Reports"])


ACTIVE_STATUSES = ["open", "matched", "claim_pending"]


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
            detail=error.errors(include_context=False, include_input=False),
        )

    return create_report(user_id=user.id, report_data=data, upload=image)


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
        query = query.eq("category", category.strip().lower())

    response = (
        query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()
    )

    return {"items": response.data, "limit": limit, "offset": offset}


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


@router.get("/{report_id}")
def report_details(report_id: UUID, user=Depends(get_current_user)):

    database = get_database()

    response = (
        database.table("reports")
        .select(REPORT_FIELDS + ",user_id")
        .eq("id", str(report_id))
        .execute()
    )

    if not response.data:
        raise HTTPException(status_code=404, detail="Report not found")

    report = response.data[0]

    is_owner = report.pop("user_id") == str(user.id)

    if not is_owner and report["status"] not in ACTIVE_STATUSES:
        raise HTTPException(status_code=404, detail="Report not found")

    report["is_owner"] = is_owner

    return report


@router.get("/{report_id}/images")
def report_images(report_id: UUID, user=Depends(get_current_user)):

    database = get_database()

    owner = (
        database.table("reports")
        .select("id")
        .eq("id", str(report_id))
        .eq("user_id", str(user.id))
        .execute()
    )

    if not owner.data:
        raise HTTPException(status_code=404, detail="Report not found")

    response = (
        database.table("report_images")
        .select("id,storage_path,is_primary")
        .eq("report_id", str(report_id))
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


class ReportClose(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    reason: str = Field(default="Closed by report owner", min_length=3, max_length=500)


@router.patch("/{report_id}/close")
def close_report(report_id: UUID, data: ReportClose, user=Depends(get_current_user)):

    return execute_rpc(
        "close_item_report",
        {"p_actor": str(user.id), "p_report": str(report_id), "p_reason": data.reason},
    )
