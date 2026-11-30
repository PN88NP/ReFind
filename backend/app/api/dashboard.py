from fastapi import APIRouter, Depends

from app.core.security import get_current_user, require_admin
from app.services.dashboard_service import get_admin_dashboard, get_student_dashboard

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/student")
def student_dashboard(user=Depends(get_current_user)):

    return get_student_dashboard(user.id)


@router.get("/admin")
def admin_dashboard(user=Depends(require_admin)):

    return get_admin_dashboard(user.id)
