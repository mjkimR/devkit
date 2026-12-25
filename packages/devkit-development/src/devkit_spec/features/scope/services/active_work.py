"""devkit-development's ``devkit.docs.active_work`` provider: the proposals and specs under way and the documents they target.

``devkit docs show`` and ``devkit docs list --active-work`` call ``active_work(root, documents)``
(``CAP-DOCS-document-lookup`` section 3.7). Sources are the current checkout's working tree (its units come from the
indexed ``documents``) and the committed tip of every local ``plan-*`` and ``dev-*`` branch, read through pinned
trees; nothing is fetched, no remote-tracking ref or other worktree is read, and no file or ref is written
(``CAP-DLV-proposal-planning`` rules 18 to 21, ``CAP-DLV-spec-bundles`` rule 10, ``ADR-active-work-overlay``).

- A ``reviewing`` or ``accepted`` proposal contributes its ``target-docs.md`` targets (``via=targets``) and each
  ``boundaries.owns`` entry that resolves to a file under ``docs/`` (``via=owns``). An entry resolves in the order
  ``RULE-proposal-boundaries`` uses (repository root, the proposal's namespace docs root, ``docs/``, then a capability
  area under the namespace's and the global ``capabilities/``) to its first existing candidate in the source's tree; a
  directory, or a path outside ``docs/``, contributes nothing.
- A spec unit whose status is not ``completed`` contributes its ``reconcile.md`` targets (``via=reconcile``), else its
  ``target-docs.md`` targets (``via=targets``).
- Each work is read once, from the first source of its slug that holds it: the checkout when it is on that slug's
  activity branch, then the local ``dev-<slug>``, then ``plan-<slug>``, then the checkout. A proposal is not reported
  while any source holds a spec of its slug.
- Branch reads stop after ``BUDGET_SECONDS``; every branch not read, unreadable or whose slug names several units is a
  skipped source. Outside Git only the checkout is read.

``discover_work`` is that discovery and source selection; the ``devkit.docs.blockers`` provider (``blockers``) reads
the same works.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath
from typing import Any

from devkit_core.core import FrontmatterError, GitError
from devkit_core.core.frontmatter import parse
from devkit_dist.base.docs_layout import grouped_path, select_grouped
from devkit_dist.base.errors import ConfigError
from devkit_docs.base.errors import DocsConfigError, EntrypointsPathError
from devkit_docs.base.layout import TARGET_DOCS
from devkit_docs.features.documents import Document, DocumentIndex, Kind
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.services.workspace import Workspace, classify_workspace, workspace_of
from devkit_docs.utils.paths import normalize

from devkit_spec.base.errors import ScopeInputInvalidError, ScopeTimeoutError
from devkit_spec.base.units import is_spec_dir, proposal_anchor, proposal_unit
from devkit_spec.features.scope.models.deadline import Deadline
from devkit_spec.features.scope.models.source import InputPath
from devkit_spec.features.scope.repositories.collection_git import InputLimitError, git, optional
from devkit_spec.features.scope.repositories.source import ReadBudget, ReaderPath, TreeReader
from devkit_spec.features.scope.services.declarations import RECONCILE, declared_targets
from devkit_spec.features.scope.services.inventory import ACTIVITY

BUDGET_SECONDS = 5.0
ACTIVE_PROPOSAL = frozenset({"reviewing", "accepted"})
COMPLETED = "completed"
PROPOSAL, SPEC = "proposal", "spec"
CHECKOUT_PROPOSAL = re.compile(r"docs/(?:work/)?proposals/PROP-(?P<slug>[^/]+?)(?:/proposal)?\.md")
CHECKOUT_SPEC = re.compile(r"specs/\d{4}-\d{2}/(?P<dir>\d{8}-(?P<slug>[^/]+))/spec\.md")
_UNREADABLE = (
    ConfigError,
    GitError,
    InputLimitError,
    OSError,
    UnicodeDecodeError,
    FrontmatterError,
    ScopeInputInvalidError,
    ValueError,
)

Key = tuple[str, str]  # (kind, slug)


@dataclass(frozen=True)
class _Holding:
    """One unit a source holds: its work ID, status, unit directory, anchor frontmatter and the source's root, and
    its declared paths once read (a branch reads them within the budget)."""

    id: str
    status: str
    unit: str
    frontmatter: dict[str, Any]
    root: InputPath
    workspace: Workspace
    anchor: str = ""  # the workspace-relative anchor file (``spec.md`` or the proposal anchor)
    docs_root: str = ""  # a proposal's registered namespace docs root (``docs/packages/<name>``), else empty
    paths: tuple[tuple[str, str], ...] | None = None
    ambiguous: str | None = None


@dataclass
class _Source:
    """The checkout (``ref`` ``None``) or one local activity branch, with the units it holds and, for a branch, the
    reader of its pinned tip."""

    name: str
    ref: str | None
    holdings: dict[Key, _Holding] = field(default_factory=dict)
    reader: TreeReader | None = None


@dataclass(frozen=True)
class Work:
    """One active work at its selected source: its kind, the unit held there, the source's ref (``None`` for the
    checkout), the branch tip's reader (``None`` for the checkout) and its mapped ``(path, via)`` pairs."""

    kind: str
    holding: _Holding
    ref: str | None
    reader: TreeReader | None
    paths: tuple[tuple[str, str], ...]


