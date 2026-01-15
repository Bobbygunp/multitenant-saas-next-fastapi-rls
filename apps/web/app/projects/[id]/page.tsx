"use client";

import { useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { apiFetch } from "@/app/lib/api";
import { getToken } from "@/app/lib/auth";
import { getActiveTenantId } from "@/app/lib/tenant";

type Task = {
  id: number;
  tenant_id: number;
  project_id: number;
  title: string;
  status: "todo" | "in_progress" | "done";
  created_by: number;
};

const STATUSES: Array<Task["status"]> = ["todo", "in_progress", "done"];

type Note = {
  id: number;
  tenant_id: number;
  project_id: number;
  task_id?: number | null;
  body: string;
  created_by: number;
};

export default function ProjectTasksPage() {
  const router = useRouter();
  const params = useParams();
  const projectId = useMemo(() => {
    const id = params?.id;
    if (!id) return null;
    const n = Array.isArray(id) ? id[0] : id;
    const num = Number(n);
    return Number.isFinite(num) ? num : null;
  }, [params]);

  const [tasks, setTasks] = useState<Task[]>([]);
  const [statusFilter, setStatusFilter] = useState<"all" | Task["status"]>("all");
  const [limit, setLimit] = useState(10);
  const [page, setPage] = useState(0);
  const [hasNext, setHasNext] = useState(false);
  const [total, setTotal] = useState(0);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Load guard: must be logged in and have active tenant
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

  async function loadTasks() {
    if (!projectId) return;
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      params.set("project_id", String(projectId));
      params.set("limit", String(limit));
      params.set("offset", String(page * limit));
      if (statusFilter !== "all") params.set("status", statusFilter);

      const data: { items: Task[]; total: number } = await apiFetch(`/tasks?${params.toString()}`, {
        method: "GET",
      });

      const items = Array.isArray((data as any).items) ? data.items : [];
      setTasks(items);
      setTotal(typeof data.total === "number" ? data.total : items.length);
      setHasNext((page + 1) * limit < (typeof data.total === "number" ? data.total : items.length));
    } catch (err: any) {
      setError(err.message || "Failed to load tasks");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTasks();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId, statusFilter, limit, page]);

  async function createTask(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!projectId) return;
    const form = e.currentTarget;
    const formData = new FormData(form);
    const title = String(formData.get("title") || "").trim();
    if (!title) return;
    try {
      await apiFetch("/tasks", {
        method: "POST",
        body: JSON.stringify({ project_id: projectId, title }),
      });
      form.reset();
      // Reload first page on create
      setPage(0);
      await loadTasks();
    } catch (err) {
      alert((err as any)?.message || "Failed to create task");
    }
  }

  async function updateStatus(taskId: number, status: Task["status"]) {
    try {
      await apiFetch(`/tasks/${taskId}`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      });
      await loadTasks();
    } catch (err) {
      alert((err as any)?.message || "Failed to update status");
    }
  }

  return (
    <div className="container">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
        <h1 className="page-title" style={{ marginBottom: 12 }}>Project #{projectId} Tasks</h1>
        <div style={{ display: "flex", gap: 8 }}>
          <button onClick={() => router.push("/projects")} className="btn btn-outline">
            Back to Projects
          </button>
          <button onClick={() => router.push("/dashboard")} className="btn btn-outline">
            Dashboard
          </button>
        </div>
      </div>

      {/* Create Task */}
      <form onSubmit={createTask} style={{ display: "flex", gap: 8, margin: "10px 0 18px" }}>
        <input
          name="title"
          placeholder="Task title..."
          className="input"
        />
        <button className="btn btn-primary">+ Add</button>
      </form>

      {/* Filters */}
      <div className="toolbar" style={{ marginBottom: 12 }}>
        <div>
          <label style={{ marginRight: 8 }}>Status:</label>
          <select
            value={statusFilter}
            onChange={(e) => {
              setPage(0);
              setStatusFilter(e.target.value as any);
            }}
            className="select"
            style={{ width: 180 }}
          >
            <option value="all">All</option>
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label style={{ marginRight: 8 }}>Per page:</label>
          <select
            value={limit}
            onChange={(e) => {
              setPage(0);
              setLimit(Number(e.target.value));
            }}
            className="select"
            style={{ width: 140 }}
          >
            {[5, 10, 20, 50].map((n) => (
              <option key={n} value={n}>
                {n}
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading && <div>Loading tasks...</div>}
      {error && <div className="help-text" style={{ color: "crimson", marginBottom: 12 }}>{error}</div>}

      {!loading && !error && tasks.length === 0 && (
        <div className="card"><div className="card-body">
          <p style={{ margin: 0 }}>No tasks found.</p>
        </div></div>
      )}

      {!loading && !error && tasks.length > 0 && (
        <div className="card" style={{ overflow: "hidden" }}>
          {tasks.map((t) => (
            <div
              key={t.id}
              className="list-item"
              style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}
            >
              <div>
                <div style={{ fontWeight: 600 }}>{t.title}</div>
                <div className="help-text" style={{ marginTop: 2 }}>
                  ID: {t.id} • Status: {t.status} • Project: {t.project_id}
                </div>
              </div>

              <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                <select
                  value={t.status}
                  onChange={(e) => updateStatus(t.id, e.target.value as Task["status"])}
                  className="select"
                  style={{ width: 180 }}
                >
                  {STATUSES.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      <div style={{ marginTop: 16, display: "flex", gap: 10, alignItems: "center" }}>
        <button
          disabled={page === 0}
          onClick={() => setPage((p) => Math.max(0, p - 1))}
          className="btn btn-outline"
        >
          ← Prev
        </button>
        <div className="help-text">Page {page + 1} • Total {total}</div>
        <button
          disabled={!hasNext}
          onClick={() => setPage((p) => p + 1)}
          className="btn btn-outline"
        >
          Next →
        </button>
      </div>

      {/* Notes (Project) */}
      <NotesSection projectId={projectId ?? 0} />
    </div>
  );
}

function NotesSection({ projectId }: { projectId: number }) {
  const [notes, setNotes] = useState<Note[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    if (!projectId) return;
    setLoading(true);
    setError(null);
    try {
      const data: { items: Note[]; total: number } = await apiFetch(`/notes?project_id=${projectId}&limit=50&offset=0`, { method: "GET" });
      const items = Array.isArray((data as any).items) ? data.items : [];
      setNotes(items);
    } catch (err: any) {
      setError(err.message || "Failed to load notes");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId]);

  async function addNote(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const formData = new FormData(form);
    const body = String(formData.get("body") || "").trim();
    if (!body) return;
    try {
      await apiFetch(`/notes`, {
        method: "POST",
        body: JSON.stringify({ project_id: projectId, body }),
      });
      form.reset();
      await load();
    } catch (err) {
      alert((err as any)?.message || "Failed to add note");
    }
  }

  return (
    <div style={{ marginTop: 32 }}>
      <h2 className="page-title" style={{ fontSize: 22, marginBottom: 8 }}>Notes</h2>
      <form onSubmit={addNote} style={{ display: "flex", gap: 8, marginBottom: 12 }}>
        <input name="body" placeholder="Write a note..." className="input" />
        <button className="btn btn-primary">Add</button>
      </form>
      {loading && <div>Loading notes...</div>}
      {error && <div className="help-text" style={{ color: "crimson", marginBottom: 12 }}>{error}</div>}
      {!loading && notes.length === 0 && (
        <div className="card"><div className="card-body">No notes yet.</div></div>
      )}
      {!loading && notes.length > 0 && (
        <div className="card" style={{ overflow: "hidden" }}>
          {notes.map((n) => (
            <div key={n.id} className="list-item">
              <div>{n.body}</div>
              <div className="help-text" style={{ marginTop: 2 }}>Note #{n.id} • Project {n.project_id}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
