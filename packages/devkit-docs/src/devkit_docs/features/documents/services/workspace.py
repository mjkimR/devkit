"""Shared ownership reader and direct prerequisite checks.

Classification observes one tree. It cannot authorize a transition. Readiness additionally
requires the transferred request's retained source and reachable verification in the checkout.
"""

from __future__ import annotations

import re
from collections.abc import Collection
from pathlib import Path
from typing import Any

from devkit_core.core import FrontmatterError, GitError, is_safe_relpath
from devkit_core.core.frontmatter import load_header

from devkit_docs.features.documents.models.ids import Kind
from devkit_docs.features.documents.models.model import Document, is_unit_anchor
from devkit_docs.features.documents.models.namespace import GLOBAL
from devkit_docs.features.documents.models.parse import parse_document
from devkit_docs.features.documents.models.workspace import Workspace, classify, neutral_sections
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.documents.repositories.index import COMPLETED, DocumentIndex
from devkit_docs.features.documents.repositories.workspace import (
    companions,
    evidence_file,
    has_adaptive_pickup,
    proposal_paths,
    retained_proposal,
    standalone,
)

__all__ = ["Workspace", "classify_workspace", "dependency_ready", "neutral_sections", "workspace_of"]


def classify_workspace(
    root: Path,
    path: str,
    *,
    text: str | None = None,
    files: Collection[str] | None = None,
    index: DocumentIndex | None = None,
) -> Workspace:
    """Read a checkout anchor or a snapshot (text and all project-relative POSIX paths).

    An index from the same tree also checks whether another document claims this ID or an alias.
    """
    if not is_safe_relpath(path, canonical=True):
        return Workspace("invalid", "expected a project-relative workspace anchor")
    try:
        if text is None:
            text = (root / path).read_text(encoding="utf-8")
        document = parse_document(path, text)
        if document is None or not is_unit_anchor(document):
            return Workspace("invalid", "expected a proposal or spec anchor with a valid ID")
        result = classify(document, text, companions(root, path, files))
    except (FrontmatterError, OSError, UnicodeError):
        return Workspace("invalid", "cannot read workspace anchor or records")
    if index is not None and any(
        item.path != path for name in (document.id, *document.aliases) for item in index.declares(name)
    ):
        return Workspace("invalid", "workspace ID or alias collision")
    return result


def workspace_of(index: DocumentIndex, document: Document) -> Workspace:
    """Prefer the exact tree that supplied the index, including staged or committed snapshots."""
    workspace = index.workspaces.get(document.path)
    if workspace is not None:
        return workspace
    if not is_unit_anchor(document):
        return Workspace("invalid", "expected a proposal or spec anchor")
    if "approach" not in document.frontmatter:
        return classify(document, "", ())
    return classify_workspace(index.root, document.path, index=index)


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _record_valid(record: dict[str, Any], spec: Document) -> bool:
    task = record.get("task")
    links = record.get("links")
    paths = record.get("paths")
    return (
        record.get("proposal") == spec.id.replace("SPEC-", "PROP-", 1)
        and record.get("aliases") == [alias.replace("SPEC-", "PROP-", 1) for alias in spec.aliases]
        and record.get("namespace") == spec.frontmatter.get("namespace", GLOBAL)
        and all(_text(record.get(key)) for key in ("project", "goal", "rationale", "outcome", "verification"))
        and isinstance(record.get("source"), str)
        and re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", record["source"]) is not None
        and isinstance(task, dict)
        and set(task) == {"task_id", "approach", "origin"}
        and task["approach"] == "adaptive-dev"
        and task["origin"] in ("/adaptive-dev", ".devkit/config.toml", "legacy-record", "legacy-confirmed")
        and isinstance(task["task_id"], str)
        and re.fullmatch(r"[A-Za-z0-9._-]{1,128}", task["task_id"]) is not None
        and isinstance(links, list)
        and all(_text(link) for link in links)
        and isinstance(paths, dict)
        and paths.get("proposal.md") == "spec.md"
        and all(
            isinstance(value, str) and is_safe_relpath(value, canonical=True)
            for pair in paths.items()
            for value in pair
        )
    )


def _verified(root: Path, spec: Document) -> bool:
    if any((root / path / "proposal.md").exists() for path in proposal_paths(spec)):
        return False
    bundle = (root / spec.path).parent
    pickup = bundle / "pickup.yaml"
    if not pickup.exists() and not pickup.is_symlink():
        return standalone(root, spec)
    if evidence_file(bundle, "pickup.yaml") is None:
        return False
    record = load_header(pickup.read_text(encoding="utf-8"), source=pickup.name)
    if not _record_valid(record, spec) or evidence_file(bundle, record["verification"]) is None:
        return False
    retained = retained_proposal(root, spec, record["source"])
    if retained is None:
        return False
    path, text, files = retained
    source = parse_document(path, text, pinned=True)
    if source is None or classify(source, text, companions(root, path, files)).kind != "neutral":
        return False
    namespace = path.split("/")[2] if path.startswith("docs/packages/") else GLOBAL
    sections = neutral_sections(text)
    return (
        record["proposal"] == source.id
        and record["aliases"] == list(source.aliases)
        and record["namespace"] == source.frontmatter.get("namespace", namespace)
        and record["goal"].strip() == sections["Request"]
        and record["rationale"].strip() == sections["Rationale"]
        and "priority" in record
        and record["priority"] == source.frontmatter.get("priority")
        # Only pre-migration records contain placement. Verify those against the original tree.
        and record.get("milestone") == source.frontmatter.get("milestone")
    )


def dependency_ready(index: DocumentIndex, target: str) -> bool:
    """Only one completed spec on the selected local base can release a direct dependency."""
    found = index.canonical(target)
    if found is None:
        return False
    document = found[0]
    if (
        document.kind is not Kind.SPEC
        or not is_unit_anchor(document)
        or document.status.lower() != COMPLETED
        or not index.unique_identity(document)
        or document.alias_issues
        or document.issues
    ):
        return False
    workspace = workspace_of(index, document)
    if workspace.kind != "adaptive":
        try:
            return workspace.kind == "formal" and not has_adaptive_pickup(index.root, document)
        except (GitError, OSError):
            return False
    if index.declares(document.id.replace("SPEC-", "PROP-", 1)):
        return False
    namespace = document.frontmatter.get("namespace", GLOBAL)
    if namespace != GLOBAL and namespace not in {entry.name for entry in read_docs_config(index.root).namespaces}:
        return False
    try:
        return _verified(index.root, document)
    except (FrontmatterError, GitError, OSError, RuntimeError, ValueError):
        return False
