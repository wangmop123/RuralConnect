"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import api from "../../../lib/api";
import { getUser, errorText } from "../../../lib/auth";
import { ColdChainTag } from "../../../components/Badges";

const emptyForm = {
  name: "",
  category: "MEDICINE",
  is_cold_chain: false,
  unit: "units",
  batch_no: "",
  quantity: "",
  expiry_date: "",
};

// Red = expired or less than 6 months left
function batchStatus(b) {
  if (b.days_left < 0) return { text: "Expired", red: true };
  if (b.is_near_expiry) return { text: "Near expiry, blocked from dispatch", red: true };
  return { text: "Ready to dispatch", red: false };
}

export default function AdminStockPage() {
  const router = useRouter();
  const [batches, setBatches] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  function loadBatches() {
    api
      .get("/admin/stock/")
      .then((res) => setBatches(res.data))
      .catch((err) => setError(errorText(err)));
  }

  useEffect(() => {
    // Role guard
    const user = getUser();
    if (!user || user.role !== "ADMIN") {
      router.push("/login");
      return;
    }
    loadBatches();
  }, [router]);

  function handleChange(e) {
    const { name, type, checked, value } = e.target;
    setForm({ ...form, [name]: type === "checkbox" ? checked : value });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      await api.post("/admin/stock/", { ...form, quantity: parseInt(form.quantity) });
      setForm(emptyForm);
      loadBatches();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setSaving(false);
    }
  }

  // Existing medicine names, for suggestions in the name box
  const names = batches ? [...new Set(batches.map((b) => b.medicine_name))] : [];

  return (
    <div className="space-y-8">
      <h1 className="text-3xl font-extrabold">District stock</h1>

      {/* ---------- Add batch form ---------- */}
      <section className="rounded-xl border border-line bg-white p-6">
        <h2 className="mb-4 text-xl font-extrabold">Add a batch</h2>

        {error && (
          <p role="alert" className="mb-4 rounded-md border border-signal bg-signal/10 px-3 py-2 text-sm text-signal">
            {error}
          </p>
        )}

        <form onSubmit={handleSubmit} className="grid gap-4 md:grid-cols-3">
          <label className="block">
            <span className="label">Medicine or vaccine name</span>
            <input className="field" name="name" list="medicine-names" value={form.name} onChange={handleChange} required />
            <datalist id="medicine-names">
              {names.map((n) => <option key={n} value={n} />)}
            </datalist>
          </label>

          <label className="block">
            <span className="label">Category</span>
            <select className="field" name="category" value={form.category} onChange={handleChange}>
              <option value="MEDICINE">Medicine</option>
              <option value="VACCINE">Vaccine</option>
            </select>
          </label>

          <label className="block">
            <span className="label">Unit</span>
            <input className="field" name="unit" placeholder="vials, tablets..." value={form.unit} onChange={handleChange} required />
          </label>

          <label className="block">
            <span className="label">Batch number</span>
            <input className="field" name="batch_no" value={form.batch_no} onChange={handleChange} required />
          </label>

          <label className="block">
            <span className="label">Quantity</span>
            <input className="field" type="number" min="1" name="quantity" value={form.quantity} onChange={handleChange} required />
          </label>

          <label className="block">
            <span className="label">Expiry date</span>
            <input className="field" type="date" name="expiry_date" value={form.expiry_date} onChange={handleChange} required />
          </label>

          <label className="flex items-center gap-2 md:col-span-2">
            <input type="checkbox" name="is_cold_chain" checked={form.is_cold_chain} onChange={handleChange} className="h-4 w-4" />
            <span>Needs cold chain (2 to 8 °C)</span>
          </label>

          <div className="md:text-right">
            <button disabled={saving} className="btn-primary">
              {saving ? "Saving..." : "Add batch"}
            </button>
          </div>
        </form>
        <p className="mt-3 text-sm text-ink/70">
          If the medicine already exists, its category and cold-chain setting stay the same.
        </p>
      </section>

      {/* ---------- Batch list ---------- */}
      <section>
        <h2 className="mb-3 text-xl font-extrabold">All batches (earliest expiry first)</h2>
        {!batches ? (
          <p className="text-ink/70">Loading...</p>
        ) : (
          <div className="overflow-x-auto rounded-lg border border-line bg-white">
            <table className="w-full text-left">
              <thead>
                <tr className="border-b border-line text-sm text-ink/70">
                  <th className="px-4 py-2 font-semibold">Medicine</th>
                  <th className="px-4 py-2 font-semibold">Batch</th>
                  <th className="px-4 py-2 text-right font-semibold">Quantity</th>
                  <th className="px-4 py-2 font-semibold">Expiry</th>
                  <th className="px-4 py-2 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody>
                {batches.map((b) => {
                  const s = batchStatus(b);
                  return (
                    <tr key={b.id} className={`border-b border-line last:border-0 ${s.red ? "bg-signal/5" : ""}`}>
                      <td className="px-4 py-2 font-semibold">
                        {b.medicine_name} {b.is_cold_chain && <ColdChainTag />}
                      </td>
                      <td className="px-4 py-2">{b.batch_no}</td>
                      <td className="px-4 py-2 text-right">{b.quantity} {b.unit}</td>
                      <td className="px-4 py-2">
                        {b.expiry_date}
                        <span className="block text-xs text-ink/70">
                          {b.days_left < 0 ? "expired" : `${b.days_left} days left`}
                        </span>
                      </td>
                      <td className={`px-4 py-2 font-semibold ${s.red ? "text-signal" : "text-hill"}`}>
                        {s.text}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}