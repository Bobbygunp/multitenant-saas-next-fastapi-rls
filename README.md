Team Tasks + Notes (Multi‑Tenant SaaS)

Overview
- FastAPI + PostgreSQL (with Alembic) backend using SQLModel.
- Next.js (App Router) frontend with simple, functional pages.
- Multi‑tenant isolation enforced at the database layer via PostgreSQL RLS.
- Auth via JWT; tenant context via `X-Tenant-ID` header set by the frontend.

Backend Milestones (implemented)
- Hello API: `GET /health` returns `{ "ok": true }`.
- Database + Alembic migrations wired to Postgres.
- Core schema: users, tenants, memberships, projects, tasks.
- Auth: `POST /auth/register`, `POST /auth/login` → JWT.
- Tenant context: `X-Tenant-ID` required and membership check enforced.
- Row Level Security: enabled on `projects` and `tasks` with policies; per‑request `SET LOCAL app.tenant_id`.

Frontend Milestones (implemented)
- Auth UI: login + register; stores JWT in localStorage (simple v1).
- Org setup: create org, list/switch orgs.
- Projects + Tasks UI: list/create projects; per‑project tasks list/create; status update; filtering + pagination.

Quick Start
1) Start Postgres via Docker
   - From `infra/`, run: `docker compose up -d`
   - This exposes Postgres on `localhost:55432` with user `app`, password `app`, db `appdb`.

2) Configure API
   - Set env var `DATABASE_URL=postgresql+psycopg://app:app@localhost:55432/appdb`
   - Optional: `SECRET_KEY=$(openssl rand -hex 32)`

3) Apply migrations (Alembic)
   - Activate your venv in `apps/api/` and run: `alembic upgrade head`

4) Run API (FastAPI/Uvicorn)
   - From `apps/api/`: `uvicorn api.main:app --reload --port 8000`

5) Run Web (Next.js)
   - From `apps/web/`: `npm install && npm run dev`
   - Open `http://localhost:3000`

Usage Flow
- Register/Login.
- Create an Organization (tenant) and it auto‑adds you as owner.
- Select active org on the Orgs page (sets `X-Tenant-ID`).
- Create Projects under the org.
- Open a project to manage Tasks: create, filter by status, paginate, and update status.

Security & Tenancy
- Every tenant‑scoped route checks membership and sets `SET LOCAL app.tenant_id`.
- PostgreSQL RLS policies ensure rows are only visible/mutable when `tenant_id` matches the active tenant context.

Notes
- Dev CORS is enabled for `http://localhost:3000` and `http://127.0.0.1:3000`.
- For production, lock down CORS origins and move JWT to httpOnly cookies.

Troubleshooting
- If you see CORS errors, ensure the API has restarted and that you’re using one of the allowed dev origins.
- If migrations fail, verify `DATABASE_URL` matches the compose settings above.

Utilities
- Install Docker (macOS): `brew install --cask docker`
- Generate a random secret: `openssl rand -hex 32`
