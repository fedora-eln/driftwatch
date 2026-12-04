const BASE = "/api";

export async function getReport({
  offset = 0,
  limit = 30,
  q,
  mapped,
  status,
} = {}) {
  const params = new URLSearchParams({
    offset: String(offset),
    limit: String(limit),
  });
  if (q) params.set("q", q);
  if (mapped !== undefined && mapped !== null) {
    params.set("mapped", String(mapped));
  }
  if (status) params.set("status", status);
  const resp = await fetch(`${BASE}/report?${params}`);
  if (!resp.ok) throw new Error(`Report failed: ${resp.status}`);
  return resp.json();
}

export async function getConfig() {
  const resp = await fetch(`${BASE}/config`);
  if (!resp.ok) throw new Error(`Config failed: ${resp.status}`);
  return resp.json();
}

export async function getSuggestions(q, limit = 12) {
  const params = new URLSearchParams({ q, limit: String(limit) });
  const resp = await fetch(`${BASE}/suggest?${params}`);
  if (!resp.ok) throw new Error(`Suggest failed: ${resp.status}`);
  return resp.json();
}

export async function refreshPackage(name) {
  const resp = await fetch(
    `${BASE}/report/package/${encodeURIComponent(name)}`,
    { method: "POST" },
  );
  if (!resp.ok) {
    let detail = `Refresh failed: ${resp.status}`;
    try {
      const body = await resp.json();
      if (body.detail) detail = body.detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  return resp.json();
}
