from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    cache_ttl_minutes: int = 20
    anitya_base_url: str = "https://release-monitoring.org"
    koji_url: str = "https://koji.fedoraproject.org/kojihub"
    packages_file: str = "data/packages.txt"
    ignore_file: str = "data/ignore.txt"
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = {"env_prefix": "CHECKREL_"}
