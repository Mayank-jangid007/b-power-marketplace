// Vendor dashboard: product add/edit/delete + orders + status update
"use client";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";

const empty = { name: "", description: "", image_url: "", price: "", mrp: "", category_id: 1, stock: "" };

export default function Vendor() {
  const [me, setMe] = useState(null);
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [categories, setCategories] = useState([]);
  const [form, setForm] = useState(empty);
  const [editId, setEditId] = useState(null);
  const [msg, setMsg] = useState("");

  async function load() {
    try {
      const [me, products, orders, categories] = await Promise.all([
        api("/api/vendor/me"), api("/api/vendor/products"),
        api("/api/vendor/orders"), api("/api/categories")]);
      setMe(me); setProducts(products); setOrders(orders); setCategories(categories);
    } catch (e) { setMsg(e.message + " — please log in as a vendor"); }
  }
  useEffect(() => { load(); }, []);

  async function submit(e) {
    e.preventDefault();
    const body = { ...form, price: Number(form.price), mrp: Number(form.mrp || 0),
                   stock: Number(form.stock || 0), category_id: Number(form.category_id) };
    try {
      if (editId) await api(`/api/vendor/products/${editId}`, { method: "PUT", body: JSON.stringify(body) });
      else await api("/api/vendor/products", { method: "POST", body: JSON.stringify(body) });
      setForm(empty); setEditId(null); setMsg("Product saved successfully"); load();
    } catch (err) { setMsg(err.message); }
  }

  async function remove(id) {
    await api(`/api/vendor/products/${id}`, { method: "DELETE" });
    load();
  }
  async function setStatus(itemId, status) {
    await api(`/api/vendor/order-items/${itemId}/status`, { method: "PUT", body: JSON.stringify({ status }) });
    load();
  }
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  return (
    <div>
      <h1 className="text-2xl font-bold">Vendor Dashboard</h1>
      {me && <p className="mb-4">{me.shop_name} · status: <b>{me.status}</b>
        {me.status !== "approved" && " (awaiting admin approval)"}</p>}
      {msg && <p className="text-emerald-700 mb-2">{msg}</p>}

      <form onSubmit={submit} className="bg-white rounded shadow p-4 grid md:grid-cols-3 gap-2 mb-6">
        <input required placeholder="Product name" value={form.name} onChange={set("name")} className="border rounded px-2 py-1" />
        <input placeholder="Description" value={form.description} onChange={set("description")} className="border rounded px-2 py-1" />
        <input placeholder="Image URL" value={form.image_url} onChange={set("image_url")} className="border rounded px-2 py-1" />
        <input required type="number" placeholder="Price ₹" value={form.price} onChange={set("price")} className="border rounded px-2 py-1" />
        <input type="number" placeholder="MRP ₹" value={form.mrp} onChange={set("mrp")} className="border rounded px-2 py-1" />
        <input type="number" placeholder="Stock" value={form.stock} onChange={set("stock")} className="border rounded px-2 py-1" />
        <select value={form.category_id} onChange={set("category_id")} className="border rounded px-2 py-1">
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <button className="bg-emerald-600 text-white rounded px-4 py-1">{editId ? "Update" : "Add Product"}</button>
      </form>

      <h2 className="font-bold mb-2">My Products</h2>
      {products.map((p) => (
        <div key={p.id} className="bg-white rounded shadow p-3 mb-2 flex justify-between">
          <span>{p.name} — ₹{p.price} · stock {p.stock}</span>
          <span className="flex gap-2">
            <button className="text-blue-600 underline" onClick={() => { setEditId(p.id); setForm({ ...p, price: p.price, mrp: p.mrp, stock: p.stock }); }}>Edit</button>
            <button className="text-red-600 underline" onClick={() => remove(p.id)}>Delete</button>
          </span>
        </div>
      ))}

      <h2 className="font-bold mt-6 mb-2">My Orders</h2>
      {orders.map((o) => (
        <div key={o.item_id} className="bg-white rounded shadow p-3 mb-2 flex justify-between items-center">
          <span>Order #{o.order_id} · {o.product} × {o.qty} — ₹{o.price}</span>
          <select value={o.status} onChange={(e) => setStatus(o.item_id, e.target.value)} className="border rounded px-2 py-1">
            <option value="placed">Placed</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
          </select>
        </div>
      ))}
      {orders.length === 0 && <p className="text-gray-500">No orders received yet.</p>}
    </div>
  );
}
