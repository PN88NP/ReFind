from typing import Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.core.security import get_current_user
from app.services.ml_service import to_serializable
from app.services.search_service import find_duplicate_reports, smart_search
from app.services.storage_service import validate_image

router = APIRouter(prefix="/search", tags=["Smart Search"])


@router.post("")
def search_items(
    query: str | None = Form(None, max_length=1000),
    report_type: Literal["lost", "found"] | None = Form(None),
    category: str | None = Form(None),
    top_k: int = Form(20, ge=1, le=100),
    image: UploadFile | None = File(None),
    user=Depends(get_current_user),
):

    query = query.strip() if query else None

    if not query and image is None:
        raise HTTPException(status_code=400, detail=("Provide a description or image"))

    processed_image = None

    if image is not None:
        processed_image, _ = validate_image(image)

    results = smart_search(
        query=query,
        image=processed_image,
        report_type=report_type,
        category=category,
        top_k=top_k,
    )

    return {"results": results, "count": len(results)}


@router.post("/duplicates")
def check_duplicates(
    description: str = Form(..., min_length=5, max_length=2000),
    report_type: Literal["lost", "found"] = Form(...),
    image: UploadFile | None = File(None),
    user=Depends(get_current_user),
):

    processed_image = None

    if image is not None:
        processed_image, _ = validate_image(image)

    duplicates = find_duplicate_reports(
        user_id=user.id,
        description=description,
        report_type=report_type,
        image=processed_image,
    )

    return to_serializable(
        {"possible_duplicate": bool(duplicates), "duplicates": duplicates}
    )
