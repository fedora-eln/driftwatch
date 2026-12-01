#!/usr/bin/env python3
"""Fetch ELN source packages from content-resolver into data/packages.txt.

Usage:
  python scripts/refresh_packages.py
  python scripts/refresh_packages.py --url URL --output path

Cron example (daily 06:00):
  0 6 * * * cd /path/to/checkrel && .venv/bin/python scripts/refresh_packages.py
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.config import Settings  # noqa: E402
from backend.services.packages import refresh_packages_file  # noqa: E402

logger = logging.getLogger(__name__)


async def main() -> int:
    settings = Settings()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=settings.packages_url)
    parser.add_argument("--output", type=Path, default=Path(settings.packages_file))
    args = parser.parse_args()

    result = await refresh_packages_file(args.output, args.url)
    print(f"Wrote {result['count']} packages to {result['path']}")
    print(f"Source: {result['source_url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
