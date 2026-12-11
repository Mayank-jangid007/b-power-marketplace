// Backend se baat karne ka ek hi jagah (har page yahi use karega)
export const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function api(path, options = {}) {
  const token = typeof window !== "undefined" ? localStorage.getItem("token") : null;
  let res;
  try {
    res = await fetch(API + path, {
      ...options,
      signal: AbortSignal.timeout(90000),  // free server jaghne me time leta hai
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
    });
  } catch {
    throw new Error("Server is taking too long. Please try again in a moment.");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Something went wrong. Please try again.");
  return data;
}
