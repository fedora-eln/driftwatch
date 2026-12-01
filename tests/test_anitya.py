import httpx
import pytest
import respx

from backend.services.anitya import AnityaClient


@pytest.fixture
def anitya():
    return AnityaClient(base_url="https://release-monitoring.org")


class TestGetPackageMapping:
    @respx.mock
    async def test_returns_mapping_when_found(self, anitya):
        respx.get(
            "https://release-monitoring.org/api/v2/packages/",
            params={"name": "curl", "distribution": "Fedora"},
        ).mock(
            return_value=httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "distribution": "Fedora",
                            "name": "curl",
                            "project": "curl",
                            "stable_version": "8.12.1",
                            "version": "8.12.1",
                        }
                    ],
                    "total_items": 1,
                },
            )
        )

        mapping = await anitya.get_package_mapping("curl", "Fedora")
        assert mapping is not None
        assert mapping["distribution"] == "Fedora"
        assert mapping["project"] == "curl"

    @respx.mock
    async def test_returns_none_when_not_found(self, anitya):
        respx.get(
            "https://release-monitoring.org/api/v2/packages/",
            params={"name": "obscure-pkg", "distribution": "Fedora"},
        ).mock(return_value=httpx.Response(200, json={"items": [], "total_items": 0}))

        mapping = await anitya.get_package_mapping("obscure-pkg", "Fedora")
        assert mapping is None

    @respx.mock
    async def test_searches_all_distros_when_distribution_none(self, anitya):
        respx.get(
            "https://release-monitoring.org/api/v2/packages/",
            params={"name": "accel-config"},
        ).mock(
            return_value=httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "distribution": "openSUSE",
                            "name": "accel-config",
                            "project": "idxd-config",
                            "stable_version": "4.1.9",
                            "version": "4.1.9",
                        }
                    ],
                    "total_items": 1,
                },
            )
        )

        mapping = await anitya.get_package_mapping("accel-config", None)
        assert mapping is not None
        assert mapping["project"] == "idxd-config"
        assert mapping["distribution"] == "openSUSE"


class TestGetProjectByName:
    @respx.mock
    async def test_returns_exact_project(self, anitya):
        respx.get(
            "https://release-monitoring.org/api/v2/projects/",
            params={"name": "idxd-config", "items_per_page": "25"},
        ).mock(
            return_value=httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "id": 379854,
                            "name": "idxd-config",
                            "version": "4.1.9",
                            "stable_versions": ["4.1.9"],
                        }
                    ],
                    "total_items": 1,
                },
            )
        )

        project = await anitya.get_project_by_name("idxd-config")
        assert project is not None
        assert project["id"] == 379854
