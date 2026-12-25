"""Shared workspace layout contracts for delivery units: where proposals and spec bundles live and how a slug names
them."""

import posixpath
import re
from pathlib import Path
from typing import Protocol, Self

from devkit_core.base.errors import ArgumentError
from devkit_dist.base.docs_layout import docs_directory, grouped_path, select_grouped
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT
from devkit_docs.base.layout import PROPOSAL_FILE, PROPOSALS

PROPOSAL_UNIT = re.compile(r"(?:.+/)?docs/(?:work/)?proposals/PROP-(?P<slug>[^/]+)")
SPEC_UNIT = re.compile(r"(?:.+/)?specs/\d{4}-\d{2}/\d{8}-(?P<slug>[^/]+)")
PROPOSAL_ROOTS = (PROPOSALS, grouped_path(PROPOSALS))


class TreePath(Protocol):
    """A path of the workspace tree or of a pinned Git tree: joined with ``/``, and asked whether it is a directory."""

    def __truediv__(self, value: str, /) -> Self: ...
    def is_dir(self) -> bool: ...
    def is_file(self) -> bool: ...


# [SHARED: proposal_unit topic=documents summary="Find the physical proposal directory of a slug"]
# [USE_WHEN: "selecting a proposal directory for a checkout or source reader"]
# [NOT_WHEN: "looking for competing or abandoned directories in both layouts"]
def proposal_unit(root: TreePath, slug: str) -> str:
    """Select the checkout's layout before writes. Source readers only inspect their own tree."""
    if isinstance(root, Path):
        directory = f"docs/{docs_directory(root / 'docs', 'proposals')}"
    else:
        # ReaderPath also wraps a checkout for scope collection. Empty leftovers cannot select its layout.
        paths = (
            path.removeprefix("docs/")
            for prefix in PROPOSAL_ROOTS
            for path in (f"{prefix}/PROP-{slug}/{PROPOSAL_FILE}", f"{prefix}/PROP-{slug}.md")
            if (root / path).is_file()
        )
        directory = grouped_path(PROPOSALS) if select_grouped(paths) else PROPOSALS
    return f"{directory}/PROP-{slug}"


# [SHARED: proposal_anchor topic=documents summary="Locate the main file of a proposal, bundle or single file"]
# [USE_WHEN: "opening a proposal by its slug"]
# [NOT_WHEN: "locating a file inside a spec bundle"]
def proposal_anchor[P: TreePath](root: P, slug: str) -> P:
    """The selected proposal bundle's ``proposal.md`` or, without its directory, the single-file proposal.

    The anchor is not checked for existence: each caller raises its own not-found error. A bundle anchor is named
    ``proposal.md`` (``PROPOSAL_FILE``), a single-file one never is.
    """
    unit = proposal_unit(root, slug)
    bundle = root / unit
    return bundle / PROPOSAL_FILE if bundle.is_dir() else root / f"{unit}.md"


def spec_bundle_dir(root: Path, value: str) -> str:
    """The workspace-relative form of ``--spec`` (absolute, or relative to the workspace root); ``ArgumentError``
    when it names no directory inside the workspace. Existence is the caller's check."""
    path = Path(value)
    absolute = path.resolve() if path.is_absolute() else Path(posixpath.normpath((root / path).as_posix()))
    try:
        relative = absolute.relative_to(root).as_posix()
    except ValueError:
        relative = ""
    if not relative or relative == ".":
        raise ArgumentError(
            f"--spec {value}: not a directory inside the workspace",
            target_files=["--spec"],
            fix=f"Pass the spec bundle directory relative to the workspace root ({DEVKIT} docs list spec --history lists them)",
        )
    return relative


def is_spec_dir(name: str, slug: str) -> bool:
    """Whether the directory ``name`` is the spec bundle of ``slug``: exactly ``<YYYYMMDD>-<slug>``.

    ``cleanup`` never claims ``20261001-hook-cleanup``.
    """
    return re.fullmatch(rf"\d{{8}}-{re.escape(slug)}", name) is not None
