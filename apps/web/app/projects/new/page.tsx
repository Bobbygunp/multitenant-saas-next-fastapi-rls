"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/app/lib/api";
import { getToken } from "@/app/lib/auth";
import { getActiveTenantId } from "@/app/lib/tenant";

export default function CreateProjectPage() {
  const router = useRouter();

  const [name, setName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    const trimmed = name.trim();
    if (!trimmed) {
      setError("Project name cannot be empty");
      return;
    }

    // Must be logged in
    const token = getToken();
    if (!token) {
      router.push("/login");
      return;
    }

    // Must have tenant selected
    const tid = getActiveTenantId();
    if (!tid) {
      router.push("/orgs");
      return;
    }

    setLoading(true);
    try {
      await apiFetch("/projects", {
        method: "POST",
        body: JSON.stringify({ name: trimmed }),
      });

      // After create, go back to list
      router.push("/projects");
    } catch (err: any) {
      setError(err.message || "Failed to create project");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container" style={{ maxWidth: 520 }}>
      <h1 className="page-title">Create Project</h1>

      <form onSubmit={onSubmit}>
        <label>Project name</label>
        <input
          className="input"
          style={{ marginTop: 6, marginBottom: 12 }}
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
          placeholder="e.g., Mobile App"
        />

        {error && <div className="help-text" style={{ color: "crimson", marginBottom: 12 }}>{error}</div>}

        <button
          disabled={loading || !name.trim()}
          className="btn btn-primary"
          style={{ width: "100%" }}
        >
          {loading ? "Creating..." : "Create Project"}
        </button>
      </form>

      <div style={{ marginTop: 14 }}>
        <button
          onClick={() => router.push("/projects")}
          className="btn btn-outline"
        >
          Back to Projects
        </button>
      </div>
    </div>
  );
}
