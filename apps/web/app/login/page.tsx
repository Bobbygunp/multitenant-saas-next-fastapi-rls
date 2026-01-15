"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

function LoginPage() {
    const router = useRouter();
    const [email, setEmail] = useState("test@example.com");
    const [password, setPassword] = useState("Test1234!");
    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(false);

    async function onSubmit(e: React.FormEvent) {
        e.preventDefault();
        setError(null);
        setLoading(true);

        try {
            const res = await fetch("http://localhost:8000/auth/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                credentials: "include",
                body: JSON.stringify({
                    email,
                    password,
                }),
            });

            const data = await res.json();

            if (!res.ok) {
                // 1. Check if it's a FastAPI validation error (usually an array in 'detail')
                if (Array.isArray(data?.detail)) {
                    setError(data.detail[0].msg); // Extract the first error message string
                } 
                // 2. Check if it's a custom HTTPException (usually a string in 'detail')
                else if (typeof data?.detail === "string") {
                    setError(data.detail);
                } 
                // 3. Fallback
                else {
                    setError("An unexpected error occurred.");
                }
                return;
            }

            // Cookie is httpOnly and already set by the API; no localStorage needed
            router.push("/dashboard");
        } catch(err) {
            setError("Network error. Are you sure the API is running on port 8000?");
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="container" style={{maxWidth: 520}}>
            <h1 className="page-title">Login</h1>

            <form onSubmit={onSubmit}>
                <label>Email</label>
                <input
                    className="input"
                    style={{ marginTop: 6, marginBottom: 12 }}
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                />

                <label>Password</label>
                <input
                    className="input"
                    style={{ marginTop: 6, marginBottom: 12 }}
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                />

                {error && (
                    <div className="help-text" style={{ color: "crimson", marginBottom: 12 }}>{error}</div>
                )}

                <button
                    disabled={loading}
                    className="btn btn-primary"
                    style={{ width: "100%" }}
                >
                    {loading ? "Logging in..." : "Login"}
                </button>
            </form>

            <p className="help-text" style={{ marginTop: 12}}>
                Don't have an account? <a href="/register">Register</a>
            </p>
        </div>
    )
}

export default LoginPage;
