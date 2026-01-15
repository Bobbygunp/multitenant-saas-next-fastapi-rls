"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

export default function RegisterPage() {
  const router = useRouter();
  const [email, setEmail] = useState("newuser@example.com");
  const [password, setPassword] = useState("Test1234!");
  const [confirmPassword, setConfirmPassword] = useState("Test1234!")

  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    if(password !== confirmPassword) {
        setError("The passwords are just not the same :(");
        return;
    }

    setLoading(true);

    try {
      const res = await fetch("http://localhost:8000/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" }, 
        body: JSON.stringify({ email, password }),
      });

      const data = await res.json();

      if (!res.ok) {
        // FastAPI sometimes returns detail as string, sometimes as array of objects
        const detail = data?.detail;

        if (Array.isArray(detail)) {
          setError(detail.map((e: any) => e?.msg ?? "Invalid input").join(", "));
        } else {
          setError(detail ?? "Register failed");
        }
        return;
      }

      // After successful register, go to login (cookie-less until login)
      router.push("/login");
    } catch (err) {
      setError("Network error. Is the API running on :8000?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container" style={{ maxWidth: 520 }}>
      <h1 className="page-title">Register</h1>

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
          type="password"
          className="input"
          style={{ marginTop: 6, marginBottom: 12 }}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <label>Confirm Password</label>
        <input
            className="input"
            style={{ marginTop: 6, marginBottom: 12 }}
            type="password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            autoComplete="new-password"
        />

        {error && (
          <div className="help-text" style={{ color: "crimson", marginBottom: 12 }}>{error}</div>
        )}

        <button
          disabled={loading}
          className="btn btn-primary"
          style={{ width: "100%" }}
        >
          {loading ? "Creating account..." : "Register"}
        </button>
      </form>

      <p className="help-text" style={{ marginTop: 12 }}>
        Already have an account? <a href="/login">Login</a>
      </p>
    </div>
  );
}
