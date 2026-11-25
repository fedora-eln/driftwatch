import pytest
from httpx import ASGITransport, AsyncClient

from backend.config import Settings
from backend.main import create_app


@pytest.fixture
def settings():
    return Settings(anitya_base_url="https://release-monitoring.org")


@pytest.fixture
def app(settings):
    return create_app(settings=settings)


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
