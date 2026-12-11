// Cart + Checkout
"use client";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";

export default function Cart() {
  const [cart, setCart] = useState([]);
  const [method, setMethod] = useState("cod");
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => { setCart(JSON.parse(localStorage.getItem("cart") || "[]")); }, []);

  const total = cart.reduce((s, i) => s + i.price * i.qty, 0);

  function changeQty(id, delta) {
    const next = cart.map((i) => i.product_id === id ? { ...i, qty: Math.max(0, i.qty + delta) } : i)
      .filter((i) => i.qty > 0);
    setCart(next);
    localStorage.setItem("cart", JSON.stringify(next));
  }

  async function checkout() {
    setBusy(true);
    try {
      const order = await api("/api/orders", {
        method: "POST",
        body: JSON.stringify({ items: cart.map((i) => ({ product_id: i.product_id, qty: i.qty })), payment_method: method }),
      });
      localStorage.removeItem("cart");
      setCart([]);
      const split = Object.entries(order.vendor_split || {})
        .map(([v, amt]) => `Seller ${v}: ₹${amt}`).join(", ");
      setMsg(`Order #${order.id} placed successfully. Total: ₹${order.total}.` +
             (split ? ` Split by seller — ${split}.` : ""));
    } catch (e) { setMsg(e.message + " (please log in to continue)"); }
    setBusy(false);
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Cart</h1>
      {cart.length === 0 && <p className="text-gray-500">Your cart is empty.</p>}
      {cart.map((i) => (
        <div key={i.product_id} className="bg-white rounded shadow p-3 mb-2 flex justify-between items-center">
          <span>{i.name} — ₹{i.price}</span>
          <span className="flex items-center gap-2">
            <button onClick={() => changeQty(i.product_id, -1)} className="border rounded px-2">-</button>
            {i.qty}
            <button onClick={() => changeQty(i.product_id, 1)} className="border rounded px-2">+</button>
            <b>₹{i.price * i.qty}</b>
          </span>
        </div>
      ))}
      {cart.length > 0 && (
        <div className="bg-white rounded shadow p-4 mt-4">
          <p className="font-bold mb-2">Total: ₹{total}</p>
          <select value={method} onChange={(e) => setMethod(e.target.value)} className="border rounded px-2 py-1 mr-2">
            <option value="cod">Cash on Delivery</option>
            <option value="upi">UPI</option>
            <option value="card">Card</option>
          </select>
          <button disabled={busy} onClick={checkout} className="bg-emerald-600 text-white px-4 py-2 rounded disabled:bg-gray-400">
            {busy ? "Placing order…" : "Checkout"}
          </button>
        </div>
      )}
      {msg && <p className="mt-3 text-emerald-700">{msg}</p>}
    </div>
  );
}
