Multi‑tenant SaaS — Next.js + FastAPI + Postgres (RLS)

Overview

- Full‑stack SaaS demo with strict tenant isolation using Postgres Row Level Security.
- Frontend: Next.js App Router (TypeScript), cookie‑based auth, org switcher, dashboard, projects, tasks, notes, audit page.
- Backend: FastAPI + SQLModel, JWT httpOnly cookie, role‑based access (owner/admin/member), Alembic migrations, background jobs, audit logging.

Key Features

- Auth: login/register; httpOnly cookie; logout endpoint; CORS configured for localhost dev.
- Multi‑tenancy: `X‑Tenant‑ID` header from selected org; Postgres enforces RLS via `SET LOCAL app.tenant_id`.
- Audit logs: per‑tenant logs + system‑scope (e.g., login/logout); filtered query API.
- Background jobs: simple in‑process scheduler writing per‑tenant audit entries.

Tech Stack

- Web: Next.js 16, React 19, TypeScript, Tailwind (utility classes), App Router.
- API: FastAPI, SQLModel, Alembic, psycopg, JWT (HS256), Pydantic.
- DB: Postgres with RLS; owner/app roles split.

Local Development

1) API and DB setup (see `apps/api/README.md` for full commands):
   - Create roles: `saas_owner` (migrations) and `saas_app` (runtime, NOBYPASSRLS).
   - Run Alembic migrations as owner; grant privileges to `saas_app`.
   - Start API on `http://localhost:8000` with `DATABASE_URL=postgresql+psycopg://saas_app:app@localhost:55432/saasdb`.

   Important: use `localhost` (not `127.0.0.1`) so SameSite cookies are sent.

2) Web
   - `npm install`
   - `npm run dev` → open `http://localhost:3000`
   - Root (`/`) redirects to `/login` (no cookie) or `/dashboard` (with cookie).

Navigation

- Top nav links: Dashboard, Projects, Orgs, Audit. Hidden on `/login` and `/register` for cleaner auth pages.

RLS Model (high‑level)

- On tenant‑scoped endpoints, the API validates membership and executes `SET LOCAL app.tenant_id = <tenant_id>` for the session/transaction.
- Policies only allow rows with matching `tenant_id`. Audit supports system rows (`tenant_id IS NULL`) for auth events; SELECT remains tenant‑scoped in app queries.

Troubleshooting

- 401 after login: ensure both web and API use `localhost` hostnames; mixed `127.0.0.1` will block cookies.
- Migrations/ownership: run Alembic as `saas_owner`; run API as `saas_app`.

License

- For demo/portfolio use.
