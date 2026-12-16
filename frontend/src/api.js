const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function req(path, opts) {
  const r = await fetch(BASE + path, opts);
  if (!r.ok) throw new Error(`Request failed (${r.status})`);
  return r.json();
}

export const verify = (claim) =>
  req("/verify", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(claim) });
export const getHistory = () => req("/history");
export const getEval = () => req("/eval");
