"""The path pattern dialect of boundary scopes and hub-only entries."""

import fnmatch
import itertools

import pytest

from devkit_adaptive.utils.patterns import covers, intersects, is_pattern, validate


@pytest.mark.parametrize(
    "entry,pattern",
    [("src", False), ("a:b", False), ("src/*", True), ("a?", True), ("[x]", True), ("docs/**/status.md", True)],
)
def test_an_entry_with_a_glob_character_is_a_pattern(entry, pattern):
    assert is_pattern(entry) is pattern


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
def test_validate_keeps_a_pattern_and_drops_one_trailing_slash():
    assert validate("docs/decisions/materials/*/status.md") == "docs/decisions/materials/*/status.md"
    assert validate("src/*/") == "src/*"
    assert validate("**") == "**"
    assert validate("[]]x") == "[]]x"
    assert validate("[!]a]*") == "[!]a]*"


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
@pytest.mark.parametrize(
    "entry,reason",
    [
        ("", "empty"),
        ("/", "leading /"),
        ("/abs/*", "leading /"),
        ("src\\*", "\\"),
        ("a:*", ":"),
        ("../*", ".. segment"),
        ("src/./*", ". or .. segment"),
        ("src//*", "empty"),
        ("src/*//", "empty"),
        ("src/**x", "whole segment"),
        ("x**/a", "whole segment"),
        ("src/[ab", "closed"),
        ("[!]", "closed"),
    ],
)
def test_validate_refuses_a_malformed_pattern(entry, reason):
    with pytest.raises(ValueError) as refused:
        validate(entry)
    assert reason in str(refused.value)


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
@pytest.mark.parametrize(
    "pattern,path,covered",
    [
        ("src/*/core", "src/a/core", True),
        ("src/*/core", "src/a/core/x.py", True),
        ("src/*/core", "src/a/b/core/x.py", False),
        ("src/*/core", "src/.hidden/core/y", True),
        ("src/*/core", "src/Q/Core/z", False),
        ("src/*/core", "src/a", False),
        ("docs/**/status.md", "docs/status.md", True),
        ("docs/**/status.md", "docs/m/n/status.md", True),
        ("docs/**/status.md", "docs/m/notes.md", False),
        ("docs/decisions/materials/*/status.md", "docs/decisions/materials/m1/status.md", True),
        ("docs/decisions/materials/*/status.md", "docs/decisions/materials/m1/notes.md", False),
        ("src/*.py", "src/a.py", True),
        ("src/*.py", "src/a.pyc", False),
        ("src/?", "src/a/b", True),
        ("src/?", "src/ab", False),
        ("src/[a-c]*", "src/beta", True),
        ("src/[!a-c]*", "src/beta", False),
        ("**", "anything/at/all", True),
        ("**/*.lock", "uv.lock", True),
        ("**/*.lock", "a/b/c.lock", True),
    ],
)
def test_a_pattern_covers_what_it_matches_and_everything_below(pattern, path, covered):
    assert covers(pattern, path) is covered


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope", "CAP-DLV-adaptive-kernel#scope-overlap")
@pytest.mark.parametrize(
    "first,second,overlap",
    [
        ("src/*", "src/a/b", True),
        ("docs/**/status.md", "docs/x", True),
        ("src/*.py", "src/[a-c]*", True),
        ("src/*", ".", True),
        ("src/*.py", "src/*.md", False),
        ("docs/*/status.md", "docs/*/notes.md", False),
        ("src/[a-c]*", "src/[d-f]*", False),
        ("src/[!a-c]*", "src/[a-c]*", False),
        ("src/[!a-c]*", "src/[!d-f]*", True),
        ("src/?", "src/??", False),
        ("src/?*", "src/??", True),
        ("src/a*b", "src/*c", False),
        ("src/a*b", "src/*b*", True),
        ("src/*", "lib/*", False),
        ("**/x", "a/**", True),
        ("a/**/b/c", "a/*/c", True),
        ("a/*/c", "a/*/d", False),
        ("a/**/b/c", "a/*/b", True),
        ("src/*", "src", True),
        ("src/*", "srcx/a", False),
        ("[/]", "x", False),
    ],
)
def test_intersects_is_exact_and_symmetric(first, second, overlap):
    assert intersects(first, second) is overlap
    assert intersects(second, first) is overlap


def _brute_segment_meet(first: str, second: str, alphabet: str) -> bool:
    """Whether a string of up to four characters of ``alphabet`` matches both segment patterns."""
    for length in range(1, 5):
        for chars in itertools.product(alphabet, repeat=length):
            name = "".join(chars)
            if fnmatch.fnmatchcase(name, first) and fnmatch.fnmatchcase(name, second):
                return True
    return False


SEGMENTS = ["*", "a*", "*b", "a?", "?", "[ab]", "[!a]", "[a-c]*", "a*b", "*ab*", "[!ab]?", "b"]


@pytest.mark.parametrize("first,second", list(itertools.combinations_with_replacement(SEGMENTS, 2)))
def test_segment_overlap_agrees_with_fnmatch(first, second):
    assert intersects(first, second) is _brute_segment_meet(first, second, "abcz")
