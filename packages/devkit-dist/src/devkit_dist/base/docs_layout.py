"""Placement shared by seed preflight and installed document clients, without importing those clients."""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

from devkit_dist.base.errors import ConfigError

GROUPED = {
    "steering": "reference/background",
    "capabilities": "behavior/capabilities",
    "usecases": "behavior/usecases",
    "ux": "behavior/ux",
    "architecture": "system/architecture",
    "designs": "system/designs",
    "domain": "system/domain",
    "development": "reference/development",
    "operations": "reference/operations",
    "decisions": "decisions/records",
    "materials": "decisions/materials",
    "roadmap": "work/roadmap",
    "proposals": "work/proposals",
    "invariants": "direction/invariants",
}
_PREVIOUS = {value: key for key, value in GROUPED.items()}
_DIRECTION = {"direction/steering", "direction/intents"}


def _split(path: str) -> tuple[str, str]:
    parts = path.split("/")
    if parts[0] != "docs":
        return "", path
    size = 3 if len(parts) >= 3 and parts[1] == "packages" else 1
    if parts[size : size + 1] == ["_archive"]:
        size += 1
    return "/".join(parts[:size]) + "/", "/".join(parts[size:])


# [SHARED: previous_path topic=documents summary="Project a grouped path to its previous kind prefix"]
# [USE_WHEN: "matching a workspace-relative docs path against kind or area grammar"]
# [NOT_WHEN: "opening a physical path or returning its location"]
def previous_path(path: str) -> str:
    """Project only a complete purpose/kind pair at a docs root, preserving archive and package."""
    root, relative = _split(path)
    parts = relative.split("/", 2)
    old = _PREVIOUS.get("/".join(parts[:2]))
    return root + "/".join([old, *parts[2:]]) if root and old else path


def grouped_path(path: str) -> str:
    """The grouped counterpart of a previous docs path."""
    root, relative = _split(path)
    first, slash, suffix = relative.partition("/")
    if not root or first not in GROUPED or (first == "decisions" and suffix.split("/")[0] in ("records", "materials")):
        return path
    return root + GROUPED[first] + slash + suffix


def select_grouped(paths: Iterable[str]) -> bool:
    """Choose on paths relative to one docs root in one revision. Empty roots start grouped."""
    old = new = ""
    for path in paths:
        relative = path.removeprefix("_archive/")
        parts = relative.split("/", 2)
        if len(parts) >= 3 and "/".join(parts[:2]) in _PREVIOUS.keys() | _DIRECTION:
            new = new or path
        elif (
            len(parts) >= 2
            and parts[0] in GROUPED
            and (parts[0] != "decisions" or re.fullmatch(r"[0-9]{4}-[0-9]{2}", parts[1]))
        ):
            old = old or path
        if old and new:
            raise ConfigError(
                f"Conflicting document layouts at {old} and {new}",
                target_files=[old, new],
                fix="Reconcile these paths manually in one layout before writing",
            )
    return not old


def _content(root: Path) -> Iterable[str]:
    if root.is_symlink():
        raise ConfigError(f"Unsafe document root {root}", fix="Replace the symlink with a directory")
    if not root.exists():
        return
    prefixes = set(GROUPED) | {key.split("/")[0] for key in _PREVIOUS} | {"_archive"}
    for item in root.iterdir():
        if item.name not in prefixes:
            continue
        pending = [item]
        while pending:
            entry = pending.pop()
            if entry.is_symlink():
                raise ConfigError(f"Unsafe document path {entry}", fix="Reconcile the symlink before writing")
            if entry.is_dir():
                pending.extend(entry.iterdir())
            else:
                yield entry.relative_to(root).as_posix()


# [SHARED: docs_directory topic=documents summary="Select the physical kind directory of one docs root"]
# [USE_WHEN: "selecting a docs writer or a background provider destination in the current checkout"]
# [NOT_WHEN: "matching paths in a pinned tree or scanning competing locations"]
def docs_directory(root: Path, kind: str) -> str:
    """Return a relative prefix. Pass the physical docs root, including packages/name when applicable."""
    return GROUPED.get(kind, kind) if select_grouped(_content(root)) else kind
