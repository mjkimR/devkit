"""Scope normalization of literal prefixes and patterns, task IDs, coverage and overlap."""

from pathlib import Path

import pytest
from devkit_core.base.errors import ArgumentError

from devkit_adaptive.features.boundary.services.scope import covered, normalize, overlapping, task_id


@pytest.mark.parametrize(
    "first,second,overlap",
    [
        ("src/a", "src", True),
        ("src", "src/a", True),
        ("src", "src", True),
        (".", "anything", True),
        ("src/a", "src/ab", False),
        ("src-other", "src", False),
        ("a:b", "a:b", True),
    ],
)
@pytest.mark.contract("CAP-DLV-adaptive-kernel#literal-scope", "CAP-DLV-adaptive-kernel#scope-overlap")
def test_overlap_is_on_whole_segments_either_way(first, second, overlap):
    assert bool(overlapping([first], [second])) is overlap
    assert bool(overlapping([second], [first])) is overlap


@pytest.mark.contract("CAP-DLV-adaptive-kernel#literal-scope")
def test_covered_uses_whole_segments():
    assert covered(["src/a"], "src/a/b")
    assert not covered(["src/a"], "src/ab")
    assert covered(["."], "anything/at/all")
    assert not covered([], "src")


@pytest.mark.contract("CAP-DLV-adaptive-kernel#literal-scope")
def test_normalize_keeps_order_and_drops_duplicates(tmp_path: Path):
    root = tmp_path.resolve()
    assert normalize(root, ["src/", "./src", "src/a/../b", "."]) == ["src", "src/b", "."]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#literal-scope")
@pytest.mark.parametrize("value", ["", " ", "..", "../x", "/abs"])
def test_normalize_refuses_empty_or_outside_entries(tmp_path: Path, value):
    with pytest.raises(ArgumentError):
        normalize(tmp_path.resolve(), [value])


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
def test_normalize_keeps_patterns_as_written(tmp_path: Path):
    root = tmp_path.resolve()
    assert normalize(root, ["docs/decisions/materials/*/status.md", "src/", "a?", "[x]", "src/*/", "src/*"]) == [
        "docs/decisions/materials/*/status.md",
        "src",
        "a?",
        "[x]",
        "src/*",
    ]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
@pytest.mark.parametrize("value", ["src/**x", "/abs/*", "../*", "src/./*", "src//*", "src\\*", "a:*", "src/[ab"])
def test_normalize_refuses_an_invalid_pattern(tmp_path: Path, value):
    with pytest.raises(ArgumentError, match=r"scope pattern .* is invalid"):
        normalize(tmp_path.resolve(), [value])


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
def test_covered_matches_a_pattern_or_an_ancestor_directory():
    scope = ["src/*/core", "docs/**/status.md"]
    assert covered(scope, "src/a/core/x.py")
    assert covered(scope, "docs/status.md")
    assert covered(scope, "docs/m/n/status.md")
    assert covered(scope, "src/.hidden/core/y")
    assert not covered(scope, "src/a/b/core/x.py")
    assert not covered(scope, "src/Q/Core/z")


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope", "CAP-DLV-adaptive-kernel#scope-overlap")
def test_overlapping_compares_patterns_with_literals_and_patterns():
    assert overlapping(["src/*", "docs/*/status.md"], ["src/a/b", "docs/*/notes.md", "."]) == [
        ("src/*", "src/a/b"),
        ("src/*", "."),
        ("docs/*/status.md", "."),
    ]


def test_normalize_needs_an_entry(tmp_path: Path):
    with pytest.raises(ArgumentError):
        normalize(tmp_path, [])


@pytest.mark.parametrize(
    "value,valid",
    [
        ("a", True),
        ("a-1", True),
        ("9" * 40, True),
        ("a" * 41, False),
        ("-a", False),
        ("A", False),
        ("a_b", False),
        ("", False),
    ],
)
def test_task_id(value, valid):
    if valid:
        assert task_id(value) == value
    else:
        with pytest.raises(ArgumentError):
            task_id(value)


@pytest.mark.contract("CAP-DLV-adaptive-kernel#literal-scope")
def test_normalize_keeps_a_symlink_as_its_literal_prefix(tmp_path: Path):
    root = tmp_path.resolve()
    (root / "src").mkdir()
    (root / "docs").mkdir()
    (root / "docs/link").symlink_to("../src")
    (root / "out").symlink_to(tmp_path.parent)
    assert normalize(root, ["docs/link", "docs/link/../link/", "out"]) == ["docs/link", "out"]
    with pytest.raises(ArgumentError):
        normalize(root, ["src/../../x"])


def test_normalize_accepts_an_absolute_value_through_a_root_alias(tmp_path: Path):
    root = tmp_path / "real"
    (root / "src").mkdir(parents=True)
    alias = tmp_path / "alias"
    alias.symlink_to(root)
    resolved = root.resolve()
    assert normalize(resolved, [str(alias / "src"), str(alias / "src" / "new")]) == ["src", "src/new"]
    with pytest.raises(ArgumentError):
        normalize(resolved, [str(alias / ".." / "elsewhere")])
