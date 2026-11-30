from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.security import get_current_user
from app.services.notification_service import (
    get_unread_count,
    list_notifications,
    mark_all_notifications_read,
    mark_notification_read,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("")
def notifications(
    unread_only: bool = False,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(get_current_user),
):

    return {"notifications": list_notifications(user.id, unread_only, limit, offset)}


@router.get("/unread-count")
def unread_count(user=Depends(get_current_user)):

    return {"unread_count": get_unread_count(user.id)}


@router.patch("/read-all")
def read_all(user=Depends(get_current_user)):

    return mark_all_notifications_read(user.id)


@router.patch("/{notification_id}/read")
def read_notification(notification_id: UUID, user=Depends(get_current_user)):

    success = mark_notification_read(user.id, notification_id)

    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")

    return {"message": "Notification marked as read"}
