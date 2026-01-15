"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/app/lib/api";
import { setActiveTenantId } from "@/app/lib/tenant";

function CreateOrgPage() {
    const router = useRouter();
    const [name, setName] = useState("");
    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(false);

    async function onSubmit(e: React.FormEvent) {
        e.preventDefault();
        setError(null);
        setLoading(true);

        try {
            const created = await apiFetch("/tenants", {
                method: "POST",
                body: JSON.stringify({ name }),
            });

            // Expecting created.id back
            setActiveTenantId(String(created.id));
            router.push("/dashboard");
        } catch (err: any) {
            setError(err.message || "Failed to create org");
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="container" style={{ maxWidth: 520 }}>
            <h1 className="page-title">Create Org</h1>

            <form onSubmit={onSubmit}>
                <label>Org name</label>
                <input
                    className="input"
                    style={{ marginTop: 6, marginBottom: 12 }}
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="e.g., My Startup"
                />

                {error && <div className="help-text" style={{ color: "crimson", marginBottom: 12}}>{error}</div>}

                <button disabled={loading} className="btn btn-primary" style={{width: "100%"}}>
                    {loading ? "Creating..." : "Create Org"}
                </button>
            </form>
        </div>
    );
}

export default CreateOrgPage;
