# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

**checkrel** — Web app for side-by-side package version comparison across Red Hat family distributions. Uses the release-monitoring.org (Anitya) API.

## Tech Stack

- **Backend:** Python 3.14+, FastAPI, httpx, uvicorn, pydantic-settings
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

- `backend/api/` — FastAPI routes and Pydantic schemas
- `backend/services/anitya.py` — Anitya API client, distro definitions
- `backend/services/cache.py` — in-memory TTL cache
- `backend/config.py` — env-var settings (all prefixed `CHECKREL_`)
- `frontend/src/components/` — SearchBar, DistroToggles, VersionTable
- `frontend/src/composables/useApi.js` — API fetch helpers

## Key API

- Anitya REST API: `https://release-monitoring.org/api/v2/`
- Available distros in Anitya: Fedora, RHEL, Fedora EPEL, Rocky Linux, AlmaLinux

## Configuration

| Variable | Default | Description |
|---|---|---|
| `CHECKREL_CACHE_TTL_MINUTES` | `20` | Cache TTL in minutes |
| `CHECKREL_ANITYA_BASE_URL` | `https://release-monitoring.org` | Anitya API URL |
| `CHECKREL_HOST` | `0.0.0.0` | Server bind host |
| `CHECKREL_PORT` | `8000` | Server bind port |
