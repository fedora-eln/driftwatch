# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

**checkrel** — Web app that reports ELN/Fedora package freshness versus upstream. Compares Anitya upstream versions (via Fedora mapping) to Koji package versions for Rawhide, F45–F43, EPEL10–8, and ELN.

Not a multi-distro search/compare tool: no Repology; no RHEL/Rocky/Alma side-by-side compare.

## Tech Stack

- **Backend:** Python 3.14+, FastAPI, httpx, stdlib `xmlrpc.client` (Koji), uvicorn, pydantic-settings
- **Frontend:** Vue 3, Vite
- **Container:** Podman, Podman Compose

## Development

```bash
# Backend
source .venv/bin/activate
pip install -e ".[dev]"
python -m backend.main              # starts on :8000

# Frontend (separate terminal)
cd frontend && npm install && npx vite  # starts on :5173, proxies /api to :8000

# Tests
# Note: some tests may be outdated until updated for the freshness report.
python -m pytest -v                 # all backend tests
python -m pytest tests/test_cache.py -v  # single test file

# Linting
ruff check .
ruff format .
```

## Container

```bash
podman compose build
podman compose up        # serves on :8000
```

## Project Structure

- `data/packages.txt` — static Fedora package names for the report
- `data/ignore.txt` — packages excluded from the report
- `backend/api/` — FastAPI routes and Pydantic schemas
- `backend/services/packages.py` — load/filter package lists
- `backend/services/anitya.py` — Anitya client (Fedora mapping → upstream)
- `backend/services/koji.py` — Koji XML-RPC client (per-tag versions)
- `backend/services/report.py` — assemble report rows, summary, status
- `backend/services/cache.py` — in-memory TTL cache
- `backend/config.py` — env-var settings (all prefixed `CHECKREL_`)
- `frontend/src/components/` — DistroToggles, VersionTable
- `frontend/src/composables/useApi.js` — API fetch helpers

## API

- `GET /api/report` — full freshness report (cached)
- `GET /api/config` — distro columns and cache TTL

## Data sources

- **Anitya** (`https://release-monitoring.org/api/v2/`): Fedora mapping → upstream version
- **Koji** (`https://koji.fedoraproject.org/kojihub`): latest versions for Rawhide, F45–F43, EPEL10–8, ELN

## Configuration

| Variable | Default | Description |
|---|---|---|
| `CHECKREL_CACHE_TTL_MINUTES` | `20` | Cache TTL in minutes |
| `CHECKREL_ANITYA_BASE_URL` | `https://release-monitoring.org` | Anitya API URL |
| `CHECKREL_KOJI_URL` | `https://koji.fedoraproject.org/kojihub` | Koji XML-RPC URL |
| `CHECKREL_PACKAGES_FILE` | `data/packages.txt` | Package list path |
| `CHECKREL_IGNORE_FILE` | `data/ignore.txt` | Ignore list path |
| `CHECKREL_HOST` | `0.0.0.0` | Server bind host |
| `CHECKREL_PORT` | `8000` | Server bind port |
