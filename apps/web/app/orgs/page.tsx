"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/app/lib/api";
import { getToken } from "@/app/lib/auth";
import { getActiveTenantId, setActiveTenantId } from "@/app/lib/tenant";

type TenantOut = {
  id: number;
  name: string;
  role: string;
};

export default function OrgsPage() {
  const router = useRouter();

  const [orgs, setOrgs] = useState<TenantOut[]>([]);
  const [activeTenantId, setActiveTenantIdState] = useState<string | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = getToken();
    if (!token) {
      router.push("/login");
      return;
    }

    async function load() {
      setLoading(true);
      setError(null);

      try {
        const data: TenantOut[] = await apiFetch("/tenants", { method: "GET" });
        setOrgs(data);

        const existing = getActiveTenantId();
        if (existing) {
          setActiveTenantIdState(existing);
        } else if (data.length > 0) {
          const first = String(data[0].id);
          setActiveTenantId(first);
          setActiveTenantIdState(first);
        }
      } catch (err: any) {
        setError(err.message || "Failed to load orgs");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [router]);

  function onSelectOrg(id: number) {
    const v = String(id);
    setActiveTenantId(v);
    setActiveTenantIdState(v);
    router.push("/dashboard");
  }

  return (
    <div className="container" style={{ maxWidth: 840 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1 className="page-title">Your Organizations</h1>

        <button
          onClick={() => router.push("/orgs/new")}
          className="btn btn-primary"
        >
          + Create Org
        </button>
      </div>

      <p className="help-text" style={{ marginBottom: 18 }}>
        Select an org to continue. This sets your active tenant (X-Tenant-ID).
      </p>

      {loading && <div>Loading orgs...</div>}

      {error && <div className="help-text" style={{ color: "crimson", marginBottom: 12 }}>{error}</div>}

      {!loading && !error && orgs.length === 0 && (
        <div className="card"><div className="card-body">
          <p style={{ margin: 0 }}>You don't belong to any org yet.</p>
          <button
            onClick={() => router.push("/orgs/new")}
            className="btn btn-outline"
            style={{ marginTop: 12 }}
          >
            Create your first org
          </button>
        </div></div>
      )}

      {!loading && !error && orgs.length > 0 && (
        <div className="card" style={{ overflow: "hidden" }}>
          {orgs.map((org) => {
            const isActive = String(org.id) === String(activeTenantId);

            return (
              <div
                key={org.id}
                className="list-item"
                style={{ display: "flex", justifyContent: "space-between", alignItems: "center", background: isActive ? "#eef4ff" : undefined }}
              >
                <div>
                  <div style={{ fontWeight: 700 }}>{org.name}</div>
                  <div className="help-text" style={{ marginTop: 2 }}>
                    Tenant ID: {org.id} • Role: {org.role}
                  </div>
                </div>

                <button
                  onClick={() => onSelectOrg(org.id)}
                  className={`btn ${isActive ? "btn-primary" : "btn-outline"}`}
                >
                  {isActive ? "Active" : "Select"}
                </button>
              </div>
            );
          })}
        </div>
      )}

      <div style={{ marginTop: 20 }}>
        <button
          onClick={() => router.push("/dashboard")}
          className="btn btn-outline"
        >
          Back to Dashboard
        </button>
      </div>
    </div>
  );
}
