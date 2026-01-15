"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/app/lib/api";
import { getToken } from "@/app/lib/auth";
import { getActiveTenantId } from "@/app/lib/tenant";

type Log = {
  id: number;
  tenant_id: number;
  user_id?: number | null;
  action: string;
  entity_type?: string | null;
  entity_id?: number | null;
  meta?: any;
  created_at: string;
};

export default function AuditLogsPage() {
  const router = useRouter();
  const [logs, setLogs] = useState<Log[]>([]);
  const [action, setAction] = useState<string>("");
  const [limit, setLimit] = useState(20);
  const [page, setPage] = useState(0);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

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
  }, [router]);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      params.set("limit", String(limit));
      params.set("offset", String(page * limit));
      if (action.trim()) params.set("action", action.trim());
      const data: { items: Log[]; total: number } = await apiFetch(`/audit/logs?${params.toString()}`, { method: "GET" });
      const items = Array.isArray((data as any).items) ? data.items : [];
      setLogs(items);
      setTotal(typeof data.total === "number" ? data.total : items.length);
    } catch (err: any) {
      setError(err.message || "Failed to load logs");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [action, limit, page]);

  const hasNext = (page + 1) * limit < total;

  return (
    <div className="container">
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16 }}>
        <h1 className="page-title" style={{ marginBottom: 0 }}>Audit Logs</h1>
        <div style={{ display: "flex", gap: 8 }}>
          <button onClick={() => router.push("/dashboard")} className="btn btn-outline">Dashboard</button>
        </div>
      </div>

      {/* Filters */}
      <div className="toolbar" style={{ marginBottom: 12 }}>
        <div>
          <label style={{ marginRight: 8 }}>Action:</label>
          <input value={action} onChange={(e) => { setPage(0); setAction(e.target.value); }} className="input" placeholder="e.g., task.created" style={{ width: 260 }} />
        </div>
        <div>
          <label style={{ marginRight: 8 }}>Per page:</label>
          <select value={limit} onChange={(e) => { setPage(0); setLimit(Number(e.target.value)); }} className="select" style={{ width: 140 }}>
            {[10, 20, 50, 100].map(n => <option key={n} value={n}>{n}</option>)}
          </select>
        </div>
      </div>

      {loading && <div>Loading logs...</div>}
      {error && <div className="help-text" style={{ color: "crimson", marginBottom: 12 }}>{error}</div>}

      {!loading && logs.length === 0 && (
        <div className="card"><div className="card-body">No logs.</div></div>
      )}

      {!loading && logs.length > 0 && (
        <div className="card" style={{ overflow: "hidden" }}>
          <table className="table">
            <thead>
              <tr>
                <th>Time</th>
                <th>Action</th>
                <th>User</th>
                <th>Entity</th>
                <th>Meta</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((l) => (
                <tr key={l.id}>
                  <td>{new Date(l.created_at).toLocaleString()}</td>
                  <td>{l.action}</td>
                  <td>{l.user_id ?? "—"}</td>
                  <td>{l.entity_type ?? ""} {l.entity_id ?? ""}</td>
                  <td style={{ maxWidth: 420, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {l.meta ? JSON.stringify(l.meta) : ""}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Pagination */}
      <div style={{ marginTop: 16, display: "flex", gap: 10, alignItems: "center" }}>
        <button disabled={page === 0} onClick={() => setPage((p) => Math.max(0, p - 1))} className="btn btn-outline">← Prev</button>
        <div className="help-text">Page {page + 1} • Total {total}</div>
        <button disabled={!hasNext} onClick={() => setPage((p) => p + 1)} className="btn btn-outline">Next →</button>
      </div>
    </div>
  );
}
