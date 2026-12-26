"""The coverage grammar is anchored, case-sensitive and independent of the filesystem."""

from __future__ import annotations

import pytest

from devkit_docs.features.documents.services.choice_paths import matches, valid_path, valid_pattern


@pytest.mark.parametrize(
    "value",
    [
        "",
        ".",
        "..",
        "/x",
        "C:x",
        "d:/x",
        "x/",
        "x/./z",
        "x//y",
        "x/../z",
        "a**",
        "**x",
        "***",
        "x\\y",
        "?",
        "[a]",
        "x\x00",
        "x\t",
        "x\n",
        "x\x7f",
        "x\x9f",
    ],
)
def test_invalid_patterns_and_files(value: str) -> None:
    assert not valid_pattern(value)
    assert not valid_path(value)


@pytest.mark.parametrize("value", ["**", "dir/**/file", "*", "*a*b*"])
def test_wildcards_only_in_patterns(value: str) -> None:
    assert valid_pattern(value)
    assert not valid_path(value)


@pytest.mark.parametrize(
    ("pattern", "path", "expected"),
    [
        ("**", "dir/.hidden", True),
        ("dir/**", "dir", True),
        ("dir/**/file", "dir/file", True),
        ("dir/**/file", "dir/a/b/file", True),
        ("dir/**/file", "other/dir/file", False),
        ("dir/*", "dir/a/file", False),
        ("dir/*", "dir/.dot", True),
        ("dir/*.py", "dir/.py", True),
        ("dir/*.py", "dir/.PY", False),
        ("**/dir/**/a*b*c", "dir/a/b/dir/abc", True),
        ("**/a+b (ä):file", "dir/a+b (ä):file", True),
    ],
)
def test_match(pattern: str, path: str, expected: bool) -> None:
    assert valid_pattern(pattern)
    assert valid_path(path)
    assert matches(pattern, path) is expected
