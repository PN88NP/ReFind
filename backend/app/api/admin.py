from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field

from app.core.security import require_admin
from app.services.admin_service import list_all_reports, list_audit_logs, list_users
from app.services.claim_service import execute_rpc

router = APIRouter(prefix="/admin", tags=["Administration"])


class ModerationRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    reason: str = Field(min_length=5, max_length=500)


@router.get("/reports")
def admin_reports(
    status: Literal["open", "matched", "claim_pending", "recovered", "closed"]
    | None = None,
    report_type: Literal["lost", "found"] | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(require_admin),
):

    return list_all_reports(
        status=status, report_type=report_type, limit=limit, offset=offset
    )


@router.get("/users")
def admin_users(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(require_admin),
):

    return list_users(limit, offset)


@router.get("/audit-logs")
def admin_audit_logs(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user=Depends(require_admin),
):

    return list_audit_logs(limit, offset)


@router.patch("/reports/{report_id}/close")
def moderate_report(
    report_id: UUID, data: ModerationRequest, user=Depends(require_admin)
):

    return execute_rpc(
        "close_item_report",
        {"p_actor": str(user.id), "p_report": str(report_id), "p_reason": data.reason},
    )
