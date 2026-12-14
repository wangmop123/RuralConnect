"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import api from "../../lib/api";
import AuthShell from "../../components/AuthShell";
import { errorText } from "../../lib/auth";

// One input with a label (keeps the form short)
function Field({ label, ...props }) {
  return (
    <label className="block">
      <span className="label">{label}</span>
      <input className="field" {...props} />
    </label>
  );
}

export default function RegisterPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    health_post_name: "",
    address: "",
    contact: "",
    latitude: "",
    longitude: "",
    username: "",
    password: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  // Fill latitude/longitude from the device location
  function fillLocation() {
    if (!navigator.geolocation) {
      setError("This browser cannot give your location. Please type it.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) =>
        setForm({
          ...form,
          latitude: pos.coords.latitude.toFixed(6),
          longitude: pos.coords.longitude.toFixed(6),
        }),
      () => setError("Could not get your location. Please type it.")
    );
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await api.post("/auth/register/", {
        ...form,
        latitude: parseFloat(form.latitude),
        longitude: parseFloat(form.longitude),
      });
      alert("Registered. Please log in.");
      router.push("/login");
    } catch (err) {
      setError(errorText(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthShell title="Register your health post" intro="Register once. Then you can request medicines and track every delivery.">
      {error && (
        <p role="alert" className="mb-4 rounded-md border border-signal bg-signal/10 px-3 py-2 text-sm text-signal">
          {error}
        </p>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <h2 className="font-extrabold text-hill">Health post</h2>
        <Field label="Health post name" name="health_post_name" value={form.health_post_name} onChange={handleChange} required />
        <Field label="Address" name="address" placeholder="Ward, municipality" value={form.address} onChange={handleChange} />
        <Field label="Contact number" name="contact" value={form.contact} onChange={handleChange} required />

        <div className="grid grid-cols-2 gap-3">
          <Field label="Latitude" name="latitude" placeholder="27.8333" value={form.latitude} onChange={handleChange} required />
          <Field label="Longitude" name="longitude" placeholder="85.5667" value={form.longitude} onChange={handleChange} required />
        </div>
        <button type="button" onClick={fillLocation} className="btn-ghost">
          Use my current location
        </button>

        <h2 className="pt-2 font-extrabold text-hill">Your account</h2>
        <Field label="Username" name="username" value={form.username} onChange={handleChange} required />
        <Field label="Password (at least 6 characters)" type="password" name="password" value={form.password} onChange={handleChange} required />

        <button disabled={loading} className="btn-primary w-full">
          {loading ? "Registering..." : "Register"}
        </button>
      </form>

      <p className="mt-5 text-sm">
        Already registered?{" "}
        <Link href="/login" className="font-semibold text-hill underline">Log in</Link>
      </p>
    </AuthShell>
  );
}