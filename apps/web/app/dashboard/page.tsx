"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/app/lib/api";
import { getActiveTenantId, setActiveTenantId } from "@/app/lib/tenant";

type TenantOut = { id: number; name: string; role: string };
type ProjectOut = { id: number; tenant_id: number; name: string; created_by: number };
type Task = { id: number; tenant_id: number; project_id: number; title: string; status: string; created_by: number };
type Note = { id: number; tenant_id: number; project_id: number; task_id?: number | null; body: string; created_by: number };

export default function DashboardPage() {
  const router = useRouter();

  const [orgs, setOrgs] = useState<TenantOut[]>([]);
  const [activeTenantId, setActiveTenantIdState] = useState<string | null>(null);
  const [projects, setProjects] = useState<ProjectOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  // token is httpOnly cookie; we can't read it client-side
  const [recentTasks, setRecentTasks] = useState<Task[]>([]);
  const [recentNotes, setRecentNotes] = useState<Note[]>([]);

  useEffect(() => {
    async function load() {
      setLoading(true);
      setError(null);
      try {
        // Load orgs
        const tenants: TenantOut[] = await apiFetch("/tenants", { method: "GET" });
        setOrgs(tenants);

        let tid = getActiveTenantId();
        if (!tid && tenants.length > 0) {
          tid = String(tenants[0].id);
          setActiveTenantId(tid);
        }
        if (!tid) {
          router.push("/orgs");
          return;
        }
        setActiveTenantIdState(tid);

        // Load projects for active tenant
        const projs: ProjectOut[] = await apiFetch("/projects", { method: "GET" });
        setProjects(Array.isArray(projs) ? projs : []);

        // Load recent tasks/notes and invites
        const [tasksData, notesData] = await Promise.all([
          apiFetch("/tasks/recent?limit=5"),
          apiFetch("/notes/recent?limit=5"),
        ]);
        setRecentTasks(Array.isArray(tasksData) ? tasksData : []);
        setRecentNotes(Array.isArray(notesData) ? notesData : []);
      } catch (err: any) {
        // If unauthorized, bounce to login
        if (err && (err.status === 401 || String(err.message || "").toLowerCase().includes("missing credentials"))) {
          router.push("/login");
          return;
        }
        setError(err.message || "Failed to load dashboard data");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [router]);

  function onChangeOrg(e: React.ChangeEvent<HTMLSelectElement>) {
    const v = e.target.value;
    setActiveTenantId(v);
    setActiveTenantIdState(v);
    // Reload projects for new tenant
    (async () => {
      try {
        setLoading(true);
        const projs: ProjectOut[] = await apiFetch("/projects", { method: "GET" });
        setProjects(Array.isArray(projs) ? projs : []);
      } catch (err) {
        setProjects([]);
      } finally {
        setLoading(false);
      }
    })();
  }

  const activeOrg = orgs.find((o) => String(o.id) === activeTenantId);

  return (
    <div className="container">
      {/* Header */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 20 }}>
        <div>
          <h1 className="page-title" style={{ marginBottom: 0 }}>Dashboard</h1>
          <div className="help-text" style={{ marginTop: 6 }}>
            {activeOrg ? (
              <>Active Organization: <b>{activeOrg.name}</b> (#{activeOrg.id})</>
            ) : (
              <>Select an organization to continue</>
            )}
          </div>
        </div>
        <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
          <select value={activeTenantId ?? ""} onChange={onChangeOrg} className="select" style={{ width: 240 }}>
            {!activeTenantId && <option value="">Select org…</option>}
            {orgs.map((o) => (
              <option key={o.id} value={String(o.id)}>
                {o.name} ({o.role})
              </option>
            ))}
          </select>
          <button onClick={() => router.push("/orgs")} className="btn btn-outline">
            Manage Orgs
          </button>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <Card>
          <div className="help-text">Projects</div>
          <div className="text-3xl font-bold">{projects.length}</div>
          <div className="flex gap-2 mt-2">
            <button onClick={() => router.push("/projects")} className="btn btn-outline text-sm">View All</button>
            <button onClick={() => router.push("/projects/new")} className="btn btn-primary text-sm">+ New</button>
          </div>
        </Card>

        <Card>
          <div className="help-text">Get Started</div>
          <div className="flex flex-col gap-2 mt-2">
            <button onClick={() => router.push("/projects/new")} className="btn btn-outline text-sm">➕ Create a project</button>
            <button onClick={() => router.push("/projects")} className="btn btn-outline text-sm">🧩 Add your first task</button>
            <button onClick={() => router.push("/projects")} className="btn btn-outline text-sm">📝 Write a note</button>
          </div>
        </Card>

        <Card>
          <div className="help-text">Account</div>
          <div className="mt-2">Auth: Cookie-based session</div>
          <div className="mt-2 flex gap-2 flex-wrap">
            <button onClick={() => router.push("/login")} className="btn btn-outline text-sm">Login</button>
            <button onClick={() => router.push("/register")} className="btn btn-outline text-sm">Register</button>
            <button
              onClick={async () => {
                try {
                  await fetch("http://localhost:8000/auth/logout", { method: "POST", credentials: "include" });
                } catch {}
                router.push("/login");
              }}
              className="btn btn-outline text-sm"
            >
              Logout
            </button>
          </div>
        </Card>

        
      </div>

      {/* Recent Projects */}
      <div className="mt-6">
        <h2 className="text-xl mb-2">Recent Projects</h2>
        {loading && <div>Loading…</div>}
        {error && <div className="help-text" style={{ color: "crimson" }}>{error}</div>}
        {!loading && !error && projects.length === 0 && (
          <div className="card"><div className="card-body">No projects yet.</div></div>
        )}
        {!loading && !error && projects.length > 0 && (
          <div className="card" style={{ overflow: "hidden" }}>
            {projects.slice(0, 5).map((p) => (
              <div key={p.id} className="list-item" style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                <div>
                  <div className="font-semibold">{p.name}</div>
                  <div className="help-text" style={{ fontSize: 12 }}>ID: {p.id} • Tenant: {p.tenant_id}</div>
                </div>
                <button onClick={() => router.push(`/projects/${p.id}`)} className="btn btn-outline text-sm">
                  Open
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recent Tasks & Notes */}
      <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card>
          <div className="help-text">Recent Tasks</div>
          {recentTasks.length === 0 && <div className="help-text mt-2">No recent tasks.</div>}
          {recentTasks.length > 0 && (
            <div className="mt-2">
              {recentTasks.map((t) => (
                <div key={t.id} className="list-item" style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <div>
                    <div className="font-medium">{t.title}</div>
                    <div className="help-text" style={{ fontSize: 12 }}>#{t.id} • {t.status}</div>
                  </div>
                  <button onClick={() => router.push(`/projects/${t.project_id}`)} className="btn btn-outline text-sm">Open</button>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card>
          <div className="help-text">Recent Notes</div>
          {recentNotes.length === 0 && <div className="help-text mt-2">No recent notes.</div>}
          {recentNotes.length > 0 && (
            <div className="mt-2">
              {recentNotes.map((n) => (
                <div key={n.id} className="list-item">
                  <div>{n.body}</div>
                  <div className="help-text" style={{ fontSize: 12 }}>Note #{n.id} • Project {n.project_id}</div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

function Card({ children }: { children: React.ReactNode }) {
  return <div className="card"><div className="card-body min-h-32">{children}</div></div>;
}

// Invite feature removed
