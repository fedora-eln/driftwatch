from pydantic import BaseModel


class DistroInfo(BaseModel):
    key: str
    label: str
    default_visible: bool = True


class ConfigResponse(BaseModel):
    distros: list[DistroInfo]
    cache_ttl_minutes: int


class PackageRow(BaseModel):
    name: str
    upstream: str | None
    mapped: bool
    versions: dict[str, str | None]
    status: str


class ReportSummary(BaseModel):
    total: int
    current: int
    behind: int
    unmapped: int


class ReportResponse(BaseModel):
    generated_at: str
    packages: list[PackageRow]
    summary: ReportSummary
