from typing import Any, Optional
from sqlmodel import Session

from api.models.audit_log import AuditLog
from api.models.membership import Membership


def log_action(
    session: Session,
    *,
    tenant_id: Optional[int],
    user_id: Optional[int],
    action: str,
    entity_type: Optional[str] = None,
    entity_id: Optional[int] = None,
    meta: Optional[dict[str, Any]] = None,
) -> AuditLog:
    entry = AuditLog(
        tenant_id=tenant_id,
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        meta=meta or {},
    )
    session.add(entry)
    session.flush()
    return entry
