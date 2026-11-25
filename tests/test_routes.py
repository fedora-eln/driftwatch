import httpx
import respx

from backend.services.anitya import DISTROS


class TestSearchEndpoint:
    @respx.mock
    async def test_search_returns_results(self, client):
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
                        }
                    ],
                    "total_items": 1,
                },
            )
        )

        resp = await client.get("/api/search", params={"name": "curl"})
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["results"]) == 1
        assert data["results"][0]["name"] == "curl"
        assert data["results"][0]["latest_version"] == "8.12.1"

    @respx.mock
    async def test_search_empty_results(self, client):
        respx.get(
            "https://release-monitoring.org/api/v2/projects/",
            params={"name": "zzz-no-match", "items_per_page": "25"},
        ).mock(
            return_value=httpx.Response(
                200, json={"items": [], "total_items": 0}
            )
        )

        resp = await client.get(
            "/api/search", params={"name": "zzz-no-match"}
        )
        assert resp.status_code == 200
        assert resp.json()["results"] == []

    async def test_search_requires_name_param(self, client):
        resp = await client.get("/api/search")
        assert resp.status_code == 422


class TestCompareEndpoint:
    @respx.mock
    async def test_compare_returns_distro_mappings(self, client):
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
                        }
                    ],
                    "total_items": 1,
                },
            )
        )

        # Mock Fedora having the package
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

        # Mock all other distros as empty
        for distro in DISTROS:
            if distro["anitya_name"] == "Fedora":
                continue
            respx.get(
                "https://release-monitoring.org/api/v2/packages/",
                params={
                    "name": "curl",
                    "distribution": distro["anitya_name"],
                },
            ).mock(
                return_value=httpx.Response(
                    200, json={"items": [], "total_items": 0}
                )
            )

        resp = await client.get(
            "/api/compare", params={"project_id": 381, "name": "curl"}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "curl"
        assert data["upstream_version"] == "8.12.1"
        assert data["distros"]["fedora"]["mapped"] is True
        assert data["distros"]["rhel"]["mapped"] is False


class TestConfigEndpoint:
    async def test_config_returns_distros_and_ttl(self, client):
        resp = await client.get("/api/config")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["distros"]) == len(DISTROS)
        assert data["cache_ttl_minutes"] == 20
        keys = [d["key"] for d in data["distros"]]
        assert "fedora" in keys
        assert "rhel" in keys
