"use client";

import { useEffect, useState } from "react";
import api from "../lib/api";
import { ColdChainTag } from "./Badges";

export default function PublicStock() {
  const [items, setItems] = useState(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    api
      .get("/public/stock/")
      .then((res) => setItems(res.data))
      .catch(() => setFailed(true));
  }, []);

  if (failed) return <p className="text-ink/70">The stock list could not be loaded. Is the server running?</p>;
  if (!items) return <p className="text-ink/70">Loading...</p>;
  if (items.length === 0) return <p className="text-ink/70">No stock has been added yet.</p>;

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left">
        <thead>
          <tr className="border-b border-line text-sm text-ink/70">
            <th className="py-2 pr-4 font-semibold">Name</th>
            <th className="py-2 pr-4 font-semibold">Type</th>
            <th className="py-2 text-right font-semibold">Available</th>
          </tr>
        </thead>
        <tbody>
          {items.map((m) => (
            <tr key={m.id} className="border-b border-line last:border-0">
              <td className="py-2 pr-4 font-semibold">
                {m.name} {m.is_cold_chain && <ColdChainTag />}
              </td>
              <td className="py-2 pr-4 text-ink/80">{m.category === "VACCINE" ? "Vaccine" : "Medicine"}</td>
              <td className="py-2 text-right">
                <span className="font-extrabold">{m.available_quantity}</span>{" "}
                <span className="text-ink/70">{m.unit}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}