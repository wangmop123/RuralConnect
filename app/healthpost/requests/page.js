"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import api from "../../../lib/api";
import { getUser, errorText } from "../../../lib/auth";
import { StatusBadge, UrgencyTag, ColdChainTag } from "../../../components/Badges";

export default function HealthPostRequestsPage() {
  const router = useRouter();
  const [medicines, setMedicines] = useState([]);
  const [requests, setRequests] = useState(null);
  const [form, setForm] = useState({ medicine: "", quantity: "", urgency: "NORMAL" });
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  function loadRequests() {
    api
      .get("/healthpost/requests/")
      .then((res) => setRequests(res.data))
      .catch((err) => setError(errorText(err)));
  }

  useEffect(() => {
    const user = getUser();
    if (!user || user.role !== "HEALTHPOST") {
      router.push("/login");
      return;
    }
    api.get("/public/stock/").then((res) => setMedicines(res.data));
    loadRequests();
  }, [router]);

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      await api.post("/healthpost/requests/", {
        medicine: Number(form.medicine),
        quantity: parseInt(form.quantity),
        urgency: form.urgency,
      });
      setForm({ medicine: "", quantity: "", urgency: "NORMAL" });
      loadRequests();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-8">
      <h1 className="text-3xl font-extrabold">My requests</h1>

      {/* ---------- New request ---------- */}
      <section className="rounded-xl border border-line bg-white p-6">
        <h2 className="mb-4 text-xl font-extrabold">Request medicine or vaccine</h2>

        {error && (
          <p role="alert" className="mb-4 rounded-md border border-signal bg-signal/10 px-3 py-2 text-sm text-signal">
            {error}
          </p>
        )}

        <form onSubmit={handleSubmit} className="grid gap-4 md:grid-cols-3">
          <label className="block md:col-span-2">
            <span className="label">Medicine or vaccine</span>
            <select className="field" name="medicine" value={form.medicine} onChange={handleChange} required>
              <option value="">Choose one</option>
              {medicines.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name} ({m.available_quantity} {m.unit} available)
                </option>
              ))}
            </select>
          </label>

          <label className="block">
            <span className="label">Quantity</span>
            <input className="field" type="number" min="1" name="quantity" value={form.quantity} onChange={handleChange} required />
          </label>

          <fieldset className="md:col-span-2">
            <legend className="label">Urgency</legend>
            <div className="flex gap-6">
              <label className="flex items-center gap-2">
                <input type="radio" name="urgency" value="NORMAL" checked={form.urgency === "NORMAL"} onChange={handleChange} />
                Normal
              </label>
              <label className="flex items-center gap-2 font-semibold text-signal">
                <input type="radio" name="urgency" value="EMERGENCY" checked={form.urgency === "EMERGENCY"} onChange={handleChange} />
                Emergency
              </label>
            </div>
          </fieldset>

          <div className="md:text-right">
            <button disabled={saving} className="btn-primary">
              {saving ? "Sending..." : "Send request"}
            </button>
          </div>
        </form>
      </section>

      {/* ---------- My request list ---------- */}
      <section>
        <h2 className="mb-3 text-xl font-extrabold">Request history</h2>
        {!requests ? (
          <p className="text-ink/70">Loading...</p>
        ) : requests.length === 0 ? (
          <p className="text-ink/70">You have not sent any request yet. Use the form above.</p>
        ) : (
          <ul className="space-y-3">
            {requests.map((r) => (
              <li key={r.id} className="flex flex-wrap items-start justify-between gap-3 rounded-lg border border-line bg-white p-4">
                <div>
                  <p className="font-extrabold">
                    {r.medicine_name} × {r.quantity} {r.unit} {r.is_cold_chain && <ColdChainTag />}
                  </p>
                  <p className="mt-1 text-sm">
                    <UrgencyTag urgency={r.urgency} />{" "}
                    <span className="text-ink/60">· {new Date(r.created_at).toLocaleDateString()}</span>
                  </p>
                  {r.admin_remark && <p className="mt-1 text-sm text-ink/70">Officer's remark: {r.admin_remark}</p>}
                </div>
                <StatusBadge status={r.status} />
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}