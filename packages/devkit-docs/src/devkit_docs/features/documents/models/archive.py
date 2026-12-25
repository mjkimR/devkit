"""The docs-root archive and the logical path (``CAP-DOCS-document-model``, ``ADR-docs-root-archive-placement``).

A docs root is ``docs`` or a namespace's ``docs/packages/<name>``; its archive is ``<root>/_archive/``. The archivable
directories are the Living Spec kind directories and the milestone directory of the kind table (``capabilities``,
``usecases``, ``ux``, ``architecture``, ``designs``, ``domain``, ``operations`` and ``roadmap``).

The *logical path* of ``<root>/_archive/<directory>/<rest>``, for an archivable ``<directory>``, is
``<root>/<directory>/<rest>``; every other path is its own logical path. Layout, kind directory, area, bundle and
entrypoint eligibility are judged on the logical path; reads, returned paths and reported locations keep the physical
path. ``docs/_archive/packages/...`` is never mapped: ``packages`` is not archivable, so a path there never joins a
namespace. These helpers accept any ``docs/packages/<name>``, registered or not, like ``base.layout.unnamespaced``.
"""

from __future__ import annotations

from devkit_docs.features.documents.models.kinds import Kind, definitions

ARCHIVE = "_archive"
_DOCS = "docs"
_PACKAGES = "packages"


def archivable_directories() -> tuple[str, ...]:
    """The directories an archive may hold, in kind-table order: each Living Spec kind's and the milestone's."""
    return tuple(
        row.directory for row in definitions() if row.directory and (row.living_spec or row.kind is Kind.MILESTONE)
    )


def _root_size(parts: list[str]) -> int:
    """The number of leading segments of ``parts`` that form its docs root (1 for ``docs``, 3 for
    ``docs/packages/<name>``), or 0 when ``parts`` lies under no docs root."""
    if not parts or parts[0] != _DOCS:
        return 0
    if len(parts) > 3 and parts[1] == _PACKAGES and parts[2]:
        return 3
    return 1


def _eligible(parts: list[str]) -> bool:
    for row in definitions():
        if not row.directory or not (row.living_spec or row.kind is Kind.MILESTONE):
            continue
        for prefix in (row.directory, row.grouped_directory):
            segments = prefix.split("/")
            size = len(segments)
            if len(parts) > size and parts[:size] == segments and parts[size] != ARCHIVE:
                return True
    return False


def _archived(parts: list[str]) -> int:
    """The docs root size of ``parts`` when it lies in an archivable directory of that root's archive, else 0."""
    size = _root_size(parts)
    if size and len(parts) > size + 2 and parts[size] == ARCHIVE and _eligible(parts[size + 1 :]):
        return size
    return 0


def archive_root(path: str) -> str | None:
    """The docs root whose archive holds ``path`` in an archivable directory (``docs`` or ``docs/packages/<name>``);
    ``None`` for any other path."""
    parts = path.split("/")
    size = _archived(parts)
    return "/".join(parts[:size]) if size else None


def logical_path(path: str) -> str:
    """``<root>/_archive/<directory>/<rest>`` as ``<root>/<directory>/<rest>`` for an archivable ``<directory>``;
    every other path unchanged."""
    parts = path.split("/")
    size = _archived(parts)
    return "/".join(parts[:size] + parts[size + 1 :]) if size else path


def archive_counterpart(path: str) -> str | None:
    """The path across the archive boundary: an archived path's logical path, or the archived path of a path under
    an archivable directory of a docs root; ``None`` for any other path, the legacy milestone archive
    ``<root>/roadmap/_archive/`` included."""
    parts = path.split("/")
    if _archived(parts):
        return logical_path(path)
    size = _root_size(parts)
    if size and len(parts) > size + 1 and _eligible(parts[size:]):
        return "/".join([*parts[:size], ARCHIVE, *parts[size:]])
    return None
