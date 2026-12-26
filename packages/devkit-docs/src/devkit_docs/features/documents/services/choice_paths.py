"""Literal files and declared Intent coverage in the current document snapshot."""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from fnmatch import fnmatchcase

from devkit_core.base.errors import UnsafePathError
from devkit_core.core.frontmatter import parse
from devkit_core.core.paths import normalize_relpath

from devkit_docs.base.layout import anchor_of
from devkit_docs.features.documents.models.namespace import GLOBAL, Namespace
from devkit_docs.features.documents.repositories.index import DocumentIndex
from devkit_docs.utils.paths import covers

_FORBIDDEN = re.compile(r"[\x00-\x1f\x7f-\x9f\\?\[\]]")


def valid_pattern(value: str) -> bool:
    try:
        parts = normalize_relpath(value, canonical=True).parts
    except UnsafePathError:
        return False
    return not _FORBIDDEN.search(value) and all("**" not in part or part == "**" for part in parts)


def valid_path(value: str) -> bool:
    """A command input is already canonical and contains no wildcard."""
    return valid_pattern(value) and "*" not in value


def matches(pattern: str, path: str) -> bool:
    """Track consumed segments. A globstar can advance from the first reachable point to any later one."""
    parts = path.split("/")
    positions = {0}
    for segment in pattern.split("/"):
        if segment == "**":
            positions = set(range(min(positions), len(parts) + 1))
        else:
            positions = {i + 1 for i in positions if i < len(parts) and fnmatchcase(parts[i], segment)}
        if not positions:
            return False
    return len(parts) in positions


class Membership:
    """Resolve literal paths, including unindexed support files, without opening files on disk."""

    def __init__(self, index: DocumentIndex, namespaces: Sequence[Namespace]) -> None:
        self.namespaces = sorted(namespaces, key=lambda entry: len(entry.path), reverse=True)
        self.names = {entry.name for entry in namespaces}
        self.anchors = {doc.path: doc.frontmatter.get("namespace") for doc in index.documents}

    def root(self, path: str) -> str:
        for entry in self.namespaces:
            if covers(entry.docs, path):
                return entry.name
        if anchor := anchor_of(path):
            name = self.anchors.get(anchor)
            return name if isinstance(name, str) and name in self.names else GLOBAL
        if covers("docs", path) or covers("specs", path):
            return GLOBAL
        return next((entry.name for entry in self.namespaces if covers(entry.path, path)), GLOBAL)


@dataclass(frozen=True)
class Hit:
    root: str
    index: int
    pattern: str
    file: str


def coverage(
    text: str, source: str, namespace: str, files: dict[str, str], warn: Callable[[str, str], None]
) -> list[Hit]:
    """Check all visible declarations, preserving valid siblings and original YAML item positions."""
    header = parse(text).data or {}
    if "paths" not in header:
        return []
    patterns = header["paths"]
    if not isinstance(patterns, list) or not patterns:
        warn(source, "paths must be a nonempty list of workspace-relative patterns")
        return []
    result = []
    for index, pattern in enumerate(patterns):
        if not isinstance(pattern, str) or not valid_pattern(pattern):
            warn(source, f"invalid workspace-relative pattern at paths[{index}]")
            continue
        for path, root in files.items():
            if namespace in {GLOBAL, root} and matches(pattern, path):
                result.append(Hit(root, index, pattern, path))
    return result
