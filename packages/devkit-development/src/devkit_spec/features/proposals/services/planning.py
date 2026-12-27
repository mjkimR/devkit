"""Show locally known Planning refs as context without changing draft status."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path

from devkit_docs.features.documents import Document, Kind
from devkit_docs.features.documents.models.model import is_unit_anchor

from devkit_spec.features.policy.repositories.branches import planning_branches


def planning_overlay(root: Path, documents: Sequence[Document]) -> Mapping[str, Mapping[str, str]]:
    """``PROP-<slug> -> {planning_branch: <ref>}`` for each draft with a matching local or fetched ref."""
    identities = Counter(document.id for document in documents)
    drafts = [
        document
        for document in documents
        if document.kind is Kind.PROPOSAL
        and is_unit_anchor(document)
        and document.status == "draft"
        and "approach" not in document.frontmatter
        and identities[document.id] == 1
    ]
    if not drafts:
        return {}
    planning = planning_branches(root)
    return {
        document.id: {"planning_branch": planning[slug]}
        for document in drafts
        if (slug := document.id.removeprefix("PROP-")) in planning
    }
