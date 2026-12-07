import json

import pytest

from backend.services.report_cache import (
    _edit_distance_le1,
    find_package,
    load_report_cache,
    query_packages,
    save_report_cache,
    suggest_packages,
    upsert_package,
)


def _make_cache(names, *, status="current", mapped=True):
    return {
        "generated_at": "2026-01-01T00:00:00Z",
        "packages_source": None,
        "columns": [],
        "packages": [
            {
                "name": n,
                "upstream": "1.0",
                "mapped": mapped,
                "versions": {},
                "status": status,
            }
            for n in names
        ],
        "summary": {
            "total": len(names),
            "current": len(names),
            "behind": 0,
            "unmapped": 0,
            "no_fedora_mapping": 0 if mapped else len(names),
        },
    }


class TestFindPackage:
    def test_found(self):
        data = _make_cache(["curl", "wget"])
        assert find_package(data, "curl")["name"] == "curl"

    def test_case_insensitive(self):
        data = _make_cache(["curl"])
        assert find_package(data, "CURL")["name"] == "curl"

    def test_not_found(self):
        assert find_package(_make_cache(["curl"]), "wget") is None


class TestUpsertPackage:
    def test_inserts_new(self):
        data = _make_cache(["curl"])
        row = {"name": "wget", "upstream": "2.0", "mapped": True, "versions": {}, "status": "current"}
        result = upsert_package(data, row)
        names = [p["name"] for p in result["packages"]]
        assert names == ["curl", "wget"]
        assert result["summary"]["total"] == 2

    def test_replaces_existing(self):
        data = _make_cache(["curl"])
        row = {"name": "curl", "upstream": "9.0", "mapped": True, "versions": {}, "status": "behind"}
        result = upsert_package(data, row)
        assert len(result["packages"]) == 1
        assert result["packages"][0]["upstream"] == "9.0"
        assert result["summary"]["behind"] == 1


class TestQueryPackages:
    def test_pagination(self):
        data = _make_cache(["a", "b", "c", "d", "e"])
        page = query_packages(data, offset=1, limit=2)
        assert [p["name"] for p in page["packages"]] == ["b", "c"]
        assert page["total"] == 5
        assert page["has_more"] is True

    def test_last_page(self):
        data = _make_cache(["a", "b", "c"])
        page = query_packages(data, offset=2, limit=2)
        assert [p["name"] for p in page["packages"]] == ["c"]
        assert page["has_more"] is False

    def test_search(self):
        data = _make_cache(["curl", "libcurl", "wget"])
        page = query_packages(data, q="curl")
        assert [p["name"] for p in page["packages"]] == ["curl", "libcurl"]
        assert page["total"] == 2

    def test_empty_cache(self):
        page = query_packages({"packages": []}, offset=0, limit=10)
        assert page["packages"] == []
        assert page["total"] == 0

    def test_mapped_false_filter(self):
        data = {
            "generated_at": "2026-01-01T00:00:00Z",
            "packages": [
                {"name": "curl", "mapped": True, "status": "current", "upstream": "1", "versions": {}},
                {
                    "name": "accel-config",
                    "mapped": False,
                    "status": "behind",
                    "upstream": "4.1.9",
                    "versions": {},
                },
                {
                    "name": "zip",
                    "mapped": False,
                    "status": "unmapped",
                    "upstream": None,
                    "versions": {},
                },
            ],
            "summary": {},
        }
        page = query_packages(data, mapped=False, limit=30)
        assert [p["name"] for p in page["packages"]] == ["accel-config", "zip"]
        assert page["total"] == 2

    def test_mapped_filter_with_search(self):
        data = {
            "generated_at": "2026-01-01T00:00:00Z",
            "packages": [
                {"name": "accel-config", "mapped": False, "status": "unmapped", "upstream": None, "versions": {}},
                {"name": "curl", "mapped": True, "status": "current", "upstream": "1", "versions": {}},
                {"name": "libaccel", "mapped": False, "status": "unmapped", "upstream": None, "versions": {}},
            ],
            "summary": {},
        }
        page = query_packages(data, mapped=False, q="accel")
        assert [p["name"] for p in page["packages"]] == ["accel-config", "libaccel"]

    def test_status_filter(self):
        data = {
            "generated_at": "2026-01-01T00:00:00Z",
            "packages": [
                {"name": "a", "mapped": True, "status": "current", "upstream": "1", "versions": {}},
                {"name": "b", "mapped": True, "status": "behind", "upstream": "2", "versions": {}},
                {"name": "c", "mapped": True, "status": "current", "upstream": "1", "versions": {}},
            ],
            "summary": {},
        }
        page = query_packages(data, status="behind")
        assert [p["name"] for p in page["packages"]] == ["b"]
        assert page["total"] == 1


class TestSuggestPackages:
    def test_exact_first(self):
        data = _make_cache(["curl-devel", "curl", "libcurl"])
        results = suggest_packages(data, "curl")
        assert results[0]["name"] == "curl"

    def test_prefix_before_contains(self):
        data = _make_cache(["libcurl", "curl-devel"])
        results = suggest_packages(data, "curl")
        assert results[0]["name"] == "curl-devel"
        assert results[1]["name"] == "libcurl"

    def test_empty_query(self):
        assert suggest_packages(_make_cache(["curl"]), "") == []
        assert suggest_packages(_make_cache(["curl"]), "   ") == []

    def test_limit(self):
        names = [f"pkg-{i}" for i in range(20)]
        data = _make_cache(names)
        assert len(suggest_packages(data, "pkg", limit=5)) == 5

    def test_fuzzy_match(self):
        data = _make_cache(["java-11-openjdk", "javascript"])
        results = suggest_packages(data, "jave")
        names = [r["name"] for r in results]
        assert "java-11-openjdk" in names or "javascript" in names


class TestEditDistanceLE1:
    @pytest.mark.parametrize(
        "a,b,expected",
        [
            ("abc", "abc", True),  # equal
            ("abc", "ab", True),  # deletion
            ("ab", "abc", True),  # insertion
            ("abc", "axc", True),  # substitution
            ("abc", "xyz", False),  # too far
            ("abc", "a", False),  # len diff > 1
            ("", "", True),
            ("a", "", True),
            ("", "a", True),
        ],
    )
    def test_cases(self, a, b, expected):
        assert _edit_distance_le1(a, b) is expected


class TestSaveAndLoadReportCache:
    def test_round_trip(self, tmp_path):
        path = tmp_path / "cache.json"
        data = _make_cache(["wget", "curl"])  # deliberately unsorted
        save_report_cache(path, data)

        loaded = load_report_cache(path)
        names = [p["name"] for p in loaded["packages"]]
        assert names == ["curl", "wget"]  # sorted
        assert loaded["summary"]["total"] == 2
        assert loaded["summary"]["no_fedora_mapping"] == 0

    def test_load_recomputes_no_fedora_mapping(self, tmp_path):
        path = tmp_path / "cache.json"
        raw = _make_cache(["curl", "accel-config"])
        raw["packages"][1]["mapped"] = False
        path.write_text(json.dumps(raw))
        loaded = load_report_cache(path)
        assert loaded["summary"]["no_fedora_mapping"] == 1

    def test_missing_file(self, tmp_path):
        loaded = load_report_cache(tmp_path / "nope.json")
        assert loaded["packages"] == []

    def test_atomic_write(self, tmp_path):
        path = tmp_path / "cache.json"
        save_report_cache(path, _make_cache(["curl"]))
        assert path.exists()
        assert not path.with_suffix(".json.tmp").exists()
