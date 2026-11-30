from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_user
from app.schemas.claim import ClaimAction, ClaimCreate, QuestionsCreate
from app.services.claim_service import (
    create_claim,
    get_claim_details,
    get_questions,
    list_received_claims,
    list_submitted_claims,
    save_questions,
    update_claim,
)

router = APIRouter(prefix="/claims", tags=["Claims and Ownership"])


@router.put("/questions/{report_id}")
def configure_questions(
    report_id: UUID, data: QuestionsCreate, user=Depends(get_current_user)
):

    return save_questions(user.id, report_id, data)


@router.get("/questions/{report_id}")
def verification_questions(report_id: UUID, user=Depends(get_current_user)):

    return get_questions(report_id, user.id)


@router.post("", status_code=201)
def submit_claim(data: ClaimCreate, user=Depends(get_current_user)):

    return create_claim(user.id, data)


@router.get("/mine")
def my_claims(
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    user=Depends(get_current_user),
):

    return {"claims": list_submitted_claims(user.id, limit, offset)}


@router.get("/received/{report_id}")
def received_claims(
    report_id: UUID,
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    user=Depends(get_current_user),
):

    return {"claims": list_received_claims(user.id, report_id, limit, offset)}


@router.get("/{claim_id}")
def claim_details(claim_id: UUID, user=Depends(get_current_user)):

    return get_claim_details(claim_id, user.id)


@router.patch("/{claim_id}")
def change_claim_status(
    claim_id: UUID, data: ClaimAction, user=Depends(get_current_user)
):

    return update_claim(user.id, claim_id, data)
