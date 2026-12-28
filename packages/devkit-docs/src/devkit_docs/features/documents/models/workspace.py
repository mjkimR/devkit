"""Structural ownership of a delivery anchor, independent of its publication history."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from typing import Literal

from devkit_agt.features.rules.models.markdown import LineKind, scan

from devkit_docs.base.layout import (
    DEV_EFFORT,
    PLANNING_EFFORT,
    PROPOSALS,
    is_proposal_anchor,
    is_spec_anchor,
    unnamespaced,
)
from devkit_docs.features.documents.models.ids import Kind, is_id, is_word_led_slug
from devkit_docs.features.documents.models.model import Document
from devkit_docs.features.documents.models.namespace import NAMESPACE_NAME
from devkit_docs.utils.text import foreign_letters

_FORMAL_FIELDS = ("workflow", "workflow_history", "task_kind", PLANNING_EFFORT, DEV_EFFORT, "effort")
_ADAPTIVE_STATES = ("active", "paused", "completed", "returned")
_FORMAL_FILES = ("plan.md", "tasks.md", "reconcile.md", "target-docs.md")


@dataclass(frozen=True, slots=True)
class Workspace:
    kind: Literal["formal", "neutral", "adaptive", "invalid"]
    problem: str | None = None


def neutral_sections(text: str) -> dict[str, str]:
    """Nonempty Request and Rationale sections, excluding example headings and HTML comments."""
    sections: dict[str, list[str]] = {}
    current = ""
    level = 0
    for line in scan(text, frontmatter=True):
        heading = re.fullmatch(r"(#{1,6})\s+(.+?)\s*", line.text) if line.kind is LineKind.PROSE else None
        if heading and (not current or len(heading[1]) <= level):
            level = len(heading[1])
            current = heading[2] if heading[2] in ("Request", "Rationale") else ""
        elif current and line.kind is not LineKind.COMMENT:
            sections.setdefault(current, []).append(line.line.rstrip())
    return {name: content for name, lines in sections.items() if (content := "\n".join(lines).strip())}


def reserved_record(path: str) -> bool:
    """A workflow file in a reserved subdirectory, relative to the bundle."""
    return (path.startswith(("decisions/", "envelopes/")) and path.endswith((".yaml", ".yml"))) or (
        path.startswith("decisions/PADR-") and path.endswith(".md")
    )


def workflow_record_path(path: str) -> bool:
    """Include reserved workflow records in a snapshot even when they are not documents."""
    anchor, _, name = path.rpartition("/")
    bundle, _, directory = anchor.rpartition("/")
    if not reserved_record(f"{directory}/{name}"):
        return False
    return is_spec_anchor(f"{bundle}/spec.md") or is_proposal_anchor(f"{unnamespaced(bundle)}/proposal.md")


def _spec_path(path: str, slug: str) -> bool:
    if not is_spec_anchor(path):
        return False
    _, month, bundle, _ = path.split("/")
    stamp, _, name = bundle.partition("-")
    if name != slug or len(stamp) != 8 or not stamp.isdigit():
        return False
    try:
        return date.fromisoformat(stamp).isoformat()[:7] == month
    except ValueError:
        return False


def _optional_problem(document: Document) -> str | None:
    data = document.frontmatter
    if document.alias_issues or document.issues:
        return (document.alias_issues or document.issues)[0].message
    if "summary" in data and (not document.summary or foreign_letters(document.summary)):
        return "summary must be a nonblank English string"
    if "namespace" in data and (
        not isinstance(data["namespace"], str) or not NAMESPACE_NAME.fullmatch(data["namespace"])
    ):
        return "invalid namespace"
    if "priority" in data and data["priority"] not in ("critical", "high", "medium", "low"):
        return "invalid priority"
    # Only pinned proposals from historical transfers can carry placement without a parser issue.
    if "milestone" in data:
        value = data["milestone"]
        if not isinstance(value, str) or not value.startswith("MS-") or not is_id(value):
            return "milestone must be an MS- ID"
    for ref in document.references:
        if ref.field == "depends_on" and (not is_id(ref.target) or not ref.target.startswith(("PROP-", "SPEC-"))):
            return "depends_on must contain proposal or spec IDs"
    for key in ("created_at", "created", "date"):
        if key in data:
            try:
                date.fromisoformat(str(data[key]))
            except ValueError:
                return f"invalid {key} date"
    return None


def classify(document: Document, text: str, companions: Iterable[str]) -> Workspace:
    """Classify a parsed anchor with the sibling names from the same tree."""
    data = document.frontmatter
    state = data.get("status")
    if "approach" not in data and document.status.lower() not in ("queued", "returned"):
        return Workspace("formal")
    slug = document.id.partition("-")[2]
    if not document.title or not is_word_led_slug(slug) or data.get("id") != document.id:
        return Workspace("invalid", "workspace requires a slug ID and nonblank title")
    problem = _optional_problem(document)
    if problem:
        return Workspace("invalid", problem)
    for key in _FORMAL_FIELDS:
        if key in data:
            return Workspace("invalid", f"conflicting formal field {key}")
    for name in sorted(companions):
        if name in _FORMAL_FILES or reserved_record(name):
            return Workspace("invalid", f"conflicting formal artifact {name}")
    if data.get("approach") == "adaptive-dev":
        if document.kind is not Kind.SPEC or not _spec_path(document.path, slug):
            return Workspace("invalid", "expected matching dated SPEC anchor")
        if state not in _ADAPTIVE_STATES:
            return Workspace("invalid", "expected active, paused, completed or returned status")
        return Workspace("adaptive")
    if data.get("approach") == "unassigned" and state == "queued":
        if any(key in data for key in ("task", "task_id", "task_context")):
            return Workspace("invalid", "queued request already carries a task identity")
        links = data.get("links", [])
        if not isinstance(links, list) or not all(isinstance(link, str) and link.strip() for link in links):
            return Workspace("invalid", "links must be a list of references")
        expected = f"{PROPOSALS}/{document.id}/proposal.md"
        if document.kind is not Kind.PROPOSAL or unnamespaced(document.layout_path) != expected:
            return Workspace("invalid", "expected matching proposal bundle")
        if (
            document.layout_path != expected
            and "namespace" in data
            and data["namespace"] != document.path.split("/")[2]
        ):
            return Workspace("invalid", "namespace does not match the proposal path")
        if not document.summary or not any(key in data for key in ("created_at", "created", "date")):
            return Workspace("invalid", "queued proposal requires a summary and creation date")
        if len(neutral_sections(text)) != 2:
            return Workspace("invalid", "queued proposal requires nonempty Request and Rationale sections")
        return Workspace("neutral")
    return Workspace("invalid", "missing or incompatible approach and status")
