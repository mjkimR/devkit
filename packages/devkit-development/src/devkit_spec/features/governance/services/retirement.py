"""Backlog evidence checked at the proposal deletion, independently of task selection."""

from __future__ import annotations

import re
from datetime import date
from typing import TYPE_CHECKING, Any

from devkit_dist.base.docs_layout import previous_path
from devkit_docs.features.documents import TERMINAL_STATUSES, Kind, body_references, definition, parse_document
from devkit_docs.features.documents.services.workspace import classify_workspace

from devkit_spec.base.axes import PROPOSAL_WORKFLOW

if TYPE_CHECKING:
    from devkit_spec.features.governance.services.ownership import Tree

_ALLOWED = {
    "draft": ("reject", "delete", "session", "decompose"),
    "rejected": ("reject",),
    "accepted": ("supersede", "abandon"),
}
# A tuple, not a set: a malformed feedback status can be an unhashable YAML list or mapping.
_STATUSES = (definition(Kind.FEEDBACK).default_status, *sorted(TERMINAL_STATUSES[Kind.FEEDBACK]))
_DESTINATION = re.compile(r"specs/(\d{4})-(\d\d)/feedback/(\1\2\d\d)-(.+)\.md")


def _feedback(before: Tree, after: Tree, directory: str, exceptions: list[str], retired: set[str]) -> bool:
    authoritative = {}
    for item in exceptions:
        name, _, status = item.partition("=")
        if name in authoritative or status not in _STATUSES:
            return False
        authoritative[name] = status

    prefix = directory + "/feedback/"
    for path in before.files:
        if not path.startswith(prefix) or not path.endswith(".md") or path == prefix + "README.md":
            continue
        name = path[len(prefix) : -3]
        feedback = before.metadata(path)
        identity = f"FB-{name}"
        if "/" in name or feedback.get("id") != identity or feedback.get("status") not in _STATUSES:
            return False
        if authoritative.pop(identity, feedback["status"]) != "open":
            retired.add(identity)
            continue

        # The path date records the move, created_at records the observation.
        destinations = [(p, match[3]) for p in after.files if (match := _DESTINATION.fullmatch(p)) and match[4] == name]
        if len(destinations) != 1:
            return False
        target, stamp = destinations[0]
        date.fromisoformat(stamp)
        date.fromisoformat(str(feedback.get("created_at")))
        moved = after.metadata(target)
        if (
            target in before.files
            or moved.get("id") != identity
            or moved.get("status") != "open"
            or not feedback.get("created_at")
            or str(moved.get("created_at")) != str(feedback["created_at"])
        ):
            return False
    return not authoritative


def _historical(tree: Tree, path: str) -> bool:
    parts = path.split("/")
    if len(parts) < 4 or parts[0] != "specs" or parts[3] == "feedback":
        return False
    anchor = "/".join(parts[:3]) + "/spec.md"
    if anchor not in tree.files:
        return False
    state = tree.metadata(anchor).get("status")
    if state not in ("completed", "returned"):
        return False
    workspace = classify_workspace(tree.root, anchor, text=tree.read(anchor), files=tree.files)
    return workspace.kind == "adaptive" or (workspace.kind == "formal" and state == "completed")


def _disposition(before: Tree, after: Tree, proposal: str, action: str, retired: set[str]) -> bool:
    children = set()
    replacements = set()
    decisions = set()
    for path in after.matches(retired):
        # Document rules retain identity and typed metadata checks on materials.
        # Their free-form prose is not a live proposal dependency.
        if "/materials/" in path or _historical(after, path):
            continue
        text = after.read(path)
        doc = parse_document(path, text)
        if doc and doc.id.startswith("MS-") and doc.status in ("done", "dropped"):
            continue
        refs = doc.references if doc else body_references(text, path=path)
        if any(ref.target in retired for ref in refs) or f"[planned: {proposal}]" in text:
            return False
        if not doc or path in before.files:
            continue
        data = doc.frontmatter
        if (
            previous_path(path) == f"docs/proposals/{doc.id}/proposal.md"
            and doc.id.startswith("PROP-")
            and data.get("status") == "draft"
            and data.get("workflow") == PROPOSAL_WORKFLOW
        ):
            if data.get("decomposed_from") == proposal:
                children.add(doc.id)
            if data.get("supersedes") == proposal:
                replacements.add(doc.id)
        if (
            path.startswith("docs/decisions/")
            and doc.id.startswith("ADR-")
            and data.get("status") == "accepted"
            and f"~~{proposal}~~" in text
        ):
            decisions.add(doc.id)
    if action == "decompose":
        return len(children) >= 2 and not replacements
    if action == "supersede":
        return len(replacements) == 1 and not children
    if action == "abandon":
        return len(decisions) == 1 and not (children or replacements)
    return not (children or replacements)


def retirement_matches(
    before: Tree, after: Tree, source: dict[str, Any], declaration: list[str], directory: str
) -> bool:
    action, proposal, *exceptions = declaration
    status = source.get("status")
    if not isinstance(status, str) or action not in _ALLOWED.get(status, ()):
        return False
    if exceptions and action != "reject":
        return False
    retired = {proposal}
    aliases = source.get("aliases", [])
    if not isinstance(aliases, list) or not all(isinstance(alias, str) for alias in aliases):
        return False
    retired.update(aliases)
    has_padr = False
    for path in before.files:
        if path.startswith(directory + "/decisions/PADR-") and path.endswith(".md"):
            has_padr = True
            retired.add(path.rsplit("/", 1)[1][:-3])
    if action == "session" and (has_padr or source.get("needs_decompose") or source.get("supersedes")):
        return False
    return _feedback(before, after, directory, exceptions, retired) and _disposition(
        before, after, proposal, action, retired
    )
