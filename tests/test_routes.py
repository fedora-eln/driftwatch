from backend.services.koji import KOJI_COLUMNS


class TestConfigEndpoint:
    async def test_config_returns_distros_and_ttl(self, client):
        resp = await client.get("/api/config")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["distros"]) == len(KOJI_COLUMNS)
        assert data["cache_ttl_minutes"] == 20
        keys = [d["key"] for d in data["distros"]]
        assert "rawhide" in keys
        assert "eln" in keys

    async def test_config_has_page_size(self, client):
        resp = await client.get("/api/config")
        assert resp.json()["page_size"] == 30


class TestSuggestEndpoint:
    async def test_suggest_requires_query(self, client):
        resp = await client.get("/api/suggest")
        assert resp.status_code == 422

    async def test_suggest_empty_cache(self, client):
        resp = await client.get("/api/suggest", params={"q": "curl"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["query"] == "curl"
        assert data["suggestions"] == []


class TestReportEndpoint:
    async def test_report_empty_cache(self, client):
        resp = await client.get("/api/report")
        assert resp.status_code == 200
        data = resp.json()
        assert data["packages"] == []
        assert data["total"] == 0

    async def test_report_pagination_params(self, client):
        resp = await client.get("/api/report", params={"offset": 0, "limit": 5})
        assert resp.status_code == 200
        assert resp.json()["limit"] == 5


class TestRefreshStatusEndpoint:
    async def test_status_not_running(self, client):
        resp = await client.get("/api/report/refresh/status")
        assert resp.status_code == 200
        data = resp.json()
        assert data["running"] is False
        assert data["error"] is None
