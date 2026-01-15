"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/app/lib/api";
import { getToken } from "@/app/lib/auth";
import { getActiveTenantId } from "@/app/lib/tenant";

type ProjectOut = {
  id: number;
  tenant_id: number;
  name: string;
  created_by: number;
};

export default function ProjectsPage() {
  const router = useRouter();

  const [projects, setProjects] = useState<ProjectOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // ✅ Fix hydration: start with null and load from localStorage after mount
  const [activeTenantId, setActiveTenantIdState] = useState<string | null>(null);

  useEffect(() => {
    // ✅ This runs only in the browser
    setActiveTenantIdState(getActiveTenantId());
  }, []);

  useEffect(() => {
    const token = getToken();
    if (!token) {
      router.push("/login");
      return;
    }

    const tid = getActiveTenantId();
    if (!tid) {
      router.push("/orgs");
      return;
    }

    async function load() {
      setLoading(true);
      setError(null);

      try {
        const data = await apiFetch("/projects", { method: "GET" });
        setProjects(Array.isArray(data) ? data : []);
      } catch (err: any) {
        setError(err.message || "Failed to load projects");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [router]);

  return (
    <div className="container" style={{ maxWidth: 900 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
        <h1 className="page-title">Projects</h1>

        <button
          onClick={() => router.push("/projects/new")}
          className="btn btn-primary"
        >
          + Create Project
        </button>
      </div>

      {/* ✅ No hydration mismatch now */}
      <p className="help-text" style={{ marginBottom: 18 }}>
        Active Tenant: <b style={{ color: "inherit" }}>{activeTenantId ?? "None"}</b>
      </p>

      {loading && <div>Loading projects...</div>}

      {error && <div className="help-text" style={{ color: "crimson", marginBottom: 12 }}>{error}</div>}

      {!loading && !error && projects.length === 0 && (
        <div className="card"><div className="card-body">
          <p style={{ margin: 0 }}>No projects found for this tenant.</p>
          <button
            onClick={() => router.push("/projects/new")}
            className="btn btn-outline"
            style={{ marginTop: 12 }}
          >
            Create your first project
          </button>
        </div></div>
      )}

      {!loading && !error && projects.length > 0 && (
        <div className="card" style={{ overflow: "hidden" }}>
          {projects.map((p) => (
            <div
              key={p.id}
              className="list-item"
              style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}
            >
              <div>
                <div style={{ fontWeight: 700 }}>{p.name}</div>
                <div className="help-text" style={{ marginTop: 2 }}>
                  Project ID: {p.id} • Tenant: {p.tenant_id} • Created by: {p.created_by}
                </div>
              </div>

              <button
                onClick={() => router.push(`/projects/${p.id}`)}
                className="btn btn-outline"
              >
                View
              </button>
            </div>
          ))}
        </div>
      )}

      <div style={{ marginTop: 20, display: "flex", gap: 10 }}>
        <button onClick={() => router.push("/orgs")} className="btn btn-outline">
          Switch Org
        </button>

        <button onClick={() => router.push("/dashboard")} className="btn btn-outline">
          Back to Dashboard
        </button>
      </div>
    </div>
  );
}
