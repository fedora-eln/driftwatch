import httpx
import pytest
import respx

from backend.services.anitya import AnityaClient
from backend.services.report import build_package_row, compute_status, package_row_found, summarize


class FakeKoji:
    async def get_versions_for_package(self, name: str):
        return {
            "rawhide": "4.1.8",
            "f45": "4.1.8",
            "epel10": None,
            "eln": "4.1.8",
        }


@pytest.fixture
def anitya():
    return AnityaClient(base_url="https://release-monitoring.org")


class TestComputeStatus:
    def test_unmapped(self):
        assert compute_status(None, {"eln": "1.0"}) == "unmapped"

    def test_current_via_eln(self):
        assert compute_status("1.0", {"eln": "1.0", "rawhide": "0.9"}) == "current"

    def test_current_via_rawhide(self):
        assert compute_status("1.0", {"eln": None, "rawhide": "1.0"}) == "current"

    def test_behind(self):
        assert compute_status("2.0", {"eln": "1.0", "rawhide": "1.0"}) == "behind"

    def test_behind_no_eln_or_rawhide(self):
        assert compute_status("1.0", {"eln": None, "rawhide": None}) == "behind"


class TestPackageRowFound:
    def test_has_upstream(self):
        assert package_row_found({"upstream": "1.0", "versions": {}}) is True

    def test_has_distro_version(self):
        assert package_row_found({"upstream": None, "versions": {"eln": "1.0"}}) is True

    def test_nothing(self):
        assert package_row_found({"upstream": None, "versions": {"eln": None}}) is False

    def test_empty_string_version(self):
        assert package_row_found({"upstream": None, "versions": {"eln": ""}}) is False


class TestSummarize:
    def test_counts(self):
        rows = [
            {"status": "current", "mapped": True},
            {"status": "current", "mapped": True},
            {"status": "behind", "mapped": False},
            {"status": "unmapped", "mapped": False},
        ]
        s = summarize(rows)
        assert s == {
            "total": 4,
            "current": 2,
            "behind": 1,
            "unmapped": 1,
            "no_fedora_mapping": 2,
        }


@respx.mock
async def test_build_package_row_resolves_cross_distro_anitya_project(anitya):
    """Fedora miss + any-distro package hit → project id for link."""
    respx.get(
        "https://release-monitoring.org/api/v2/packages/",
        params={"name": "accel-config", "distribution": "Fedora"},
    ).mock(return_value=httpx.Response(200, json={"items": [], "total_items": 0}))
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

    row = await build_package_row("accel-config", anitya, FakeKoji())
    assert row["name"] == "accel-config"
    assert row["mapped"] is False
    assert row["upstream"] == "4.1.9"
    assert row["upstream_source"] == "package_mapping"
    assert row["anitya_project"] == "idxd-config"
    assert row["anitya_project_id"] == 379854
    assert row["status"] == "behind"


@respx.mock
async def test_build_package_row_fedora_mapping_includes_project_id(anitya):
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
                        "version": "8.12.1",
                    }
                ],
                "total_items": 1,
            },
        )
    )

    row = await build_package_row("curl", anitya, FakeKoji())
    assert row["mapped"] is True
    assert row["upstream_source"] == "fedora_mapping"
    assert row["anitya_project"] == "curl"
    assert row["anitya_project_id"] == 381
