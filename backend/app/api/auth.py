from fastapi import APIRouter, Depends

from app.core.database import get_database
from app.core.security import get_current_user, require_admin

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/me")
def get_me(user=Depends(get_current_user)):

    database = get_database()

    profile = database.table("profiles").select("*").eq("id", str(user.id)).execute()

    role = (
        database.table("user_roles")
        .select("role")
        .eq("user_id", str(user.id))
        .execute()
    )

    return {
        "id": str(user.id),
        "email": user.email,
        "profile": (profile.data[0] if profile.data else None),
        "role": (role.data[0]["role"] if role.data else None),
    }


@router.get("/admin-check")
def admin_check(user=Depends(require_admin)):

    return {"message": "Administrator authorized"}