def discover_work(
    root: Path, documents: Sequence[Document], *, index: DocumentIndex | None = None
) -> tuple[list[Work], list[tuple[str, str]]]:
    """The active works of the workspace ``root`` (``documents`` its index), each read from its slug's first source
    holding it, and the skipped ``(source, reason)`` pairs in the order met (duplicates kept)."""
    skipped: list[tuple[str, str]] = []
    roots = _namespace_roots(root)
    checkout = _checkout(index or DocumentIndex.load(root), documents, roots)
    branches, current = _branches(root, skipped, roots)
    by_branch = {source.name: source for source in branches}
    keys = {key for source in (checkout, *branches) for key in source.holdings}
    spec_slugs = {slug for kind, slug in keys if kind == SPEC}
    works: list[Work] = []
    for kind, slug in sorted(keys):
        if kind == PROPOSAL and slug in spec_slugs:
            continue
        work = _select((kind, slug), _order(slug, checkout, by_branch, current), skipped)
        if work is not None:
            works.append(work)
    return works, skipped


def skipped_entries(skipped: Sequence[tuple[str, str]]) -> list[dict[str, object]]:
    """``skipped`` as provider records, deduplicated in order."""
    return [{"source": source, "reason": reason} for source, reason in dict.fromkeys(skipped)]


def active_work(root: Path, documents: Sequence[Document]) -> dict[str, list[dict[str, object]]]:
    """The provider: ``{"items": [...], "skipped": [...]}`` for the workspace ``root`` (``documents`` its index)."""
    works, skipped = discover_work(root, documents)
    items: list[dict[str, object]] = [
        {
            "id": work.holding.id,
            "kind": work.kind,
            "status": work.holding.status,
            "ref": work.ref,
            "paths": [{"path": path, "via": via} for path, via in work.paths],
        }
        for work in works
    ]
    items.sort(key=lambda item: (str(item["id"]), str(item["ref"] or "")))
    return {"items": items, "skipped": skipped_entries(skipped)}


def _namespace_roots(root: Path) -> dict[str, str]:
    """The docs root of each registered namespace by name; none when ``[tool.docs]`` is malformed."""
    try:
        return {namespace.name: namespace.docs for namespace in read_docs_config(root).namespaces}
    except DocsConfigError:
        return {}


def _docs_root(meta: dict[str, Any], roots: dict[str, str]) -> str:
    namespace = meta.get("namespace")
    return roots.get(namespace, "") if isinstance(namespace, str) else ""


def _checkout(index: DocumentIndex, documents: Sequence[Document], roots: dict[str, str]) -> _Source:
    """The units of the checkout's working tree, taken from its indexed proposal and spec documents. Several units of
    one kind and slug (a reused slug) give the one active unit; several active ones are ambiguous, a skipped source."""
    source = _Source("checkout", None)
    found: dict[Key, list[_Holding]] = {}
    for document in documents:
        if document.kind is Kind.PROPOSAL and (match := CHECKOUT_PROPOSAL.fullmatch(document.path)):
            key: Key = (PROPOSAL, match["slug"])
            unit = document.path.removesuffix("/proposal.md").removesuffix(".md")
        elif document.kind is Kind.SPEC and (match := CHECKOUT_SPEC.fullmatch(document.path)):
            key = (SPEC, match["slug"])
            unit = document.path.rsplit("/", 1)[0]
        else:
            continue
        meta = dict(document.frontmatter)
        found.setdefault(key, []).append(
            _Holding(
                document.id,
                document.status.strip().lower(),
                unit,
                meta,
                index.root,
                workspace_of(index, document),
                document.path,
                _docs_root(meta, roots) if key[0] == PROPOSAL else "",
            )
        )
    for key, units in found.items():
        active = [holding for holding in units if _active(key[0], holding.status)]
        if len(active) > 1:
            names = ", ".join(sorted(holding.unit for holding in active))
            source.holdings[key] = replace(
                active[0], ambiguous=f"ambiguous: the slug {key[1]} names {len(active)} active {key[0]} units ({names})"
            )
        else:
            source.holdings[key] = active[0] if active else units[0]
    return source


