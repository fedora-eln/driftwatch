from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


def compute_status(upstream: str | None, versions: dict[str, str | None]) -> str:
    if upstream is None:
        return "unmapped"
    candidate = versions.get("eln") or versions.get("rawhide")
    if candidate is None:
        return "behind"
    return "current" if candidate == upstream else "behind"


def summarize(rows: list[dict[str, Any]]) -> dict[str, int]:
    summary = {"total": len(rows), "current": 0, "behind": 0, "unmapped": 0}
    for row in rows:
        key = row["status"]
        if key in summary:
            summary[key] += 1
    return summary


async def build_report(
    package_names: list[str],
    anitya,
    koji,
) -> dict[str, Any]:
    packages: list[dict[str, Any]] = []
    for name in package_names:
        upstream = await anitya.get_upstream_version(name)
        versions = await koji.get_versions_for_package(name)
        packages.append(
            {
                "name": name,
                "upstream": upstream,
                "mapped": upstream is not None,
                "versions": versions,
                "status": compute_status(upstream, versions),
            }
        )
    return {
        "generated_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "packages": packages,
        "summary": summarize(packages),
    }
