from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.security import get_current_user
from app.schemas.message import MessageCreate
from app.services.message_service import (
    get_message_history,
    list_conversations,
    send_message,
)

router = APIRouter(prefix="/messages", tags=["Private Messaging"])


@router.get("/conversations")
def conversations(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(get_current_user),
):

    return {"conversations": list_conversations(user.id, limit, offset)}


@router.get("/{claim_id}")
def message_history(
    claim_id: UUID,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(get_current_user),
):

    return get_message_history(claim_id, user.id, limit, offset)


@router.post("", status_code=201)
def create_message(data: MessageCreate, user=Depends(get_current_user)):

    return send_message(user.id, data)
