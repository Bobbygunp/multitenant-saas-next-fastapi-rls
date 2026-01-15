from sqlmodel import Field, SQLModel

class Project(SQLModel, table=True):
    __tablename__ = "projects"

    id: int | None = Field(default=None, primary_key=True)
    tenant_id: int = Field(foreign_key="tenants.id", index=True)
    name: str = Field(index=True)
    created_by: int = Field(foreign_key="users.id", index=True)
