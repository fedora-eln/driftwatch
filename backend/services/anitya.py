import logging

import httpx

logger = logging.getLogger(__name__)

# Kept temporarily: routes.py still imports DISTROS (remove in later task).
DISTROS = [
    {"key": "fedora", "label": "Fedora", "anitya_name": "Fedora"},
    {"key": "centos_stream", "label": "CentOS Stream", "anitya_name": "CentOS Stream"},
    {"key": "rhel", "label": "RHEL", "anitya_name": "RHEL"},
    {"key": "epel", "label": "Fedora EPEL", "anitya_name": "Fedora EPEL"},
    {"key": "rocky", "label": "Rocky Linux", "anitya_name": "Rocky Linux"},
    {"key": "alma", "label": "AlmaLinux", "anitya_name": "AlmaLinux"},
]


class AnityaClient:
    def __init__(self, base_url: str):
        self._base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(base_url=self._base_url, timeout=30.0)

    async def search_projects(self, name: str) -> list[dict]:
        resp = await self._client.get(
            "/api/v2/projects/",
            params={"name": name, "items_per_page": 25},
        )
        resp.raise_for_status()
        return resp.json().get("items", [])

    async def get_package_mapping(
        self, package_name: str, distribution: str = "Fedora"
    ) -> dict | None:
        resp = await self._client.get(
            "/api/v2/packages/",
            params={"name": package_name, "distribution": distribution},
        )
        resp.raise_for_status()
        items = resp.json().get("items", [])
        return items[0] if items else None

    async def get_upstream_version(self, package_name: str) -> str | None:
        mapping = await self.get_package_mapping(package_name, "Fedora")
        if mapping is None:
            return None
        return mapping.get("stable_version") or mapping.get("version")

    async def close(self):
        await self._client.aclose()
