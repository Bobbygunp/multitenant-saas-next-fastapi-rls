API (FastAPI) — Multi-tenant SaaS Backend

Features

- FastAPI with modular routers: auth, tenants, projects, tasks, notes, audit.
- PostgreSQL with strict tenant isolation via RLS using current_setting('app.tenant_id').
- AuthN/AuthZ: JWT httpOnly cookie; membership with roles (owner/admin/member) and role checks.
- Background jobs: in-process scheduler for periodic reports (configurable via env).
- Audit logs: persisted audit trail for key actions with RLS and query API.
- OpenAPI docs: /docs and /openapi.json.

Environment

- DATABASE_URL: runtime → `postgresql+psycopg://saas_app:app@localhost:55432/saasdb`
- DATABASE_URL: migrations → `postgresql+psycopg://saas_owner:ownerpass@localhost:55432/saasdb`
- ALLOWED_ORIGINS: `http://localhost:3000` (prefer localhost to ensure cookies)
- START_SCHEDULER=true | false (default true)
- SCHEDULE_INTERVAL_SECONDS=3600
- SMTP_HOST/SMTP_PORT/SMTP_USER/SMTP_PASS/FROM_EMAIL for real emails (optional)

Quick start

1) Create DB and roles (once)
   - Create roles:
     - `CREATE ROLE saas_owner LOGIN PASSWORD 'ownerpass';`
     - `CREATE DATABASE saasdb OWNER saas_owner;`
     - `CREATE ROLE saas_app LOGIN PASSWORD 'app' NOBYPASSRLS;`
   - Transfer ownership to `saas_owner` if needed and grant privileges to `saas_app`.

2) Run Alembic migrations as owner
   - `export DATABASE_URL=postgresql+psycopg://saas_owner:ownerpass@localhost:55432/saasdb`
   - `alembic upgrade head`

3) Start API as app role
   - `export DATABASE_URL=postgresql+psycopg://saas_app:app@localhost:55432/saasdb`
   - `uvicorn api.main:app --reload --port 8000`

4) Use X-Tenant-ID header on tenant-scoped requests
   - Frontend sets `X-Tenant-ID` from selected org; cookies are sent via `credentials: include`.

RLS model

- App sets `SET LOCAL app.tenant_id = <tenant_id>` per request when membership is validated.
- Policies limit SELECT/INSERT/UPDATE/DELETE to rows where tenant_id matches.

Auth / Audit

- POST /auth/login → sets httpOnly cookie `access_token`
- POST /auth/logout → clears cookie; system-scope audit row
- GET /audit/logs?limit=&offset=&action=&entity_type= → tenant paginated logs

Dev notes

- Prefer `localhost` hostnames (not `127.0.0.1`) so SameSite cookies are included on fetch/XHR.
