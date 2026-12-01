import logging
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

DEFAULT_PACKAGES_URL = "https://tiny.distro.builders/view-all-source-package-name-list--view-eln.txt"


def _read_names(path: Path) -> list[str]:
    if not path.is_file():
        return []
    return parse_package_names(path.read_text())


def parse_package_names(text: str) -> list[str]:
    logger.info("Parsing package names")
    names: list[str] = []
    seen: set[str] = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line in seen:
            continue
        seen.add(line)
        names.append(line)
        logger.info(f"Parsed %s names", len(names))
    return names


def load_package_names(packages_file: Path, ignore_file: Path) -> list[str]:
    logger.info("Loading package names")
    ignored = set(_read_names(ignore_file))
    return [n for n in _read_names(packages_file) if n not in ignored]


def write_packages_file(path: Path, names: list[str], source_url: str) -> None:
    logger.info("Writing packages file at %s", path)
    path.parent.mkdir(parents=True, exist_ok=True)
    header = f"# ELN source packages from content-resolver\n# Source: {source_url}\n# Count: {len(names)}\n"
    path.write_text(header + "\n".join(names) + "\n")


async def fetch_package_names(url: str) -> list[str]:
    async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
        logger.info("Fetching %s", url)
        resp = await client.get(url)
        resp.raise_for_status()
    names = parse_package_names(resp.text)
    if not names:
        raise ValueError(f"No package names found at {url}")
    return names


async def refresh_packages_file(packages_file: Path, url: str) -> dict[str, int | str]:
    logger.info(f"Refreshing {url}")
    names = await fetch_package_names(url)
    write_packages_file(packages_file, names, url)
    logger.info("Refreshed %s, found %s", url, len(names))
    return {"count": len(names), "path": str(packages_file), "source_url": url}
