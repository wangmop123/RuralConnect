"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import api from "../../lib/api";
import AuthShell from "../../components/AuthShell";
import { saveAuth, dashboardPath, errorText } from "../../lib/auth";

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/auth/login/", { username, password });
      saveAuth(res.data);                        // keep token in browser
      router.push(dashboardPath(res.data.role)); // go to the role's dashboard
    } catch (err) {
      setError(errorText(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthShell title="Log in" intro="Log in to manage requests and deliveries.">
      {error && (
        <p role="alert" className="mb-4 rounded-md border border-signal bg-signal/10 px-3 py-2 text-sm text-signal">
          {error}
        </p>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <label className="block">
          <span className="label">Username</span>
          <input className="field" value={username} onChange={(e) => setUsername(e.target.value)} required />
        </label>
        <label className="block">
          <span className="label">Password</span>
          <input className="field" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        <button disabled={loading} className="btn-primary w-full">
          {loading ? "Logging in..." : "Log in"}
        </button>
      </form>

      <p className="mt-5 text-sm">
        New health post?{" "}
        <Link href="/register" className="font-semibold text-hill underline">Register here</Link>
      </p>
    </AuthShell>
  );
}