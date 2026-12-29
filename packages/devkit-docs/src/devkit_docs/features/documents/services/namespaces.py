"""Document namespaces: the packages of a monorepo, each with its own Living Spec under ``docs/packages/<name>/``.

A namespace narrows what browsing shows, never what exists: IDs, ``resolve``, ``refs`` and the reference rules stay
repository-wide. Every document belongs to one namespace:

- a document under ``docs/packages/<name>/`` belongs to ``<name>``;
- the files of a spec bundle (``specs/<YYYY-MM>/<bundle>/...``) or a proposal bundle
  (``docs/work/proposals/PROP-<slug>/...``) belong to the namespace their ``spec.md`` or ``proposal.md`` names in its
  ``namespace`` frontmatter field, so a bundle keeps its package wherever the work happens; a single-file proposal
  (``docs/work/proposals/PROP-<slug>.md``) belongs to the namespace its own ``namespace`` field names (``base.layout``
  ``anchor_of``);
- everything else is ``global``.

A selection (``--namespace``, ``--all-namespaces``, or detected from the current directory) shows its namespace plus
the global documents. The current directory selects the namespace whose docs root contains it, else the one whose
source path contains it (the deepest one), else nothing (every namespace).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from devkit_core.base.errors import ArgumentError
from devkit_dist.base.docs_layout import previous_path

from devkit_docs.base.layout import anchor_of, unnamespaced
from devkit_docs.features.documents import Document, DocumentIndex
from devkit_docs.features.documents.models.archive import logical_path
from devkit_docs.features.documents.models.namespace import GLOBAL, Namespace
from devkit_docs.utils.paths import ROOT, covers


@dataclass(frozen=True)
class Selection:
    """``name`` ``None`` selects every namespace; ``global`` only the global documents; any other name that namespace
    and the global documents."""

    name: str | None = None

    def matches(self, namespace: str) -> bool:
        return self.name is None or namespace == self.name or (self.name != GLOBAL and namespace == GLOBAL)


def detect(namespaces: Sequence[Namespace], root: Path, cwd: Path) -> str | None:
    """The namespace the current directory selects, or ``None`` outside every package."""
    try:
        relative = cwd.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return None
    relative = "" if relative == "." else relative
    for namespace in namespaces:
        if covers(namespace.docs, relative):
            return namespace.name
    # An empty source path (only a hand-built ``Namespace``; the configuration refuses one) contains everything.
    containing = [namespace for namespace in namespaces if covers(namespace.path or ROOT, relative)]
    return max(containing, key=lambda namespace: len(namespace.path)).name if containing else None


def require(namespaces: Sequence[Namespace], name: str) -> str:
    """``name`` when it is ``global`` or a registered namespace; ``ArgumentError`` naming ``--namespace`` otherwise."""
    known = [GLOBAL, *(namespace.name for namespace in namespaces)]
    if name not in known:
        raise ArgumentError(
            f"--namespace {name}: not a registered namespace",
            target_files=["--namespace"],
            fix=f"Pass one of {', '.join(known)} (registered in [[tool.docs.namespaces]] of .devkit/config.toml)",
        )
    return name


def check_selection(name: str | None, every: bool) -> None:
    if name is not None and every:
        raise ArgumentError(
            "--namespace and --all-namespaces cannot be combined",
            target_files=["--namespace", "--all-namespaces"],
            fix="Pass either --namespace or --all-namespaces, not both",
        )


def select(namespaces: Sequence[Namespace], root: Path, cwd: Path, name: str | None, every: bool) -> Selection:
    """The selection of ``--namespace NAME`` / ``--all-namespaces``, else the one the current directory implies.

    ``NAME`` must be ``global`` or a registered namespace (``ArgumentError`` otherwise), also when none is registered;
    without registered namespaces every selection shows everything.
    """
    check_selection(name, every)
    if name is not None:
        require(namespaces, name)
    if every or not namespaces:
        return Selection()
    if name is not None:
        return Selection(name)
    return Selection(detect(namespaces, root, cwd))


def namespace_resolver(index: DocumentIndex, namespaces: Sequence[Namespace]) -> Callable[[Document], str]:
    """A function giving the namespace each document of ``index`` belongs to (``global`` when none applies)."""
    by_path = {document.path: document for document in index.documents}
    names = {namespace.name for namespace in namespaces}

    def namespace_of(document: Document) -> str:
        for namespace in namespaces:
            if covers(namespace.docs, document.path):
                return namespace.name
        anchor_path = anchor_of(document.layout_path)
        if anchor_path and document.path != document.layout_path:
            anchor_path = previous_path(anchor_path)
        anchor = by_path.get(anchor_path) if anchor_path else None
        declared = anchor.frontmatter.get("namespace") if anchor else None
        return declared if isinstance(declared, str) and declared in names else GLOBAL

    return namespace_of


def living_path(path: str, *, namespaces: Sequence[Namespace] | None, logical: bool = True) -> str:
    """The logical path of ``path`` (``models.archive.logical_path``), with ``docs/packages/<name>/X`` as the global
    ``docs/X`` it mirrors; any other path unchanged. ``docs/packages/<name>/_archive/behavior/capabilities/a/CAP-A-x.md`` thus
    reads as ``docs/behavior/capabilities/a/CAP-A-x.md``, the path whose layout the rules judge.

    ``namespaces`` limits the namespace mapping to their docs roots: the rules pass the registered namespaces, so an
    unregistered ``docs/packages/<name>/`` stays a plain directory of ``docs/``. ``None`` maps every
    ``docs/packages/<name>/``, registered or not, for a caller without the configuration
    (``entrypoints.entrypoint_bearing``). ``logical=False`` keeps the archive segment, for the milestone placement
    predicate, which tells an archived milestone from a current one.
    """
    if logical:
        path = logical_path(path)
    parts = path.split("/")
    if namespaces is not None and len(parts) > 2 and parts[2] not in {namespace.name for namespace in namespaces}:
        return path
    return unnamespaced(path)


def docs_roots(namespaces: Sequence[Namespace]) -> list[str]:
    """``docs`` and every namespace's docs root."""
    return ["docs", *(namespace.docs for namespace in namespaces)]
