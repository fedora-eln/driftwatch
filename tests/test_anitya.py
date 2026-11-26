import httpx
import pytest
import respx

from backend.services.anitya import DISTROS, AnityaClient


@pytest.fixture
def anitya():
    return AnityaClient(base_url="https://release-monitoring.org")


class TestSearchProjects:
    @respx.mock
    async def test_search_returns_matching_projects(self, anitya):
        respx.get(
            "https://release-monitoring.org/api/v2/projects/",
            params={"name": "curl", "items_per_page": "25"},
        ).mock(
            return_value=httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "id": 381,
                            "name": "curl",
                            "homepage": "https://curl.se",
                            "version": "8.12.1",
                            "backend": "custom",
                        }
                    ],
                    "total_items": 1,
                },
            )
        )

        results = await anitya.search_projects("curl")
        assert len(results) == 1
        assert results[0]["id"] == 381
        assert results[0]["name"] == "curl"
        assert results[0]["version"] == "8.12.1"

    @respx.mock
    async def test_search_returns_empty_for_no_match(self, anitya):
        respx.get(
            "https://release-monitoring.org/api/v2/projects/",
            params={"name": "nonexistent-pkg-xyz", "items_per_page": "25"},
        ).mock(
            return_value=httpx.Response(
                200, json={"items": [], "total_items": 0}
            )
        )

        results = await anitya.search_projects("nonexistent-pkg-xyz")
        assert results == []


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
        ).mock(
            return_value=httpx.Response(
                200, json={"items": [], "total_items": 0}
            )
        )

        mapping = await anitya.get_package_mapping("obscure-pkg", "Fedora")
        assert mapping is None


class TestDistros:
    def test_all_expected_distros_defined(self):
        keys = [d["key"] for d in DISTROS]
        assert "fedora" in keys
        assert "centos_stream" in keys
        assert "rhel" in keys
        assert "epel" in keys
        assert "rocky" in keys
        assert "alma" in keys

    def test_each_distro_has_required_fields(self):
        for d in DISTROS:
            assert "key" in d
            assert "label" in d
            assert "anitya_name" in d
