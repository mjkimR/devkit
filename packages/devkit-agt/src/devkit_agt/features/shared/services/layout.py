"""How the files of a package are named and grouped in the map."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from pathlib import PurePosixPath

from devkit_agt.features.shared.models.listing import Module

_TEST_DIRECTORIES = frozenset({"tests", "test"})


def is_test_file(path: str) -> bool:
    """Whether a Python file is a test or a test helper by its name or directory."""
    pure = PurePosixPath(path)
    return (
        not _TEST_DIRECTORIES.isdisjoint(pure.parts[:-1])
        or pure.name == "conftest.py"
        or pure.name.startswith("test_")
        or pure.name.endswith("_test.py")
    )


def source_base(files: Iterable[str]) -> str:
    """The directory below the package that its file names are relative to: ``src/<name>`` when every Python file lies in
    one directory of ``src/``, ``src`` when they lie in several, else ``.``."""
    listed = list(files)
    below = [PurePosixPath(path).parts for path in listed if path.startswith("src/")]
    if not below or len(below) < len(listed):
        return "."
    names = {parts[1] if len(parts) > 2 else "" for parts in below}
    return f"src/{names.pop()}" if len(names) == 1 and "" not in names else "src"


def group_of(path: str) -> str:
    """The feature of a file (``.../features/<name>``), else its first directory, below ``src/<name>`` if it lies there,
    else ``.``."""
    parts = PurePosixPath(path).parts[:-1]
    if "features" in parts[:-1]:
        return "/".join(parts[: parts.index("features") + 2])
    if parts[:1] == ("src",):
        return "/".join(parts[:3])
    return parts[0] if parts else "."


def counts(modules: Iterable[Module], below: str = ".") -> tuple[tuple[str, int], ...]:
    """The number of functions per group, sorted by name; under the directory ``below``, per directory in it."""
    found: Counter[str] = Counter()
    for module in modules:
        if below == ".":
            group = group_of(module.path)
        else:
            rest = PurePosixPath(module.path).relative_to(below).parts
            group = f"{below}/{rest[0]}" if len(rest) > 1 else below
        found[group] += len(module.functions)
    return tuple(sorted((group, count) for group, count in found.items() if count))
