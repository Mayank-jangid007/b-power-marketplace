// Upar wali navigation bar, har page par dikhti hai
"use client";
import Link from "next/link";
import { useEffect, useState } from "react";

export default function Nav() {
  const [user, setUser] = useState(null);
  useEffect(() => {
    const u = localStorage.getItem("user");
    if (u) setUser(JSON.parse(u));
  }, []);
  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    window.location.href = "/";
  }
  return (
    <nav className="bg-emerald-700 text-white px-4 py-3 flex flex-wrap gap-4 items-center">
      <Link href="/" className="font-bold text-lg">PriceCompare</Link>
      <Link href="/marketplace">Marketplace</Link>
      <Link href="/cart">Cart</Link>
      <Link href="/orders">My Orders</Link>
      {user?.role === "vendor" && <Link href="/vendor">Vendor Dashboard</Link>}
      {user?.role === "admin" && <Link href="/admin">Admin</Link>}
      <span className="ml-auto flex gap-3 items-center">
        {user ? (<><span>{user.name} ({user.role})</span>
          <button onClick={logout} className="bg-white text-emerald-700 px-3 py-1 rounded">Logout</button></>)
        : <Link href="/login" className="bg-white text-emerald-700 px-3 py-1 rounded">Login</Link>}
      </span>
    </nav>
  );
}
