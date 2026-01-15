from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlmodel import Session, select
from sqlalchemy import func

from api.db import get_session
from api.core.deps import require_tenant_member
from api.core.audit import log_action
from api.models.membership import Membership
from api.models.task import Task
from api.models.project import Project


def to_task_out(t: Task) -> "TaskOut":
    return TaskOut(
        id=t.id,
        tenant_id=t.tenant_id,
        project_id=t.project_id,
        title=t.title,
        status=t.status,
        created_by=t.created_by,
    )

router = APIRouter(prefix="/tasks", tags=["tasks"])

class TaskCreate(BaseModel):
    project_id: int
    title: str


class TaskOut(BaseModel):
    id: int
    tenant_id: int
    project_id: int
    title: str
    status: str
    created_by: int


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None # todo, in_progress, done


ALLOWED_STATUSES = {"todo", "in_progress", "done"}


@router.get("")
def list_tasks(
    project_id: int = Query(..., description="Project ID to list tasks for"),
    status_filter: Optional[str] = Query(
        None,
        alias="status",
        description="Optional: todo | in_progress| done",
    ),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    # List tasks for a project (in the active tenant)
    # Filtering and pagination

    # Ensure the project belongs to this tenant (RLS will also protect you)
    project = session.exec(select(Project).where(Project.id == project_id)).first()
    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )
    
    stmt = select(Task).where(Task.project_id == project_id).order_by(Task.id)

    if status_filter:
        if status_filter not in ALLOWED_STATUSES:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Allowed: {sorted(ALLOWED_STATUSES)}"
            )
        stmt = stmt.where(Task.status == status_filter)

    # total count
    count_stmt = select(func.count()).select_from(Task).where(Task.project_id == project_id)
    if status_filter:
        count_stmt = count_stmt.where(Task.status == status_filter)

    total = session.exec(count_stmt).one()
    tasks = session.exec(stmt.offset(offset).limit(limit)).all()
    return {
        "items": [to_task_out(t) for t in tasks],
        "total": int(total or 0),
    }


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Task title cannot be empty")
    

    # Validate whether project exists and belongs to tenant
    project = session.exec(select(Project).where(Project.id == payload.project_id)).first()
    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )
    

    task = Task(
        tenant_id=membership.tenant_id,
        project_id=payload.project_id,
        title=title,
        status="todo",
        created_by=membership.user_id,
    )

    session.add(task)
    # Ensure INSERT occurs within the transaction where SET LOCAL app.tenant_id is active
    session.flush()
    # audit
    log_action(
        session,
        tenant_id=membership.tenant_id,
        user_id=membership.user_id,
        action="task.created",
        entity_type="task",
        entity_id=task.id,
        meta={"title": task.title, "project_id": task.project_id},
    )
    out = to_task_out(task)
    session.commit()
    return out


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    # Update task title and/or status
    # RLS ensures you can only update tasks for your active tenant.

    task = session.exec(select(Task).where(Task.id == task_id)).first()
    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    
    if payload.title is not None:
        new_title = payload.title.strip()
        if not new_title:
            raise HTTPException(
                status_code=400,
                detail="Task title cannot be empty"
            )
        task.title = new_title

    if payload.status is not None:
        if payload.status not in ALLOWED_STATUSES:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Allowed: {sorted(ALLOWED_STATUSES)}"
            )
        task.status = payload.status

    session.add(task)
    session.flush()
    log_action(
        session,
        tenant_id=membership.tenant_id,
        user_id=membership.user_id,
        action="task.updated",
        entity_type="task",
        entity_id=task.id,
        meta={"title": task.title, "status": task.status},
    )
    out = to_task_out(task)
    session.commit()
    return out
@router.get("/recent", response_model=List[TaskOut])
def recent_tasks(
    limit: int = Query(5, ge=1, le=50),
    membership: Membership = Depends(require_tenant_member),
    session: Session = Depends(get_session),
):
    # Recent tasks across the tenant (order by id desc as proxy for recency)
    stmt = select(Task).order_by(Task.id.desc()).limit(limit)
    tasks = session.exec(stmt).all()
    return [to_task_out(t) for t in tasks]
