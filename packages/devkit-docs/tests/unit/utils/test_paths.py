from __future__ import annotations

import pytest

from devkit_docs.base.errors import EntrypointsPathError
from devkit_docs.utils.paths import covers, normalize, overlaps


@pytest.mark.parametrize(
    ("value", "expected"),
    [("src/", "src"), ("./src/main.go", "src/main.go"), (".", "."), ("a//b/./c", "a/b/c"), ("src dir/", "src dir")],
)
def test_normalize(value: str, expected: str) -> None:
    assert normalize(value) == expected


@pytest.mark.parametrize("value", ["", "  ", "/src", "../src", "a/../b", "src/*", "a?b", "[x]", "C:x", "a\\b", "a\nb"])
def test_normalize_rejects(value: str) -> None:
    with pytest.raises(EntrypointsPathError) as raised:
        normalize(value)
    assert raised.value.code == "DOCS_ENTRYPOINTS_PATH_INVALID"


def test_covers_and_overlaps_compare_whole_segments() -> None:
    assert covers("src", "src/a.py") and covers(".", "x") and covers("src", "src")
    assert not covers("src/a", "src/ab")
    assert overlaps("src/", "src/a/b.py") and overlaps("src/a/b.py", "./src") and not overlaps("src/*", "src")
