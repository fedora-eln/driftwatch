from pathlib import Path


def _read_names(path: Path) -> list[str]:
    if not path.is_file():
        return []
    names: list[str] = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        names.append(line)
    return names


def load_package_names(packages_file: Path, ignore_file: Path) -> list[str]:
    ignored = set(_read_names(ignore_file))
    return [n for n in _read_names(packages_file) if n not in ignored]
