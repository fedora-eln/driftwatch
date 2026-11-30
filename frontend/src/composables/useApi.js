const BASE = "/api";

export async function getReport() {
  const resp = await fetch(`${BASE}/report`);
  if (!resp.ok) throw new Error(`Report failed: ${resp.status}`);
  return resp.json();
}

export async function getConfig() {
  const resp = await fetch(`${BASE}/config`);
  if (!resp.ok) throw new Error(`Config failed: ${resp.status}`);
  return resp.json();
}
