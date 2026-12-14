"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import api from "../../../lib/api";
import { getUser, logout } from "../../../lib/auth";

// The real order of a request's life
const stages = [
  { key: "PENDING", label: "Pending" },
  { key: "APPROVED", label: "Approved" },
  { key: "DISPATCHED", label: "Dispatched" },
  { key: "DELIVERED", label: "Delivered" },
];

export default function HealthPostDashboard() {
  const router = useRouter();
  const [data, setData] = useState(null);

  useEffect(() => {
    // Role guard: only HEALTHPOST can see this page
    const user = getUser();
    if (!user || user.role !== "HEALTHPOST") {
      router.push("/login");
      return;
    }
    api
      .get("/healthpost/dashboard/")
      .then((res) => setData(res.data))
      .catch(() => {
        logout();
        router.push("/login");
      });
  }, [router]);

  if (!data) return <p className="text-ink/70">Loading...</p>;

  const counts = data.request_counts;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold">{data.name}</h1>
        <p className="text-ink/70">Health post code: {data.code}</p>
      </div>

      <section>
        <h2 className="mb-3 text-xl font-extrabold">Where your requests are</h2>
        <ol className="grid grid-cols-2 gap-4 md:grid-cols-4">
          {stages.map((s) => (
            <li
              key={s.key}
              className={`rounded-b-lg border-t-4 bg-white p-4 ${
                counts[s.key] > 0 ? "border-hill" : "border-line"
              }`}
            >
              <p className="text-4xl font-extrabold">{counts[s.key]}</p>
              <p className="text-ink/80">{s.label}</p>
            </li>
          ))}
        </ol>
        {counts.REJECTED > 0 && (
          <p className="mt-3 text-sm text-signal">
            {counts.REJECTED} request(s) were rejected by the district officer.
          </p>
        )}
      </section>
    </div>
  );
}