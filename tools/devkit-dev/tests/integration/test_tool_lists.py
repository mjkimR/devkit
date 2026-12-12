"""The literal tool path lists in the root ``pyproject.toml`` name existing paths and cover every workspace member."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest
from devkit_dev.bundle.rules.architecture.rule import workspace_members

ROOT = Path(__file__).resolve().parents[4]
TOOL = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]
LISTS = {
    "ruff namespace-packages": TOOL["ruff"]["namespace-packages"],
    "pyright extraPaths": TOOL["pyright"]["extraPaths"],
    "pytest testpaths": TOOL["pytest"]["ini_options"]["testpaths"],
    "pytest pythonpath": TOOL["pytest"]["ini_options"]["pythonpath"],
}


def _normalized(entries: list[str]) -> set[str]:
    return {Path(entry).as_posix() for entry in entries}


def _members() -> list[Path]:
    patterns = workspace_members(ROOT)
    empty = [pattern for pattern, members in patterns.items() if not members]
    assert patterns and not empty, f"workspace members patterns match no directory: {empty or 'none declared'}"
    return [member.relative_to(ROOT) for members in patterns.values() for member in members]


@pytest.mark.parametrize("name", sorted(LISTS))
def test_every_listed_path_exists(name: str) -> None:
    missing = sorted(entry for entry in LISTS[name] if not (ROOT / entry).exists())
    assert not missing, f"{name} names paths that do not exist: {missing}"


@pytest.mark.parametrize(("name", "folder"), [("pyright extraPaths", "src"), ("pytest testpaths", "tests")])
def test_every_member_folder_is_listed(name: str, folder: str) -> None:
    listed = _normalized(LISTS[name])
    absent = [
        member.as_posix()
        for member in _members()
        if (ROOT / member / folder).is_dir() and (member / folder).as_posix() not in listed
    ]
    assert not absent, f"{name} omits the {folder}/ of members: {absent}"
