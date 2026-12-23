"""devkit-development's ``devkit.docs.blockers`` provider: what holds up the documents active work targets.

devkit-docs' ``AreaRollupUseCase`` given ``blockers`` calls ``blockers(root, documents)`` (``CAP-DOCS-document-lookup``
section 3.9). The provider reads the works ``active_work`` reads, from the same sources and selected source, within the
same bound and with the same skipped sources (``discover_work``), and attaches each unit blocker to the paths of that
work's active-work item (``CAP-DLV-proposal-planning`` Blocker sources, ``ADR-blockers-overlay``):

- ``question``: each pending question of the unit's envelopes at its selected source, ``<unit ID>:<file>#<question>``;
- ``problem``: each unresolved problem and each malformed ``worker`` envelope there, ``<unit ID>:<file>``
  (``CAP-DLV-workflow-envelopes`` section 4, through ``collect_envelopes(...).hold()``);
- ``dependency``: each ``depends_on`` ID of the unit's anchor without a unique verified completed spec in the
  checkout's index, ``<unit ID>:depends_on:<ID>``;
- ``feedback``: each open feedback document of the checkout's index whose ``severity`` is ``critical`` or ``blocked``
  and whose ``target`` (a ``#`` fragment dropped) is an indexed document's ID or path, on that document's path.

A branch's envelopes are read from its pinned tip, never checked out; a unit whose envelopes cannot be listed or read
there is a skipped source (``<ref>:<unit>``, or ``<unit>`` for the checkout). Feedback is never read from a branch.
Nothing is fetched and no file or ref is written.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path, PurePosixPath

from devkit_agt.features.workflow.services.envelope import ENVELOPES_DIR, Hold, collect_envelopes, is_envelope_name
from devkit_core.core import GitError
from devkit_docs.features.documents import Document, DocumentIndex, Kind
from devkit_docs.features.documents.services.workspace import dependency_ready

from devkit_spec.base.errors import ScopeTimeoutError
from devkit_spec.features.scope.repositories.collection_git import InputLimitError
from devkit_spec.features.scope.repositories.source import TreeReader
from devkit_spec.features.scope.services.active_work import (
    BUDGET_SECONDS,
    Work,
    discover_work,
    error_reason,
    skipped_entries,
)

BLOCKING_SEVERITIES = frozenset({"critical", "blocked"})
OPEN = "open"
_UNREADABLE_ENVELOPES = (GitError, InputLimitError, OSError)

Item = dict[str, object]


def blockers(root: Path, documents: Sequence[Document]) -> dict[str, list[dict[str, object]]]:
    """The provider: ``{"items": [...], "skipped": [...]}`` for the workspace ``root`` (``documents`` its index)."""
    index = DocumentIndex.load(root)
    works, skipped = discover_work(root, documents, index=index)
    items: list[Item] = []
    for work in works:
        items.extend(_envelope_items(root, work, skipped))
        items.extend(_dependency_items(work, index))
    items.extend(_feedback_items(documents))
    items.sort(key=lambda item: (str(item["id"]), str(item["kind"])))
    return {"items": items, "skipped": skipped_entries(skipped)}


def _envelope_items(root: Path, work: Work, skipped: list[tuple[str, str]]) -> list[Item]:
    """The questions and problems the unit's envelopes hold at its selected source; none when they cannot be read,
    the unit then being a skipped source."""
    unit = work.holding.unit
    try:
        hold = _hold(root, unit, work.reader)
    except ScopeTimeoutError:
        skipped.append((_ref(work, unit), f"not read: discovery budget of {BUDGET_SECONDS:g}s exceeded"))
        return []
    except _UNREADABLE_ENVELOPES as error:
        skipped.append((_ref(work, unit), f"unreadable: {error_reason(error)}"))
        return []
    unit_id, paths = work.holding.id, _paths(work)
    items: list[Item] = []
    for envelope, question in hold.questions:
        name = PurePosixPath(envelope.file).name
        items.append(_item(f"{unit_id}:{name}#{question.id}", "question", question.title, work, name, paths))
    for envelope in hold.problems:
        name = PurePosixPath(envelope.file).name
        cause = envelope.problem.cause if envelope.problem is not None else ""
        items.append(_item(f"{unit_id}:{name}", "problem", cause, work, name, paths))
    for error in hold.malformed:
        name = PurePosixPath(error.file).name
        summary = f"malformed worker envelope: {error.message}"
        items.append(_item(f"{unit_id}:{name}", "problem", summary, work, name, paths))
    return items


def _hold(root: Path, unit: str, reader: TreeReader | None) -> Hold:
    """The hold state of ``unit``'s envelopes: from the working tree under ``root``, or from the branch tip ``reader``
    (its direct blob children of ``<unit>/envelopes``, each read lazily). A missing directory holds nothing."""
    files: list[tuple[str, Callable[[], str]]] = []
    if reader is None:
        directory = root / unit / ENVELOPES_DIR
        if not directory.is_dir():
            return Hold()
        for entry in directory.iterdir():
            if is_envelope_name(entry.name) and not entry.is_dir():
                files.append((entry.name, lambda entry=entry: entry.read_text("utf-8")))
    else:
        prefix = f"{unit}/{ENVELOPES_DIR}/"
        for path, kind in reader.entries.items():
            name = path.removeprefix(prefix)
            if path.startswith(prefix) and "/" not in name and kind == "blob" and is_envelope_name(name):
                files.append((name, lambda path=path: reader.read(path)))
    return collect_envelopes(files).hold()


def _dependency_items(work: Work, index: DocumentIndex) -> list[Item]:
    """One blocker per unresolved prerequisite, always checking the checkout rather than a branch tip."""
    declared = work.holding.frontmatter.get("depends_on")
    targets = [declared] if isinstance(declared, str) else declared if isinstance(declared, list) else []
    paths = _paths(work)
    items: list[Item] = []
    for target in dict.fromkeys(entry.strip() for entry in targets if isinstance(entry, str) and entry.strip()):
        if dependency_ready(index, target):
            continue
        indexed = index.declares(target)
        status = (indexed[0].status.strip() or "no status") if indexed else "not indexed"
        if len(indexed) > 1:
            status = "ambiguous"
        elif status.lower() == "completed":
            status = "completion unverified"
        items.append(
            {
                "id": f"{work.holding.id}:depends_on:{target}",
                "kind": "dependency",
                "summary": f"depends on {target} ({status})",
                "source": _ref(work, work.holding.anchor),
                "paths": list(paths),
            }
        )
    return items


def _feedback_items(documents: Sequence[Document]) -> list[Item]:
    """One ``feedback`` per open ``critical``/``blocked`` feedback of the index targeting an indexed document."""
    by_id: dict[str, str] = {}
    by_path: set[str] = set()
    for document in documents:
        by_id.setdefault(document.id, document.path)
        by_path.add(document.path)
    items: list[Item] = []
    for document in documents:
        if document.kind is not Kind.FEEDBACK or document.status.strip().lower() != OPEN:
            continue
        severity = document.frontmatter.get("severity")
        if not isinstance(severity, str) or severity.strip().lower() not in BLOCKING_SEVERITIES:
            continue
        raw = document.frontmatter.get("target")
        if not isinstance(raw, str):
            continue
        target = raw.split("#", 1)[0].strip()
        path = by_id.get(target) or (target if target in by_path else None)
        if not path:
            continue
        items.append(
            {
                "id": document.id,
                "kind": "feedback",
                "summary": document.title.strip() or document.id,
                "source": document.path,
                "paths": [path],
            }
        )
    return items


def _item(identifier: str, kind: str, summary: str, work: Work, name: str, paths: list[str]) -> Item:
    """One envelope item; a blank summary falls back to its ID, so one item never voids the provider's result."""
    return {
        "id": identifier,
        "kind": kind,
        "summary": summary.strip() or identifier,
        "source": _ref(work, f"{work.holding.unit}/{ENVELOPES_DIR}/{name}"),
        "paths": list(paths),
    }


def _paths(work: Work) -> list[str]:
    return [path for path, _via in work.paths]


def _ref(work: Work, path: str) -> str:
    """``path`` as read at the work's source: ``<ref>:<path>`` for a branch, the workspace-relative path otherwise."""
    return f"{work.ref}:{path}" if work.ref is not None else path
