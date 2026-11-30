from pathlib import Path

from fastapi import APIRouter, HTTPException, Request

from backend.api.schemas import (
    ConfigResponse,
    DistroInfo,
    PackageRow,
    ReportResponse,
    ReportSummary,
)
from backend.services.koji import KOJI_COLUMNS
from backend.services.packages import load_package_names
from backend.services.report import build_report

router = APIRouter(prefix="/api")


@router.get("/report", response_model=ReportResponse)
async def get_report(request: Request):
    cache = request.app.state.cache
    cached = cache.get("report")
    if cached is not None:
        return cached

    settings = request.app.state.settings
    names = load_package_names(
        Path(settings.packages_file), Path(settings.ignore_file)
    )
    try:
        raw = await build_report(
            names, request.app.state.anitya, request.app.state.koji
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    response = ReportResponse(
        generated_at=raw["generated_at"],
        packages=[PackageRow(**p) for p in raw["packages"]],
        summary=ReportSummary(**raw["summary"]),
    )
    cache.set("report", response)
    return response


@router.get("/config", response_model=ConfigResponse)
async def get_config(request: Request):
    settings = request.app.state.settings
    return ConfigResponse(
        distros=[
            DistroInfo(key=c["key"], label=c["label"], default_visible=True)
            for c in KOJI_COLUMNS
        ],
        cache_ttl_minutes=settings.cache_ttl_minutes,
    )
