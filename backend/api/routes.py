import asyncio

from fastapi import APIRouter, Request

from backend.api.schemas import (
    CompareResponse,
    ConfigResponse,
    DistroInfo,
    DistroVersion,
    SearchResponse,
    SearchResult,
)
from backend.services.anitya import DISTROS

router = APIRouter(prefix="/api")


@router.get("/search", response_model=SearchResponse)
async def search_packages(name: str, request: Request):
    cache = request.app.state.cache
    anitya = request.app.state.anitya

    cache_key = f"search:{name}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    projects = await anitya.search_projects(name)
    results = [
        SearchResult(
            id=p["id"],
            name=p["name"],
            homepage=p.get("homepage"),
            latest_version=p.get("version"),
        )
        for p in projects
    ]
    response = SearchResponse(results=results)
    cache.set(cache_key, response)
    return response


@router.get("/compare", response_model=CompareResponse)
async def compare_package(project_id: int, name: str, request: Request):
    cache = request.app.state.cache
    anitya = request.app.state.anitya

    cache_key = f"compare:{project_id}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    # Fetch upstream version and all distro mappings in parallel
    async def fetch_mapping(distro):
        mapping = await anitya.get_package_mapping(name, distro["anitya_name"])
        return distro["key"], mapping

    project_coro = anitya.search_projects(name)
    mapping_coros = [fetch_mapping(d) for d in DISTROS]

    results = await asyncio.gather(project_coro, *mapping_coros)
    projects = results[0]
    mappings = results[1:]

    # Find the specific project by ID for the upstream version
    project = next((p for p in projects if p["id"] == project_id), None)
    upstream_version = project["version"] if project else None

    # Build distro comparison
    distro_data = {}
    for key, mapping in mappings:
        if mapping:
            distro_data[key] = DistroVersion(
                version=mapping.get("stable_version"),
                mapped=True,
                distro_name=mapping.get("name"),
            )
        else:
            distro_data[key] = DistroVersion(mapped=False)

    response = CompareResponse(
        project_id=project_id,
        name=name,
        upstream_version=upstream_version,
        distros=distro_data,
    )
    cache.set(cache_key, response)
    return response


@router.get("/config", response_model=ConfigResponse)
async def get_config(request: Request):
    settings = request.app.state.settings
    return ConfigResponse(
        distros=[DistroInfo(key=d["key"], label=d["label"]) for d in DISTROS],
        cache_ttl_minutes=settings.cache_ttl_minutes,
    )
