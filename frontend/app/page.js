// Task 1: Price comparison page (Blinkit vs Zepto)
"use client";
import { useEffect, useState } from "react";
import { api } from "../lib/api";

export default function ComparePage() {
  const [items, setItems] = useState([]);
  const [q, setQ] = useState("");
  const [sort, setSort] = useState("price_low");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  // Search ya sort badle to backend se fresh data lao (300ms debounce:
  // har keystroke par request nahi, server par load kam)
  useEffect(() => {
    setLoading(true);
    const t = setTimeout(() => {
      api(`/api/compare?q=${encodeURIComponent(q)}&sort=${sort}`)
        .then((data) => { setItems(data); setError(""); })
        .catch(() => setError("Unable to reach the server. Please try again shortly."))
        .finally(() => setLoading(false));
    }, 300);
    return () => clearTimeout(t);
  }, [q, sort]);

  return (
    <div>
      <h1 className="text-2xl font-bold mb-1">Blinkit vs Zepto — Price Compare</h1>
      <p className="text-gray-600 mb-4">The lowest price is highlighted with a green badge, along with your savings.</p>
      <div className="flex gap-2 mb-4">
        <input value={q} onChange={(e) => setQ(e.target.value)}
          placeholder="Search products, e.g. milk"
          className="border rounded px-3 py-2 flex-1" />
        <select value={sort} onChange={(e) => setSort(e.target.value)} className="border rounded px-2">
          <option value="price_low">Price: Low to High</option>
          <option value="price_high">Price: High to Low</option>
          <option value="savings">Highest Savings</option>
        </select>
      </div>
      {error && <p className="text-red-600">{error}</p>}
      <div className="grid md:grid-cols-2 gap-4">
        {items.map((item) => (
          <div key={item.id} className="bg-white rounded shadow p-4 flex gap-4">
            <img src={item.image_url} alt={item.name} className="w-24 h-24 object-contain bg-white rounded" />
            <div className="flex-1">
              <h2 className="font-semibold">{item.name}</h2>
              {item.savings > 0 && (
                <p className="text-emerald-700 text-sm font-medium">
                  You save ₹{item.savings} ({item.savings_percent}%)
                </p>
              )}
              <div className="mt-2 space-y-1">
                {item.prices.map((p) => (
                  <div key={p.platform}
                    className={`flex justify-between rounded px-2 py-1 ${p.is_lowest ? "bg-emerald-100 border border-emerald-500" : "bg-gray-50"}`}>
                    <span>{p.platform}
                      {p.is_lowest && <span className="ml-2 bg-emerald-600 text-white text-xs px-2 py-0.5 rounded">Lowest price</span>}
                      {!p.available && <span className="ml-2 text-red-600 text-xs">Out of stock</span>}
                    </span>
                    <span className="text-right">
                      <b>₹{p.price}</b>
                      {p.discount_percent > 0 && <span className="text-gray-500 text-sm"> <s>₹{p.mrp}</s> {p.discount_percent}% off</span>}
                    </span>
                  </div>
                ))}
              </div>
              <p className="text-xs text-gray-400 mt-2">
                Last updated: {item.prices[0]?.updated_at ? new Date(item.prices[0].updated_at).toLocaleString() : "-"}
                {" · "}{item.prices[0]?.source === "seed" ? "Sample data (live source blocked)" : "Live price"}
              </p>
            </div>
          </div>
        ))}
      </div>
      {loading && <p className="text-gray-500">Loading prices… The backend is on Render&apos;s free tier, so the first load can take 30-60 seconds to wake up. Please wait a moment.</p>}
      {!loading && items.length === 0 && !error && <p className="text-gray-500">No products found.</p>}
    </div>
  );
}
