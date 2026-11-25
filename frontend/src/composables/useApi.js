const BASE = "/api";

export async function searchPackages(name) {
  const resp = await fetch(`${BASE}/search?name=${encodeURIComponent(name)}`);
  if (!resp.ok) throw new Error(`Search failed: ${resp.status}`);
  return resp.json();
}

export async function comparePackage(projectId, name) {
  const resp = await fetch(
    `${BASE}/compare?project_id=${projectId}&name=${encodeURIComponent(name)}`,
  );
  if (!resp.ok) throw new Error(`Compare failed: ${resp.status}`);
  return resp.json();
}

export async function getConfig() {
  const resp = await fetch(`${BASE}/config`);
  if (!resp.ok) throw new Error(`Config failed: ${resp.status}`);
  return resp.json();
}
