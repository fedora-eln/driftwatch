from pydantic import BaseModel


class SearchResult(BaseModel):
    id: int
    name: str
    homepage: str | None = None
    latest_version: str | None = None


class SearchResponse(BaseModel):
    results: list[SearchResult]


class DistroVersion(BaseModel):
    version: str | None = None
    mapped: bool
    distro_name: str | None = None


class CompareResponse(BaseModel):
    project_id: int
    name: str
    upstream_version: str | None = None
    distros: dict[str, DistroVersion]


class DistroInfo(BaseModel):
    key: str
    label: str


class ConfigResponse(BaseModel):
    distros: list[DistroInfo]
    cache_ttl_minutes: int
