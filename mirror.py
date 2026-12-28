# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "packaging>=24.0,<27.0",
# ]
# ///
"""Update xpx-pre-commit to new wheel-backed PyPI releases of xpx.

Gap: `pre-commit/pre-commit-mirror-maker` only generates a single hook without the `xpx` alias,
does not filter prerelease/postrelease/yanked/sdist-only PyPI releases, and does not sync
`README.md` `rev` pins.
Upstream: Modeled on https://github.com/astral-sh/ruff-pre-commit/blob/main/mirror.py
"""

from __future__ import annotations

import json
import re
import subprocess
import tomllib
import urllib.request
from pathlib import Path

from packaging.requirements import Requirement
from packaging.version import InvalidVersion, Version

REPO_ROOT = Path(__file__).parent
PYPI_URL = "https://pypi.org/pypi/xpx/json"


def main() -> None:
    pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    current_version = get_current_version(pyproject)
    target_versions = [v for v in get_wheel_versions() if v > current_version]

    for version in target_versions:
        tag = f"v{version}"
        existing = subprocess.check_output(
            ["git", "tag", "-l", tag], cwd=REPO_ROOT, text=True
        ).strip()
        if existing:
            print(f"Tag {tag} already exists; skipping")
            continue

        paths = update_files(version)
        if subprocess.check_output(["git", "status", "-s"], cwd=REPO_ROOT, text=True).strip():
            subprocess.run(["git", "add", *paths], cwd=REPO_ROOT, check=True)
            subprocess.run(["git", "commit", "-m", f"Mirror: {version}"], cwd=REPO_ROOT, check=True)
            subprocess.run(["git", "tag", "-a", tag, "-m", tag], cwd=REPO_ROOT, check=True)
        else:
            print(f"No change for {tag}")


def get_wheel_versions() -> list[Version]:
    req = urllib.request.Request(PYPI_URL, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"Failed to fetch PyPI metadata: HTTP {response.status}")
        payload = json.load(response)

    versions: list[Version] = []
    for raw_version, files in payload.get("releases", {}).items():
        try:
            parsed = Version(raw_version)
        except InvalidVersion:
            continue
        if parsed.is_prerelease or parsed.is_devrelease or parsed.is_postrelease:
            continue
        has_wheel = any(
            f.get("packagetype") == "bdist_wheel" and not f.get("yanked", False)
            for f in files
        )
        if has_wheel:
            versions.append(parsed)
    return sorted(versions)


def get_current_version(pyproject: dict) -> Version:
    requirements = [Requirement(dep) for dep in pyproject["project"]["dependencies"]]
    requirement = next((r for r in requirements if r.name == "xpx"), None)
    if requirement is None:
        raise RuntimeError("pyproject.toml does not declare an xpx dependency")

    specifiers = list(requirement.specifier)
    if len(specifiers) != 1 or specifiers[0].operator != "==":
        raise RuntimeError(f"xpx dependency must be pinned with ==, got: {requirement}")

    return Version(specifiers[0].version)


def update_files(version: Version) -> tuple[str, ...]:
    pyproject_path = REPO_ROOT / "pyproject.toml"
    pyproject_old = pyproject_path.read_text(encoding="utf-8")
    pyproject_new, count = re.subn(r'"xpx==[^"]+"', f'"xpx=={version}"', pyproject_old)
    if count != 1:
        raise RuntimeError(f"Expected 1 xpx pin in pyproject.toml, replaced {count}")
    pyproject_path.write_text(pyproject_new, encoding="utf-8")

    readme_path = REPO_ROOT / "README.md"
    readme_old = readme_path.read_text(encoding="utf-8")
    readme_new = re.sub(r"rev: v[^\s\"']+", f"rev: v{version}", readme_old)
    readme_new = re.sub(r'rev = "v[^"]+"', f'rev = "v{version}"', readme_new)
    readme_path.write_text(readme_new, encoding="utf-8")

    return ("pyproject.toml", "README.md")


if __name__ == "__main__":
    main()
