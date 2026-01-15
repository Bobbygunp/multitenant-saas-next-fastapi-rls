from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlmodel import Session, select
from sqlalchemy import func

from api.db import get_session
from api.core.deps import require_tenant_member
from api.models.audit_log import AuditLog
from api.models.membership import Membership


router = APIRouter(prefix="/audit", tags=["audit"]) 


class AuditLogOut(BaseModel):
    id: int
    tenant_id: Optional[int] = None
    user_id: Optional[int] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[int] = None
    meta: dict | None = None
    created_at: str


@router.get("/logs")
def list_logs(
    action: Optional[str] = Query(None),
    entity_type: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    stmt = select(AuditLog).where(AuditLog.tenant_id.is_not(None)).order_by(AuditLog.id.desc())
    count_stmt = select(func.count()).select_from(AuditLog).where(AuditLog.tenant_id.is_not(None))
    if action:
        stmt = stmt.where(AuditLog.action == action)
        count_stmt = count_stmt.where(AuditLog.action == action)
    if entity_type:
        stmt = stmt.where(AuditLog.entity_type == entity_type)
        count_stmt = count_stmt.where(AuditLog.entity_type == entity_type)

    total = session.exec(count_stmt).one()
    items = session.exec(stmt.offset(offset).limit(limit)).all()
    return {
        "items": [
            AuditLogOut(
                id=i.id,
                tenant_id=i.tenant_id,
                user_id=i.user_id,
                action=i.action,
                entity_type=i.entity_type,
                entity_id=i.entity_id,
                meta=i.meta,
                created_at=i.created_at.isoformat() if hasattr(i.created_at, "isoformat") else str(i.created_at),
            )
            for i in items
        ],
        "total": int(total or 0),
    }
