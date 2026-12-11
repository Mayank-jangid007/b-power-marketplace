// Login + Register (customer ya vendor)
"use client";
import { useState } from "react";
import { api } from "../../lib/api";

export default function Login() {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "", role: "customer", shop_name: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      const data = await api(`/api/auth/${mode}`, { method: "POST", body: JSON.stringify(form) });
      localStorage.setItem("token", data.token);
      localStorage.setItem("user", JSON.stringify(data.user));
      window.location.href = data.user.role === "vendor" ? "/vendor"
        : data.user.role === "admin" ? "/admin" : "/marketplace";
    } catch (err) { setError(err.message); setBusy(false); }
  }
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  return (
    <div className="max-w-md mx-auto bg-white rounded shadow p-6">
      <h1 className="text-xl font-bold mb-4">{mode === "login" ? "Login" : "Register"}</h1>
      <form onSubmit={submit} className="space-y-3">
        {mode === "register" && <input required placeholder="Full name" onChange={set("name")} className="border rounded w-full px-3 py-2" />}
        <input required type="email" placeholder="Email" onChange={set("email")} className="border rounded w-full px-3 py-2" />
        <input required type="password" placeholder="Password" onChange={set("password")} className="border rounded w-full px-3 py-2" />
        {mode === "register" && (<>
          <select onChange={set("role")} className="border rounded w-full px-3 py-2">
            <option value="customer">Customer</option>
            <option value="vendor">Vendor / Seller</option>
          </select>
          {form.role === "vendor" && <input placeholder="Shop name" onChange={set("shop_name")} className="border rounded w-full px-3 py-2" />}
        </>)}
        {error && <p className="text-red-600">{error}</p>}
        <button disabled={busy} className="bg-emerald-600 text-white w-full py-2 rounded disabled:bg-gray-400">
          {busy ? "Please wait…" : mode === "login" ? "Login" : "Register"}
        </button>
      </form>
      <button onClick={() => setMode(mode === "login" ? "register" : "login")} className="mt-3 text-emerald-700 underline">
        {mode === "login" ? "New here? Create an account" : "Already have an account? Log in"}
      </button>
      <div className="mt-4 text-sm bg-gray-50 rounded p-3">
        <p className="font-medium">Demo accounts:</p>
        <p>admin@demo.com / admin123</p>
        <p>vendor1@demo.com / vendor123</p>
        <p>customer@demo.com / customer123</p>
      </div>
    </div>
  );
}
