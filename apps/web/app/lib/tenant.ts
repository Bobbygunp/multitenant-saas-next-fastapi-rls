const KEY = "active_tenant_id";

export function getActiveTenantId(): string | null {
    if(typeof window === "undefined") return null;
    return localStorage.getItem(KEY);
}

export function setActiveTenantId(id: string) {
    localStorage.setItem(KEY, id);
}