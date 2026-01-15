import { getActiveTenantId } from "./tenant";

const API_BASE = "http://localhost:8000";

export async function apiFetch(path: string, options: RequestInit = {}) {
  const tenantId = getActiveTenantId();

  const headers = new Headers(options.headers || {});
  headers.set("Content-Type", "application/json");

  if (tenantId) headers.set("X-Tenant-ID", tenantId);

  // Normalize to avoid accidental redirect (which can confuse CORS)
  const normalizedPath = path.includes("?")
    ? path // don't touch urls with query strings
    : (path.endsWith("/") ? path : `${path}`);

  const res = await fetch(`${API_BASE}${normalizedPath}`, {
    ...options,
    headers,
    credentials: "include", // send httpOnly cookie if present
  });

  const data = await res.json().catch(() => null);

  if (!res.ok) {
    const msg = (data && (data.detail || data.message)) || `Request failed (${res.status})`;
    const err = new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
    // Attach status for callers to branch on auth errors
    // @ts-ignore
    err.status = res.status;
    throw err;
  }

  return data;
}
