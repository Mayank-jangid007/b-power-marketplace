// Admin: vendor approve/reject, products, categories, orders, commission
"use client";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";

export default function Admin() {
  const [vendors, setVendors] = useState([]);
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [commission, setCommission] = useState(null);
  const [catName, setCatName] = useState("");
  const [msg, setMsg] = useState("");

  async function load() {
    try {
      const [vendors, products, orders, commission] = await Promise.all([
        api("/api/admin/vendors"), api("/api/admin/products"),
        api("/api/admin/orders"), api("/api/admin/commissions")]);
      setVendors(vendors); setProducts(products);
      setOrders(orders); setCommission(commission);
    } catch (e) { setMsg(e.message + " — please log in as admin"); }
  }
  useEffect(() => { load(); }, []);

  async function act(id, action) {
    await api(`/api/admin/vendors/${id}/${action}`, { method: "PUT" });
    load();
  }
  async function removeProduct(id) {
    await api(`/api/admin/products/${id}`, { method: "DELETE" });
    load();
  }
  async function addCategory(e) {
    e.preventDefault();
    try {
      await api("/api/admin/categories", { method: "POST", body: JSON.stringify({ name: catName }) });
      setCatName(""); setMsg("Category created successfully"); load();
    } catch (err) { setMsg(err.message); }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-2">Admin Panel</h1>
      {commission && <p className="mb-4">Total platform commission: <b>₹{commission.total_commission}</b> (from {commission.entries} sales)</p>}
      {msg && <p className="text-emerald-700 mb-2">{msg}</p>}

      <h2 className="font-bold mb-2">Vendors</h2>
      {vendors.map((v) => (
        <div key={v.id} className="bg-white rounded shadow p-3 mb-2 flex justify-between items-center">
          <span>{v.shop_name} · {v.owner} ({v.email}) · {v.products} products · <b>{v.status}</b></span>
          <span className="flex gap-2">
            <button onClick={() => act(v.id, "approve")} className="bg-emerald-600 text-white px-3 py-1 rounded">Approve</button>
            <button onClick={() => act(v.id, "reject")} className="bg-red-600 text-white px-3 py-1 rounded">Reject</button>
          </span>
        </div>
      ))}

      <h2 className="font-bold mt-6 mb-2">Add Category</h2>
      <form onSubmit={addCategory} className="flex gap-2 mb-6">
        <input value={catName} onChange={(e) => setCatName(e.target.value)} placeholder="Category name" className="border rounded px-3 py-1" />
        <button className="bg-emerald-600 text-white px-4 py-1 rounded">Add</button>
      </form>

      <h2 className="font-bold mb-2">All Products</h2>
      {products.map((p) => (
        <div key={p.id} className="bg-white rounded shadow p-3 mb-2 flex justify-between">
          <span>{p.name} — ₹{p.price} · {p.vendor} · stock {p.stock}</span>
          <button onClick={() => removeProduct(p.id)} className="text-red-600 underline">Delete</button>
        </div>
      ))}

      <h2 className="font-bold mt-6 mb-2">All Orders</h2>
      {orders.map((o) => (
        <div key={o.id} className="bg-white rounded shadow p-3 mb-2">
          <p className="font-semibold">Order #{o.id} · ₹{o.total} · {o.status}</p>
          {o.items.map((i, idx) => <p key={idx} className="text-sm">{i.product} × {i.qty} — ₹{i.price} ({i.status})</p>)}
        </div>
      ))}
    </div>
  );
}
