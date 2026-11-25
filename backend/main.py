from fastapi import FastAPI

from backend.api.routes import router
from backend.config import Settings
from backend.services.anitya import AnityaClient
from backend.services.cache import TTLCache


def create_app(settings: Settings | None = None) -> FastAPI:
    if settings is None:
        settings = Settings()

    app = FastAPI(title="checkrel")

    app.state.cache = TTLCache(ttl_seconds=settings.cache_ttl_minutes * 60)
    app.state.anitya = AnityaClient(base_url=settings.anitya_base_url)
    app.state.settings = settings

    app.include_router(router)

    return app
