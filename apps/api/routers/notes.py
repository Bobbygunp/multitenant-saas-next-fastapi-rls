from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlmodel import Session, select
from sqlalchemy import func

from api.db import get_session
from api.core.deps import require_tenant_member
from api.core.audit import log_action
from api.models.membership import Membership
from api.models.note import Note
from api.models.project import Project
from api.models.task import Task


router = APIRouter(prefix="/notes", tags=["notes"])


class NoteCreate(BaseModel):
    project_id: int
    task_id: Optional[int] = None
    body: str


class NoteOut(BaseModel):
    id: int
    tenant_id: int
    project_id: int
    task_id: Optional[int] = None
    body: str
    created_by: int


def to_note_out(n: Note) -> NoteOut:
    return NoteOut(
        id=n.id,
        tenant_id=n.tenant_id,
        project_id=n.project_id,
        task_id=n.task_id,
        body=n.body,
        created_by=n.created_by,
    )


@router.get("")
def list_notes(
    project_id: int = Query(...),
    task_id: Optional[int] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    # Ensure project exists (RLS protects as well)
    proj = session.exec(select(Project).where(Project.id == project_id)).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")

    stmt = select(Note).where(Note.project_id == project_id).order_by(Note.id)
    count_stmt = select(func.count()).select_from(Note).where(Note.project_id == project_id)
    if task_id is not None:
        stmt = stmt.where(Note.task_id == task_id)
        count_stmt = count_stmt.where(Note.task_id == task_id)

    total = session.exec(count_stmt).one()
    items = session.exec(stmt.offset(offset).limit(limit)).all()
    return {
        "items": [to_note_out(n) for n in items],
        "total": int(total or 0),
    }


@router.get("/recent", response_model=List[NoteOut])
def recent_notes(
    limit: int = Query(5, ge=1, le=50),
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    # Tenant-scoped recent notes ordered by created_at desc
    stmt = select(Note).order_by(Note.id.desc()).limit(limit)
    items = session.exec(stmt).all()
    return [to_note_out(n) for n in items]


@router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
def create_note(
    payload: NoteCreate,
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    body = payload.body.strip()
    if not body:
        raise HTTPException(status_code=400, detail="Note body cannot be empty")

    # Validate project + optional task ownership under RLS
    proj = session.exec(select(Project).where(Project.id == payload.project_id)).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    if payload.task_id is not None:
        task = session.exec(select(Task).where(Task.id == payload.task_id)).first()
        if not task or task.project_id != payload.project_id:
            raise HTTPException(status_code=400, detail="Task does not belong to project")

    note = Note(
        tenant_id=membership.tenant_id,
        project_id=payload.project_id,
        task_id=payload.task_id,
        body=body,
        created_by=membership.user_id,
    )
    session.add(note)
    session.flush()
    log_action(
        session,
        tenant_id=membership.tenant_id,
        user_id=membership.user_id,
        action="note.created",
        entity_type="note",
        entity_id=note.id,
        meta={"project_id": note.project_id, "task_id": note.task_id},
    )
    out = to_note_out(note)
    session.commit()
    return out


class NoteUpdate(BaseModel):
    body: str


@router.patch("/{note_id}", response_model=NoteOut)
def update_note(
    note_id: int,
    payload: NoteUpdate,
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    note = session.exec(select(Note).where(Note.id == note_id)).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    body = payload.body.strip()
    if not body:
        raise HTTPException(status_code=400, detail="Note body cannot be empty")
    note.body = body
    session.add(note)
    session.flush()
    log_action(
        session,
        tenant_id=membership.tenant_id,
        user_id=membership.user_id,
        action="note.updated",
        entity_type="note",
        entity_id=note.id,
    )
    out = to_note_out(note)
    session.commit()
    return out


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    note_id: int,
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    note = session.exec(select(Note).where(Note.id == note_id)).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    session.delete(note)
    log_action(
        session,
        tenant_id=membership.tenant_id,
        user_id=membership.user_id,
        action="note.deleted",
        entity_type="note",
        entity_id=note_id,
    )
    session.commit()
    return {"ok": True}
