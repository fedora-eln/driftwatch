from pydantic import BaseModel


class DistroInfo(BaseModel):
    key: str
    label: str
    default_visible: bool = True


class ConfigResponse(BaseModel):
    distros: list[DistroInfo]
    cache_ttl_minutes: int
    page_size: int = 30


class PackageRow(BaseModel):
    name: str
    upstream: str | None
    mapped: bool
    versions: dict[str, str | None]
    status: str
    checked_at: str | None = None
    upstream_source: str | None = None
    anitya_project: str | None = None
    anitya_project_id: int | None = None


class ReportSummary(BaseModel):
    total: int
    current: int
    behind: int
    unmapped: int
    no_fedora_mapping: int = 0


class ReportPageResponse(BaseModel):
    generated_at: str | None
    summary: ReportSummary
    offset: int
    limit: int
    total: int
    has_more: bool
    query: str | None = None
    packages: list[PackageRow]
    warning: str | None = None
    live_fetched: bool = False


class SuggestItem(BaseModel):
    name: str
    upstream: str | None = None
    status: str | None = None


class SuggestResponse(BaseModel):
    query: str
    suggestions: list[SuggestItem]


class RefreshPackagesResponse(BaseModel):
    count: int
    path: str
    source_url: str
    cache_cleared: bool = True


class RefreshReportResponse(BaseModel):
    status: str
    path: str
    message: str
    generated_at: str | None = None
    summary: ReportSummary | None = None


class RefreshStatusResponse(BaseModel):
    running: bool
    error: str | None = None
    path: str
    generated_at: str | None = None
    summary: ReportSummary | None = None
    build: dict | None = None
