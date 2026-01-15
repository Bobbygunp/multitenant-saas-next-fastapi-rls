from sqlmodel import Field, SQLModel

class Tenant(SQLModel, table=True):
    __tablename__ = "tenants"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    created_by: int = Field(foreign_key="users.id", index=True)