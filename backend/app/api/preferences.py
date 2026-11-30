from fastapi import APIRouter, Depends, HTTPException

from app.core.database import get_database
from app.core.security import get_current_user
from app.schemas.preferences import PreferencesUpdate

router = APIRouter(prefix="/preferences", tags=["User Preferences"])


@router.get("")
def get_preferences(user=Depends(get_current_user)):

    db = get_database()

    response = (
        db.table("user_preferences")
        .select("*")
        .eq("user_id", str(user.id))
        .limit(1)
        .execute()
    )

    if not response.data:
        raise HTTPException(status_code=404, detail="Preferences not found")

    return response.data[0]


@router.patch("")
def update_preferences(data: PreferencesUpdate, user=Depends(get_current_user)):

    db = get_database()

    updates = data.model_dump(exclude_none=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No preferences provided")

    response = (
        db.table("user_preferences")
        .update(updates)
        .eq("user_id", str(user.id))
        .execute()
    )

    if not response.data:
        raise HTTPException(status_code=404, detail="Preferences not found")

    return response.data[0]
