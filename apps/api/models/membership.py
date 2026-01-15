from sqlmodel import Field, SQLModel

class Membership(SQLModel, table=True):
    __tablename__ = "memberships"

    tenant_id: int = Field(foreign_key="tenants.id", primary_key=True)
    user_id: int = Field(foreign_key="users.id", primary_key=True)
    role: str = Field(index=True)