from fastapi import APIRouter, Depends, HTTPException

from app.core.database import get_database
from app.core.security import get_current_user
from app.schemas.profile import ProfileUpdate

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("")
def get_profile(user=Depends(get_current_user)):

    db = get_database()

    response = (
        db.table("profiles")
        .select("id,full_name,department,semester,created_at")
        .eq("id", str(user.id))
        .limit(1)
        .execute()
    )

    if not response.data:
        raise HTTPException(status_code=404, detail="Profile not found")

    return {**response.data[0], "email": user.email}


@router.patch("")
def update_profile(data: ProfileUpdate, user=Depends(get_current_user)):

    updates = data.model_dump(exclude_none=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No profile updates provided")

    db = get_database()

    response = db.table("profiles").update(updates).eq("id", str(user.id)).execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Profile not found")

    return {**response.data[0], "email": user.email}
