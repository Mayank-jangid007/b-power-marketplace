// Customer ki order history
"use client";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    api("/api/orders/mine").then(setOrders).catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">My Orders</h1>
      {error && <p className="text-red-600">{error} — please log in to view your orders</p>}
      {orders.map((o) => (
        <div key={o.id} className="bg-white rounded shadow p-4 mb-3">
          <p className="font-semibold">Order #{o.id} · ₹{o.total} · {o.status}</p>
          <p className="text-sm text-gray-500">{o.created_at ? new Date(o.created_at).toLocaleString() : ""}</p>
          {o.items.map((i, idx) => (
            <p key={idx} className="text-sm">{i.product} × {i.qty} — ₹{i.price} ({i.status})</p>
          ))}
        </div>
      ))}
      {loading && <p className="text-gray-500">Loading orders…</p>}
      {!loading && orders.length === 0 && !error && <p className="text-gray-500">You have no orders yet.</p>}
    </div>
  );
}