def _branches(root: Path, skipped: list[tuple[str, str]], roots: dict[str, str]) -> tuple[list[_Source], str]:
    """The local ``plan-*``/``dev-*`` branches other than the checkout's, each with its slug's units read at its tip
    within the budget, and the checkout's branch name; nothing outside Git."""
    deadline = Deadline(BUDGET_SECONDS)
    try:
        git(root, "rev-parse", "--is-inside-work-tree", deadline=deadline)
    except GitError:
        return [], ""  # outside Git (or no Git): the checkout alone, no skipped source
    except ScopeTimeoutError as error:
        skipped.append(("local activity branches", f"not listed: {error_reason(error)}"))
        return [], ""
    try:
        current = optional(root, "symbolic-ref", "--quiet", "--short", "HEAD", deadline=deadline)
        raw = git(
            root,
            "for-each-ref",
            "--format=%(refname:short)%00%(objectname)",
            "refs/heads/plan-*",
            "refs/heads/dev-*",
            deadline=deadline,
        )
    except (ScopeTimeoutError, GitError) as error:
        skipped.append(("local activity branches", f"not listed: {error_reason(error)}"))
        return [], ""
    refs = []
    for line in raw.decode("utf-8", errors="surrogateescape").splitlines():
        name, _, sha = line.partition("\0")
        if name != current and ACTIVITY.fullmatch(name):
            refs.append((name, sha))
    sources: list[_Source] = []
    for name, sha in sorted(refs):
        if deadline.expired():
            skipped.append((name, f"not read: discovery budget of {BUDGET_SECONDS:g}s exceeded"))
            continue
        try:
            sources.append(_branch(root, name, sha, deadline, roots))
        except ScopeTimeoutError:
            skipped.append((name, f"not read: discovery budget of {BUDGET_SECONDS:g}s exceeded"))
        except _Ambiguous as error:
            skipped.append((name, str(error)))
        except _UNREADABLE as error:
            skipped.append((name, f"unreadable: {error_reason(error)}"))
    return sources, current


class _Ambiguous(Exception):
    """The branch's slug names more than one unit of one kind."""


def _branch(root: Path, name: str, sha: str, deadline: Deadline, roots: dict[str, str]) -> _Source:
    """The units of the branch's own slug at its tip: the proposal ``PROP-<slug>`` and the spec ``<date>-<slug>``."""
    match = ACTIVITY.fullmatch(name)
    assert match is not None
    slug = match[1]
    reader = TreeReader(root, sha, deadline, ReadBudget())
    source = _Source(name, name, reader=reader)
    tree = ReaderPath(reader)
    select_grouped(
        path.removeprefix("docs/")
        for path, kind in reader.entries.items()
        if path.startswith("docs/") and kind == "blob"
    )
    anchor = proposal_anchor(tree, slug)
    if anchor.is_file():
        text = anchor.read_text(encoding="utf-8")
        meta = _meta(text)
        source.holdings[(PROPOSAL, slug)] = _Holding(
            _id(meta, f"PROP-{slug}"),
            _status(meta),
            proposal_unit(tree, slug),
            meta,
            tree,
            classify_workspace(root, anchor.relative, text=text, files=reader.entries),
            anchor.relative,
            _docs_root(meta, roots),
        )
    specs = sorted(
        path.rsplit("/", 1)[0]
        for path in reader.entries
        if path.startswith("specs/")
        and path.endswith("/spec.md")
        and len(PurePosixPath(path).parts) == 4
        and is_spec_dir(PurePosixPath(path).parent.name, slug)
    )
    if len(specs) > 1:
        raise _Ambiguous(f"ambiguous: the slug {slug} names {len(specs)} spec bundles ({', '.join(specs)})")
    if specs:
        path = f"{specs[0]}/spec.md"
        text = (tree / path).read_text(encoding="utf-8")
        meta = _meta(text)
        source.holdings[(SPEC, slug)] = _Holding(
            _id(meta, f"SPEC-{slug}"),
            _status(meta),
            specs[0],
            meta,
            tree,
            classify_workspace(root, path, text=text, files=reader.entries),
            path,
        )
    for key, holding in source.holdings.items():
        if holding.workspace.kind == "formal" and _active(key[0], holding.status):
            source.holdings[key] = replace(holding, paths=tuple(_paths(key[0], holding)))
    return source


