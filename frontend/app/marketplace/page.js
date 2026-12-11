// Task 2: Marketplace listing + search + category filter + cart me dalo
"use client";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";

export default function Marketplace() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [q, setQ] = useState("");
  const [cat, setCat] = useState(0);
  const [msg, setMsg] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => { api("/api/categories").then(setCategories).catch(() => {}); }, []);
  useEffect(() => {
    setLoading(true);
    const t = setTimeout(() => {
      api(`/api/products?q=${encodeURIComponent(q)}&category_id=${cat}`)
        .then((data) => { setProducts(data); setMsg(""); })
        .catch(() => setMsg("Unable to reach the server. Please try again shortly."))
        .finally(() => setLoading(false));
    }, 300);
    return () => clearTimeout(t);
  }, [q, cat]);

  function addToCart(p) {
    // Cart browser ke localStorage me rakho
    const cart = JSON.parse(localStorage.getItem("cart") || "[]");
    const found = cart.find((i) => i.product_id === p.id);
    if (found) found.qty += 1;
    else cart.push({ product_id: p.id, name: p.name, price: p.price, qty: 1 });
    localStorage.setItem("cart", JSON.stringify(cart));
    setMsg(`${p.name} added to cart`);
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Marketplace</h1>
      <div className="flex gap-2 mb-4">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search products"
          className="border rounded px-3 py-2 flex-1" />
        <select value={cat} onChange={(e) => setCat(Number(e.target.value))} className="border rounded px-2">
          <option value={0}>All categories</option>
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
      </div>
      {msg && <p className="text-emerald-700 mb-2">{msg}</p>}
      {loading && <p className="text-gray-500">Loading products… (first load may take up to a minute)</p>}
      {!loading && products.length === 0 && <p className="text-gray-500">No products found.</p>}
      <div className="grid md:grid-cols-3 gap-4">
        {products.map((p) => (
          <div key={p.id} className="bg-white rounded shadow p-4">
            <img src={p.image_url} alt={p.name} className="w-full h-36 object-contain bg-white rounded mb-2" />
            <h2 className="font-semibold">{p.name}</h2>
            <p className="text-sm text-gray-500">{p.description}</p>
            <p className="text-sm">Seller: {p.vendor} · {p.category}</p>
            <p className="mt-1"><b>₹{p.price}</b>
              {p.discount_percent > 0 && <span className="text-gray-500"> <s>₹{p.mrp}</s> {p.discount_percent}% off</span>}
            </p>
            <p className="text-sm">{p.stock > 0 ? `Stock: ${p.stock}` : <span className="text-red-600">Out of stock</span>}</p>
            <button disabled={p.stock === 0} onClick={() => addToCart(p)}
              className="mt-2 bg-emerald-600 text-white px-4 py-2 rounded disabled:bg-gray-300">
              Add to Cart
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
