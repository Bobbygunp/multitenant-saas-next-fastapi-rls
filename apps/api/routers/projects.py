from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from pydantic import BaseModel

from api.db import get_session
from api.core.deps import require_tenant_member, require_role
from api.core.audit import log_action
from api.models.membership import Membership
from api.models.project import Project

router = APIRouter(prefix="/projects", tags=["projects"])

class ProjectCreate(BaseModel):
    name: str

class ProjectOut(BaseModel):
    id: int
    tenant_id: int
    name: str
    created_by: int

@router.get("")
def list_projects(
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session)
):
    
    tenant_id = membership.tenant_id
    # projects = session.exec(
    #     select(Project).where(Project.tenant_id == tenant_id)
    # ).all()
    # projects = session.exec(select(Project)).all()

    # Because RLS is active + app.tenant_id is set, this returns ONLY tenant rows
    projects = session.exec(select(Project).order_by(Project.id)).all()
    
    return projects


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Project name cannot be empty")
    
    project = Project(
        tenant_id=membership.tenant_id,
        name=name,
        created_by=membership.user_id
    )

    session.add(project)

    # flush writes insert inside the same transaction (where SET LOCAL is not needed)
    session.flush()

    # build response before committing (no refresh needed)
    out = ProjectOut(
        id=project.id,
        tenant_id=project.tenant_id,
        name=project.name,
        created_by=project.created_by
    )

    # audit
    log_action(
        session,
        tenant_id=membership.tenant_id,
        user_id=membership.user_id,
        action="project.created",
        entity_type="project",
        entity_id=project.id,
        meta={"name": project.name},
    )

    session.commit()
    return out


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    membership: Membership = Depends(require_role(["owner", "admin"])),
    session: Session = Depends(get_session),
):
    # RLS will ensure only records in the active tenant are visible
    proj = session.exec(select(Project).where(Project.id == project_id)).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")

    session.delete(proj)
    log_action(
        session,
        tenant_id=membership.tenant_id,
        user_id=membership.user_id,
        action="project.deleted",
        entity_type="project",
        entity_id=project_id,
    )
    session.commit()
    return {"ok": True}