def _order(slug: str, checkout: _Source, branches: dict[str, _Source], current: str) -> list[_Source]:
    """The sources of ``slug`` in reading order (``CAP-DLV-proposal-planning`` rule 20)."""
    ordered: list[_Source] = []
    if current in (f"dev-{slug}", f"plan-{slug}"):
        ordered.append(checkout)
    for name in (f"dev-{slug}", f"plan-{slug}"):
        if name in branches:
            ordered.append(branches[name])
    ordered.append(checkout)
    return list({id(source): source for source in ordered}.values())


def _select(key: Key, sources: list[_Source], skipped: list[tuple[str, str]]) -> Work | None:
    """The work of ``key`` from the first source holding it whose declarations can be read; ``None`` when that copy
    is not active. An unreadable copy is a skipped source and the next source is tried."""
    kind, _slug = key
    for source in sources:
        holding = source.holdings.get(key)
        if holding is None:
            continue
        if holding.ambiguous is not None:
            skipped.append((source.name, holding.ambiguous))
            continue
        if holding.workspace.problem:
            skipped.append((source.name, f"{holding.anchor}: {holding.workspace.problem}"))
        if holding.workspace.kind != "formal":
            return None
        if not _active(kind, holding.status):
            return None
        try:
            paths = holding.paths if holding.paths is not None else _paths(kind, holding)
        except _UNREADABLE as error:
            skipped.append((holding.unit, f"unreadable: {error_reason(error)}"))
            continue
        return Work(kind, holding, source.ref, source.reader, tuple(paths))
    return None


def _paths(kind: str, holding: _Holding) -> list[tuple[str, str]]:
    return _proposal_paths(holding) if kind == PROPOSAL else _spec_paths(holding)


def _active(kind: str, status: str) -> bool:
    return status in ACTIVE_PROPOSAL if kind == PROPOSAL else status != COMPLETED


def _proposal_paths(holding: _Holding) -> list[tuple[str, str]]:
    """``target-docs.md`` targets as ``targets``, then the ``docs/`` files ``boundaries.owns`` resolves to as ``owns``."""
    targets = declared_targets(holding.root / holding.unit / TARGET_DOCS, f"{holding.unit}/{TARGET_DOCS}") or []
    paths = [(path, "targets") for path in targets]
    boundaries = holding.frontmatter.get("boundaries")
    owns = boundaries.get("owns") if isinstance(boundaries, dict) else None
    for entry in owns if isinstance(owns, list) else []:
        path = _owned(holding, entry)
        if path is not None and all(path != known for known, _ in paths):
            paths.append((path, "owns"))
    return paths


def _owned(holding: _Holding, entry: object) -> str | None:
    """The ``docs/`` file a ``boundaries.owns`` entry names, resolved in ``RULE-proposal-boundaries`` order to its
    first existing candidate in the source's tree; ``None`` for a directory, a path outside ``docs/``, an illegal or
    unresolved entry.

    The rule's own resolution (``devkit_spec.features.governance``) checks the checkout through a rule context; this
    one reads the work's pinned tree, so the order is restated here rather than imported across features."""
    if not isinstance(entry, str) or entry.strip().endswith("/"):
        return None
    try:
        path = normalize(entry)
    except EntrypointsPathError:
        return None
    namespace = [f"{holding.docs_root}/"] if holding.docs_root else []
    areas = [
        area
        for base in [*namespace, "docs/"]
        for area in (base + "capabilities/", grouped_path(base + "capabilities/"))
    ]
    for prefix in ["", *namespace, "docs/", *areas]:
        candidate = f"{prefix}{path}"
        node = holding.root / candidate
        if node.is_file():
            return candidate if candidate.startswith("docs/") else None
        if node.is_dir():
            return None
    return None


def _spec_paths(holding: _Holding) -> list[tuple[str, str]]:
    """``reconcile.md`` targets as ``reconcile``, else ``target-docs.md`` targets as ``targets``."""
    reconcile = declared_targets(holding.root / holding.unit / RECONCILE, f"{holding.unit}/{RECONCILE}")
    if reconcile is not None:
        return [(path, "reconcile") for path in reconcile]
    blueprint = declared_targets(holding.root / holding.unit / TARGET_DOCS, f"{holding.unit}/{TARGET_DOCS}") or []
    return [(path, "targets") for path in blueprint]


def _meta(text: str) -> dict[str, Any]:
    data = parse(text).data
    return dict(data) if isinstance(data, dict) else {}


def _id(meta: dict[str, Any], default: str) -> str:
    value = meta.get("id")
    return value.strip() if isinstance(value, str) and value.strip() else default


def _status(meta: dict[str, Any]) -> str:
    value = meta.get("status")
    return value.strip().lower() if isinstance(value, str) else ""


def error_reason(error: BaseException) -> str:
    message = getattr(error, "message", None) or str(error) or type(error).__name__
    return " ".join(str(message).split())
