import asyncio
import logging
import xmlrpc.client

logger = logging.getLogger(__name__)

KOJI_COLUMNS = [
    {"key": "rawhide", "label": "Rawhide", "tag": "rawhide"},
    {"key": "f45", "label": "F45", "tag": "f45-updates"},
    {"key": "f44", "label": "F44", "tag": "f44-updates"},
    {"key": "f43", "label": "F43", "tag": "f43-updates"},
    {"key": "epel10", "label": "EPEL10", "tag": "epel10-updates"},
    {"key": "epel9", "label": "EPEL9", "tag": "epel9-updates"},
    {"key": "epel8", "label": "EPEL8", "tag": "epel8-updates"},
    {"key": "eln", "label": "ELN", "tag": "eln"},
]


class KojiClient:
    def __init__(self, url: str):
        self._proxy = xmlrpc.client.ServerProxy(url)

    def _get_version_sync(self, tag: str, package: str) -> str | None:
        builds = self._proxy.getLatestBuilds(tag, package=package)
        if not builds:
            return None
        return builds[0].get("version")

    async def get_version(self, tag: str, package: str) -> str | None:
        return await asyncio.to_thread(self._get_version_sync, tag, package)

    async def get_versions_for_package(self, package: str) -> dict[str, str | None]:
        out: dict[str, str | None] = {}
        for col in KOJI_COLUMNS:
            out[col["key"]] = await self.get_version(col["tag"], package)
        return out
