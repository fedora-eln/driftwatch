from pathlib import Path

from backend.services.packages import load_package_names, parse_package_names, write_packages_file


class TestParsePackageNames:
    def test_basic(self):
        assert parse_package_names("curl\nwget\n") == ["curl", "wget"]

    def test_skips_comments_and_blanks(self):
        text = "# header\n\ncurl\n  \n# ignored\nwget\n"
        assert parse_package_names(text) == ["curl", "wget"]

    def test_deduplicates(self):
        assert parse_package_names("curl\nwget\ncurl\n") == ["curl", "wget"]

    def test_strips_whitespace(self):
        assert parse_package_names("  curl  \n  wget  \n") == ["curl", "wget"]

    def test_empty_string(self):
        assert parse_package_names("") == []


class TestLoadPackageNames:
    def test_filters_ignored(self, tmp_path):
        pkg = tmp_path / "packages.txt"
        ign = tmp_path / "ignore.txt"
        pkg.write_text("curl\nwget\nbash\n")
        ign.write_text("wget\n")
        assert load_package_names(pkg, ign) == ["curl", "bash"]

    def test_missing_ignore_file(self, tmp_path):
        pkg = tmp_path / "packages.txt"
        pkg.write_text("curl\nwget\n")
        assert load_package_names(pkg, tmp_path / "nope.txt") == ["curl", "wget"]

    def test_missing_packages_file(self, tmp_path):
        assert load_package_names(tmp_path / "nope.txt", tmp_path / "nope2.txt") == []


class TestWritePackagesFile:
    def test_writes_header_and_names(self, tmp_path):
        p = tmp_path / "sub" / "packages.txt"
        write_packages_file(p, ["curl", "wget"], "https://example.com")
        text = p.read_text()
        assert "# ELN source packages" in text
        assert "Source: https://example.com" in text
        assert "Count: 2" in text
        assert "curl\nwget\n" in text
