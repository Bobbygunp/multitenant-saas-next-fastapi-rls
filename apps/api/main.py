from typing import Union, Annotated
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Field, Session, SQLModel, create_engine, select
import os

from api.routers.auth import router as auth_router
from api.routers.projects import router as projects_router
from api.routers.tasks import router as tasks_router
from api.routers.tenants import router as tenants_router
from api.routers.notes import router as notes_router
from api.routers.audit import router as audit_router
from api.core.jobs import start_scheduler


# DATABASE_URL = os.getenv(
#     "DATABASE_URL",
#     "postgresql+psycopg://app:app@localhost:5432/appdb",
# )

#connect_args is used only for sqlite
'''connect_args = {"check_same_thread": False}
engine = create_engine(DATABASE_URL, connect_args=connect_args)'''

# engine = create_engine(DATABASE_URL, echo=True)

# class Hero(SQLModel, table=True):
#     id: int | None = Field(default=None, primary_key=True)
#     name: str = Field(index=True)
#     age: int | None = Field(default=None, index=True)
#     secret_name: str

# def create_db_and_tables():
#     SQLModel.metadata.create_all(engine)

# def get_session():
#     with Session(engine) as session:
#         yield session

# SessionDep = Annotated[Session, Depends(get_session)]
# "postgresql+psycopg://saas_app:app@localhost:55432/saasdb" This is the common postgres connection or maybe export DATABASE_URL='postgresql+psycopg://saas_owner:ownerpass@localhost:55432/saasdb'

app = FastAPI()

# Allow configuring CORS via env; default to dev origins
origins_env = os.getenv("ALLOWED_ORIGINS")
if origins_env:
    allowed_origins = [o.strip() for o in origins_env.split(",") if o.strip()]
else:
    allowed_origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],  # includes OPTIONS
    allow_headers=["*"],  # includes Content-Type, Authorization, X-Tenant-ID, etc.
)
app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(tasks_router)
app.include_router(notes_router)
app.include_router(tenants_router)
app.include_router(audit_router)

# class Item(BaseModel):
#     name: str
#     price: float
#     is_offer: Union[bool, None] = None

@app.get("/")
async def read_root():
    return {"Hello": "World"}

@app.get("/health/")
async def hello_api():
    return {"ok": True}

# @app.get("/items/{item_id}")
# async def read_item(item_id: int, q: Union[str, None] = None):
#     return {"item_id": item_id, "q": q}

# @app.put("/items/{item_id}")
# async def update_item(item_id: int, item: Item):
#     return {"item_name": item.name, "item_id": item_id}

# @app.on_event("startup")
# def on_startup():
#     create_db_and_tables()

# @app.post("/heroes/")
# def create_hero(hero: Hero, session: SessionDep) -> Hero:
#     session.add(hero)
#     session.commit()
#     session.refresh(hero)
#     return hero

# @app.get("/heroes/")
# def read_heroes(
#     session: SessionDep,
#     offset: int = 0,
#     limit: Annotated[int, Query(le=100)] = 100,
# ) -> list[Hero]:
#     heroes = session.exec(select(Hero).offset(offset).limit(limit)).all()
#     return heroes

# @app.get("/heroes/{hero_id}")
# def read_hero(hero_id: int, session: SessionDep) -> Hero:
#     hero = session.get(Hero, hero_id)
#     if not hero:
#         raise HTTPException(status_code=404, detail="Hero not found")
#     return hero

# @app.delete("/heroes/{hero_id}")
# def delete_hero(hero_id: int, session: SessionDep):
#     hero = session.get(Hero, hero_id)
#     if not hero:
#         raise HTTPException(status_code=404, detail="Hero not found")
#     session.delete(hero)
#     session.commit()
#     return {"ok": True}


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.get("/items/")
async def read_items(token: Annotated[str, Depends(oauth2_scheme)]):
    return {"token": token}


@app.on_event("startup")
def _start_jobs():
    # lightweight in-process scheduler for background jobs
    start_scheduler()
