"""Workspace-relative POSIX paths that cannot escape their root.

Paths recorded in devkit files (the installation receipt, bundle manifests,
configuration) and paths read from Git are POSIX paths relative to a workspace
root. ``normalize_relpath`` is the single validator for them:

- empty or whitespace-only, ``.`` (after normalization) and values containing
  a NUL character are rejected;
- absolute paths (``/x``) and any ``..`` segment are rejected;
- a backslash is an ordinary file-name character on POSIX and is accepted,
  but a value that would escape its root if backslashes were read as
  separators (``\\x``, ``..\\x``, ``a\\..\\b``) or that starts with a Windows
  drive (``C:``) is rejected, so a recorded value never reads as an escape;
- redundant separators and ``.`` segments are normalized away (``a//./b`` is
  ``a/b``); ``canonical=True`` rejects such values instead.

``display_path`` is the one way a path is shown to a reader: relative to a root when it lies inside it.
"""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath
from typing import overload

from devkit_core.base.errors import UnsafePathError

_DRIVE = re.compile(r"[A-Za-z]:")


# [SHARED: normalize_relpath topic=files summary="Validate a workspace-relative path and return it normalized"]
# [USE_WHEN: "accepting a relative path from a config file, a manifest or an argument"]
# [NOT_WHEN: "opening the file afterwards, where a symlink can still lead outside"]
def normalize_relpath(value: str, *, canonical: bool = False) -> PurePosixPath:
    """Validate a workspace-relative POSIX path and return it normalized.

    Raises ``UnsafePathError`` for the values listed in the module docstring.
    With ``canonical=True`` the value must already be in normalized form
    (``str(result) == value``), as paths written by devkit always are.
    """
    if not isinstance(value, str):
        raise UnsafePathError(f"path must be a string, not {type(value).__name__}")
    if not value.strip():
        raise UnsafePathError("path is empty")
    if "\0" in value:
        raise UnsafePathError(f"path contains a NUL character: {value!r}")
    path = PurePosixPath(value)
    if path.is_absolute():
        raise UnsafePathError(f"path must be relative: {value}")
    if ".." in path.parts:
        raise UnsafePathError(f"path must not contain '..': {value}")
    if "\\" in value:
        as_windows = value.replace("\\", "/")
        if as_windows.startswith("/") or ".." in PurePosixPath(as_windows).parts:
            raise UnsafePathError(f"path escapes its root when backslashes are separators: {value}")
    if _DRIVE.match(value):
        raise UnsafePathError(f"path must not start with a drive: {value}")
    if str(path) == ".":
        raise UnsafePathError(f"path names the root itself: {value}")
    if canonical and str(path) != value:
        raise UnsafePathError(f"path is not in canonical form (expected {path}): {value}")
    return path


# [SHARED: is_safe_relpath topic=files summary="Tell whether a value is an acceptable workspace-relative path"]
# [USE_WHEN: "checking a path value where you report the error in your own words"]
# [NOT_WHEN: "needing the normalized path or the reason of the refusal"]
def is_safe_relpath(value: object, *, canonical: bool = False) -> bool:
    """Whether ``normalize_relpath`` accepts ``value``."""
    try:
        normalize_relpath(value, canonical=canonical)  # type: ignore[arg-type]
    except UnsafePathError:
        return False
    return True


# [SHARED: resolve_within topic=files summary="Resolve a relative path below a root, refusing symlink escapes"]
# [USE_WHEN: "opening or writing a file that a user or config names below a directory"]
# [NOT_WHEN: "checking only the spelling of a path"]
def resolve_within(root: Path, rel: str | PurePosixPath) -> Path:
    """Resolve ``rel`` under ``root``, following symlinks, and refuse results outside ``root``.

    ``rel`` is validated with ``normalize_relpath`` first. The returned path is
    fully resolved (symlinks followed; components that do not exist yet are
    kept as given). Raises ``UnsafePathError`` when the resolved path is not
    ``root`` itself or inside it, as when a symlink points elsewhere, or when
    it cannot be resolved (a symlink loop, an unreadable directory).
    """
    relative = normalize_relpath(rel if isinstance(rel, str) else rel.as_posix())
    try:
        base = root.resolve()
        resolved = base.joinpath(*relative.parts).resolve()
    except (RuntimeError, OSError) as exc:  # Python 3.12 raises RuntimeError for a symlink loop
        raise UnsafePathError(f"path cannot be resolved: {relative}: {exc}") from exc
    if not resolved.is_relative_to(base):
        raise UnsafePathError(f"path resolves outside {base}: {relative}")
    return resolved


# [SHARED: display_path topic=files summary="Show a path relative to a root in a message"]
# [USE_WHEN: "naming a file in output, an error or a report"]
# [NOT_WHEN: "deciding whether a path lies inside a directory for safety"]
@overload
def display_path(path: Path, root: Path | None) -> str: ...
@overload
def display_path(path: None, root: Path | None) -> None: ...
@overload
def display_path(path: Path | None, root: Path | None) -> str | None: ...
def display_path(path: Path | None, root: Path | None) -> str | None:
    """``path`` as a message shows it: relative to ``root`` in POSIX form when it lies inside it (``.`` for ``root``
    itself), else ``path.as_posix()``; ``None`` for no path.

    The comparison is lexical (``Path.is_relative_to``): neither path is resolved, so a caller that compares resolved
    paths resolves both first. Without a ``root`` every path is shown whole.
    """
    if path is None:
        return None
    if root is not None and path.is_relative_to(root):
        return path.relative_to(root).as_posix()
    return path.as_posix()
