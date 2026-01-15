"use client";

import { usePathname } from "next/navigation";

export default function HeaderNav() {
  const pathname = usePathname();
  const hideOn = new Set(["/login", "/register"]);
  if (hideOn.has(pathname || "")) {
    return null;
  }

  return (
    <header style={{ borderBottom: "1px solid var(--border)" }}>
      <div className="container" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", paddingTop: 12, paddingBottom: 12 }}>
        <a href="/dashboard" style={{ fontWeight: 700 }}>SaaS Demo</a>
        <nav style={{ display: "flex", gap: 16, alignItems: "center" }}>
          <a href="/dashboard">Dashboard</a>
          <a href="/projects">Projects</a>
          <a href="/orgs">Orgs</a>
          <a href="/audit">Audit</a>
        </nav>
      </div>
    </header>
  );
}

