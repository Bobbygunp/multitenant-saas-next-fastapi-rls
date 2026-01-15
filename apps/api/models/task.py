from typing import Annotated
from sqlmodel import Field, SQLModel, create_engine, select

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: int | None = Field(default=None, primary_key=True)
    tenant_id: int = Field(foreign_key="tenants.id", index=True)
    project_id: int = Field(foreign_key="projects.id", index=True)
    title: str
    status: str = Field(index=True, default="todo")
    assigned_to: int | None = Field(default=None, index=True, foreign_key="users.id")
    created_by: int = Field(foreign_key="users.id", index=True)