"""The consumer workspace as devkit sees it: well-known paths, file snapshots and path safety.

Every workspace-relative path devkit reads or writes goes through
``checked_path`` (canonical relative POSIX via ``devkit_core.core.paths``, no
backslash, no symlinked component, a regular file if it exists).
``project_path`` adds the paths a transaction may never write;
``owned_path`` narrows that to what the receipt's ``files`` map may own.
"""

from __future__ import annotations

import os
import stat
from collections.abc import Iterable
from pathlib import Path

from devkit_core.base.errors import UnsafePathError
from devkit_core.core.paths import normalize_relpath

from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import UnsafeWorkspaceError
from devkit_dist.features.distribution.models.layout import Layout
from devkit_dist.features.distribution.models.settings import NATIVE_DIRS
from devkit_dist.features.project.repositories.receipt import (
    AGENTS_FILE,
    CONFIG_PATH,
    OVERRIDES_PATH,
)

TRANSIENT = ".devkit/transient"
JOURNAL = f"{TRANSIENT}/sync-journal.json"
LOCK = f"{TRANSIENT}/lock"
# The installed bundles this clone has already been told about (``BUNDLE_UNSELECTED`` reports each once).
SEEN_BUNDLES = f"{TRANSIENT}/seen-bundles.json"
# The signature of every file this clone's last sync left in place. The receipt is committed but the files it records
# are Git-ignored, so after a pull that moves the receipt an untouched file differs from it; this local record tells
# such a stale file from a hand edit.
DEPLOYED = f"{TRANSIENT}/deployed.json"
# Ignores the generated parts of ``.devkit/``; written by a sync when absent, then project-owned.
DEVKIT_GITIGNORE = ".devkit/.gitignore"
DEVKIT_GITIGNORE_TEXT = """\
# Written by devkit sync when missing; only /config.local.toml is managed afterwards.
# Generated content: `devkit sync` rebuilds it from the installed packages.
/managed/
/transient/
"""
# Pristine upstream copies taken when an override is created or accepted, for ``override diff``.
BASELINE = f"{OVERRIDES_PATH}/.baseline"

# The workspace installation: ``.devkit/`` and the repository's agent directories (``GLOBAL_LAYOUT`` is the other).
WORKSPACE_LAYOUT = Layout(".devkit", NATIVE_DIRS, frozenset({SEEN_BUNDLES, AGENTS_FILE, DEVKIT_GITIGNORE}))
# Destinations the receipt may own: devkit's managed cache and native agent projections.
OWNED_PREFIXES = WORKSPACE_LAYOUT.owned_prefixes
# Installation metadata the receipt can never own.
METADATA = WORKSPACE_LAYOUT.metadata


def _unlinked_path(root: Path, name: str) -> Path:
    """``root / name`` for a canonical relative path without backslashes or symlinked components, of any type."""
    try:
        rel = normalize_relpath(name, canonical=True)
    except UnsafePathError as exc:
        raise UnsafeWorkspaceError(f"unsafe deployment path: {name}", target_files=[name]) from exc
    if "\\" in name:
        raise UnsafeWorkspaceError(f"unsafe deployment path: {name}", target_files=[name])
    path = root
    for part in rel.parts:
        path /= part
        try:
            mode = path.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            break  # nothing below a missing component exists, so no deeper one is a symlink
        except (OSError, ValueError):
            # Any other failure: what ``Path.is_symlink`` answers, or raises, for it.
            if path.is_symlink():
                raise UnsafeWorkspaceError(f"deployment symlink: {name}", target_files=[name]) from None
            continue
        if stat.S_ISLNK(mode):
            raise UnsafeWorkspaceError(f"deployment symlink: {name}", target_files=[name])
        if not stat.S_ISDIR(mode):
            break  # below a file, every deeper lookup fails with ENOTDIR
    return root.joinpath(*rel.parts)


def checked_path(root: Path, name: str) -> Path:
    """``root / name`` for a canonical relative path without backslashes or symlinked components."""
    path = _unlinked_path(root, name)
    if path.exists() and not path.is_file():
        raise UnsafeWorkspaceError(f"nonregular deployment path: {name}", target_files=[name])
    return path


def directory_at(root: Path, name: str, layout: Layout = WORKSPACE_LAYOUT) -> bool:
    """Whether an owned destination ``name`` (no symlinked component) is a directory, which a file written there
    replaces only once the same transaction has emptied it (``transaction.require_writable``)."""
    return owned_prefix(name, layout) is not None and _unlinked_path(root, name).is_dir()


def project_path(root: Path, name: str) -> Path:
    """A workspace-relative path devkit may read or write in a transaction.

    Besides owned destinations this admits seeded targets anywhere in the
    project except Git's own directory and devkit's project-authored files,
    compared case-insensitively so a case-insensitive file system cannot be
    used to reach them. Receipt ownership is narrower; see ``owned_path``.
    """
    folded = name.casefold()
    if (
        folded.split("/", 1)[0] == ".git"
        or (folded == CONFIG_PATH.casefold() and name != CONFIG_PATH)
        or folded.startswith(OVERRIDES_PATH.casefold() + "/")
    ):
        raise UnsafeWorkspaceError(f"unsafe deployment path: {name}", target_files=[name])
    return checked_path(root, name)


def owned_path(root: Path, name: str, layout: Layout = WORKSPACE_LAYOUT) -> Path:
    """A path the receipt's ``files`` map may own: managed cache or agent projection."""
    if name in layout.metadata or not name.startswith(layout.owned_prefixes):
        raise UnsafeWorkspaceError(f"unsafe deployment path: {name}", target_files=[name])
    return project_path(root, name)


def owned_prefix(name: str, layout: Layout = WORKSPACE_LAYOUT) -> str | None:
    return next((prefix for prefix in layout.owned_prefixes if name.startswith(prefix)), None)


def linked_components(root: Path, names: Iterable[str]) -> list[str]:
    """Every symlinked component of the relative ``names`` below ``root``, each once, sorted.

    Unlike ``checked_path``, which stops at the first link, this names them all, for a refusal that lists every path
    to fix at once. The walk of a name ends at its first missing or non-directory component, or at its first link.
    """
    linked: set[str] = set()
    for name in names:
        path = root
        parts: list[str] = []
        for part in name.split("/"):
            path /= part
            parts.append(part)
            try:
                mode = path.lstat().st_mode
            except OSError:
                break
            if stat.S_ISLNK(mode):
                linked.add("/".join(parts))
                break
            if not stat.S_ISDIR(mode):
                break
    return sorted(linked)


def snapshot(root: Path, name: str) -> Content | None:
    path = project_path(root, name)
    if not path.exists():
        return None
    return Content(path.read_bytes(), stat.S_IMODE(path.stat().st_mode))


def occupied(root: Path, name: str) -> bool:
    """Whether anything is at ``name``: a file, a directory or a symlink (dangling too), never read or checked.

    For project-owned paths devkit only needs to know are there, such as a seeded file after its first write.
    """
    return os.path.lexists(root / name)
