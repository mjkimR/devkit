"""Placement shared by seed preflight and installed document clients, without importing those clients."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from devkit_dist.base.errors import ConfigError

GUIDE_PATHS = (
    "docs/behavior/capabilities/README.md",
    "docs/behavior/usecases/README.md",
    "docs/behavior/ux/README.md",
    "docs/direction/decisions/README.md",
    "docs/reference/materials/README.md",
    "docs/system/architecture/README.md",
)


def render_guide(path: str, body: bytes) -> bytes:
    """Bind a fixed guide to its destination so sync can recognize an unchanged older copy."""
    if path not in GUIDE_PATHS:
        raise ValueError(f"Unknown guide destination: {path}")
    digest = hashlib.sha256(path.encode() + b"\0" + body).hexdigest()
    return (
        f"<!-- devkit-docs managed guide sha256={digest} -->\n"
        "> Managed by devkit-docs. Keep project notes in `LOCAL.md` beside this file. "
        "Read it when present. Do not edit this guide.\n\n"
    ).encode() + body


def is_managed_guide(path: str, data: bytes) -> bool:
    """An edited guide, including its ownership notice, must survive a sync conflict."""
    _, separator, body = data.partition(b"\n\n")
    return bool(separator) and data == render_guide(path, body)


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
    "decisions": "direction/decisions",
    "materials": "reference/materials",
    "roadmap": "work/roadmap",
    "proposals": "work/proposals",
    "invariants": "direction/invariants",
}
_PREVIOUS = {value: key for key, value in GROUPED.items()}
_DECISION_MONTH = re.compile(r"[0-9]{4}-[0-9]{2}")
_NESTED_ARCHIVE = "work/roadmap/_archive"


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


# [SHARED: grouped_path topic=documents summary="Map a previous physical kind prefix to its grouped counterpart"]
# [USE_WHEN: "matching a historical relocation or mapping a known prior path to the grouped layout"]
# [NOT_WHEN: "preparing a write to a live docs root"]
def grouped_path(path: str) -> str:
    """The grouped counterpart of a previous docs path."""
    root, relative = _split(path)
    if root and not root.endswith("/_archive/"):
        for previous in ("roadmap/_archive/", "work/roadmap/_archive/"):
            if relative.startswith(previous):
                return root + "_archive/work/roadmap/" + relative.removeprefix(previous)
    first, slash, suffix = relative.partition("/")
    if not root or first not in GROUPED:
        return path
    return root + GROUPED[first] + slash + suffix


def is_previous_directory(path: str) -> bool:
    """Whether a live context directory falls under a prefix checked by check_docs_root."""
    root, relative = _split(path)
    if not root:
        return False
    first, _, suffix = relative.partition("/")
    if first == "decisions":
        return _DECISION_MONTH.fullmatch(suffix.partition("/")[0]) is not None
    return first in GROUPED or (not root.endswith("/_archive/") and (relative + "/").startswith(_NESTED_ARCHIVE + "/"))


def _first_file(path: Path) -> Path | None:
    """Empty leftovers are harmless. Never follow a link while checking previous locations."""
    if path.is_symlink():
        return path
    if not path.is_dir():
        return path if path.exists() else None
    for child in sorted(path.iterdir()):
        if (found := _first_file(child)) is not None:
            return found
    return None


def _directory(path: Path) -> None:
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise ConfigError(f"Unsafe document path {path}", fix="Replace the conflicting entry with a directory")


# [SHARED: check_docs_root topic=documents summary="Refuse document writes when a project or package still has old files"]
# [USE_WHEN: "preparing a dependent document write in one physical docs root"]
# [NOT_WHEN: "reading documents or matching paths in a pinned tree"]
def check_docs_root(root: Path) -> None:
    """Check the old kind prefixes only. Never descend into current documents or other roots."""
    if root.parent.name == "packages":
        _directory(root.parent.parent)
        _directory(root.parent)
    _directory(root)
    archive = root / "_archive"
    _directory(archive)
    for group in sorted({path.split("/")[0] for path in GROUPED.values()}):
        _directory(root / group)
    for directory in GROUPED.values():
        _directory(root / directory)
    previous = [root / _NESTED_ARCHIVE]
    for base in (root, archive):
        previous.extend(base / kind for kind in GROUPED if kind != "decisions")
        decisions = base / "decisions"
        _directory(decisions)
        if decisions.is_dir():
            previous.extend(path for path in decisions.iterdir() if _DECISION_MONTH.fullmatch(path.name))
    for prefix in sorted(previous):
        if (file := _first_file(prefix)) is not None:
            relative = file.relative_to(root).as_posix()
            target = root / grouped_path("docs/" + relative).removeprefix("docs/")
            raise ConfigError(
                f"Old document path {file}",
                target_files=[str(file)],
                fix=f"Move it manually to {target} without overwriting existing files, then retry",
            )
