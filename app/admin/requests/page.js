"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import api from "../../../lib/api";
import { getUser, errorText } from "../../../lib/auth";
import { StatusBadge, UrgencyTag, ColdChainTag } from "../../../components/Badges";

const filters = ["PENDING", "APPROVED", "DISPATCHED", "DELIVERED", "REJECTED", "ALL"];

export default function AdminRequestsPage() {
  const router = useRouter();
  const [requests, setRequests] = useState(null);
  const [filter, setFilter] = useState("PENDING");
  const [error, setError] = useState("");

  function loadRequests() {
    api
      .get("/admin/requests/")
      .then((res) => setRequests(res.data))
      .catch((err) => setError(errorText(err)));
  }

  useEffect(() => {
    const user = getUser();
    if (!user || user.role !== "ADMIN") {
      router.push("/login");
      return;
    }
    loadRequests();
  }, [router]);

  async function decide(id, action) {
    setError("");
    let remark = "";
    if (action === "reject") {
      remark = window.prompt("Reason for rejection (optional)");
      if (remark === null) return; // admin pressed Cancel
    }
    try {
      await api.post(`/admin/requests/${id}/decision/`, { action, remark });
      loadRequests();
    } catch (err) {
      setError(errorText(err));
    }
  }

  // Show Emergency requests first (list is already newest first)
  const visible = (requests || [])
    .filter((r) => filter === "ALL" || r.status === filter)
    .sort((a, b) => (a.urgency === b.urgency ? 0 : a.urgency === "EMERGENCY" ? -1 : 1));

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-extrabold">Requests from health posts</h1>

      <div className="flex flex-wrap gap-2">
        {filters.map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`rounded-md border px-3 py-1.5 text-sm font-semibold ${
              filter === f ? "border-hill bg-hill text-white" : "border-line bg-white text-ink"
            }`}
          >
            {f === "ALL" ? "All" : f.charAt(0) + f.slice(1).toLowerCase()}
          </button>
        ))}
      </div>

      {error && (
        <p role="alert" className="rounded-md border border-signal bg-signal/10 px-3 py-2 text-sm text-signal">
          {error}
        </p>
      )}

      {!requests ? (
        <p className="text-ink/70">Loading...</p>
      ) : visible.length === 0 ? (
        <p className="text-ink/70">No requests in this list.</p>
      ) : (
        <ul className="space-y-3">
          {visible.map((r) => (
            <li
              key={r.id}
              className={`rounded-lg border bg-white p-4 ${
                r.urgency === "EMERGENCY" && r.status === "PENDING" ? "border-signal" : "border-line"
              }`}
            >
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <p className="text-lg font-extrabold">{r.health_post_name}</p>
                  <p>
                    {r.medicine_name} <span className="font-extrabold">× {r.quantity}</span> {r.unit}{" "}
                    {r.is_cold_chain && <ColdChainTag />}
                  </p>
                  <p className="mt-1 text-sm">
                    <UrgencyTag urgency={r.urgency} />{" "}
                    <span className="text-ink/60">· {new Date(r.created_at).toLocaleDateString()}</span>
                  </p>
                  {r.admin_remark && <p className="mt-1 text-sm text-ink/70">Remark: {r.admin_remark}</p>}
                </div>

                <div className="flex flex-col items-end gap-2">
                  <StatusBadge status={r.status} />
                  {r.status === "PENDING" && (
                    <div className="flex gap-2">
                      <button onClick={() => decide(r.id, "approve")} className="btn-primary">Approve</button>
                      <button onClick={() => decide(r.id, "reject")} className="btn-ghost">Reject</button>
                    </div>
                  )}
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}