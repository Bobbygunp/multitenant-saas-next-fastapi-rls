"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/app/lib/api";
import { getActiveTenantId, setActiveTenantId } from "@/app/lib/tenant";

type Org = { id: number; name: string; role?: string };

function OrgSwitcher() {
    const [orgs, setOrgs] = useState<Org[]>([]);
    const [active, setActive] = useState<string>("");

    useEffect(() => {
        setActive(getActiveTenantId() ?? "");
        (async () => {
            const data = await apiFetch("/tenants");
            setOrgs(data);
        })().catch((e) => console.error(e));
    }, []);

    function onChange(e: React.ChangeEvent<HTMLSelectElement>) {
        const id = e.target.value;
        setActive(id);
        setActiveTenantId(id);
        //Refresh here so pages that load data refetch with new tenant header
        window.location.href = "/dashboard";
    }

    return (
        <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
            <span>Org:</span>
            <select value={active} onChange={onChange}>
                <option value="" disabled>
                    Select an org...
                </option>
                {orgs.map((o) => (
                    <option key={o.id} value={String(o.id)}>
                        {o.name}
                    </option>
                ))}
            </select>
            <a href="/orgs/new" style={{ marginLeft: 10 }}>
                + Create
            </a>
        </div>
    );
}

export default OrgSwitcher;