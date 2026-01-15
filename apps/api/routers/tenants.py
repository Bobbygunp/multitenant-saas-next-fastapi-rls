from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select, SQLModel
from pydantic import BaseModel

from api.db import get_session
from api.core.deps import get_current_user
from api.models.user import User
from api.models.tenant import Tenant
from api.models.membership import Membership

router = APIRouter(prefix="/tenants", tags=["tenants"])

class TenantCreate(BaseModel):
    name: str

class TenantOut(BaseModel):
    id: int
    name: str
    role: str


@router.get("", response_model=List[TenantOut])
def list_my_tenants(
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    #Return the tenants that the user is a member of
    stmt = (
        select(Tenant.id, Tenant.name, Membership.role)
        .join(Membership, Membership.tenant_id == Tenant.id)
        .where(Membership.user_id == user.id)
        .order_by(Tenant.id)
    )
    rows = session.exec(stmt).all()

    return [TenantOut(id=t_id, name=t_name, role=role) for (t_id, t_name, role) in rows]

@router.post("", response_model=TenantOut, status_code=status.HTTP_201_CREATED)
def create_tenant(
    payload: TenantCreate,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    #Create a tenant and make the current user an 'owner' member.

    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Tenant name cannot be empty")
    
    tenant = Tenant(name=name, created_by=user.id)
    session.add(tenant)
    session.commit()
    session.refresh(tenant)

    membership = Membership(tenant_id=tenant.id, user_id=user.id, role="owner")
    session.add(membership)
    session.commit()

    return TenantOut(id=tenant.id, name=tenant.name, role=membership.role)
