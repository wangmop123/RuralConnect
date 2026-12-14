"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import api from "../../../lib/api";
import { getUser, logout } from "../../../lib/auth";

export default function AdminDashboard() {
  const router = useRouter();
  const [stats, setStats] = useState(null);

  useEffect(() => {
    // Role guard: only ADMIN can see this page
    const user = getUser();
    if (!user || user.role !== "ADMIN") {
      router.push("/login");
      return;
    }
    api
      .get("/admin/dashboard/")
      .then((res) => setStats(res.data))
      .catch(() => {
        logout();
        router.push("/login");
      });
  }, [router]);

  if (!stats) return <p className="text-ink/70">Loading...</p>;

  // Things the officer must act on (red = expiry problem)
  const attention = [
    { label: "Requests waiting for approval", value: stats.pending_requests, red: false },
    { label: "Batches near expiry (blocked from dispatch)", value: stats.near_expiry_batches, red: true },
  ];

  const overview = [
    ["Health posts", stats.total_health_posts],
    ["Approved requests, ready for a route", stats.approved_requests],
    ["Stock batches", stats.total_batches],
  ];

  return (
    <div className="space-y-8">
      <h1 className="text-3xl font-extrabold">District dashboard</h1>

      <section>
        <h2 className="mb-3 text-xl font-extrabold">Needs your attention</h2>
        <div className="grid gap-4 md:grid-cols-2">
          {attention.map((a) => {
            const active = a.value > 0;
            return (
              <div
                key={a.label}
                className={`rounded-lg border bg-white p-5 ${
                  active ? (a.red ? "border-signal" : "border-hill") : "border-line"
                }`}
              >
                <p className={`text-5xl font-extrabold ${active && a.red ? "text-signal" : "text-ink"}`}>
                  {a.value}
                </p>
                <p className="mt-1 text-ink/80">{a.label}</p>
              </div>
            );
          })}
        </div>
      </section>

      <section>
        <h2 className="mb-3 text-xl font-extrabold">Overview</h2>
        <dl className="divide-y divide-line rounded-lg border border-line bg-white">
          {overview.map(([label, value]) => (
            <div key={label} className="flex items-center justify-between px-5 py-3">
              <dt>{label}</dt>
              <dd className="text-xl font-extrabold">{value}</dd>
            </div>
          ))}
        </dl>
      </section>
    </div>
  );
}