"""The handed-off proposal mapping: a ``PROP-<slug>`` reference after its proposal was handed off to a spec.

Formal handoff removes the proposal, so a ``PROP-<slug>`` that no document declares, beside exactly one formal ``SPEC-<slug>``
(declared or an alias), names that spec. ``RULE-document-reference`` rewrites such references with it, and the
remarks feature resolves and renews remark targets through it (``CAP-DOCS-volatile-remarks``).
"""

from __future__ import annotations

from devkit_docs.features.documents.repositories.index import DocumentIndex
from devkit_docs.features.documents.services.workspace import workspace_of

PROPOSAL_PREFIX = "PROP-"
SPEC_PREFIX = "SPEC-"


def handed_off(index: DocumentIndex, target: str) -> str | None:
    """The canonical ID of the one ``SPEC-<slug>`` (declared or an alias) for a ``PROP-<slug>`` no document declares,
    so one fix pass converges; ``None`` for any other ``target``."""
    slug = target.removeprefix(PROPOSAL_PREFIX)
    if slug == target or index.declares(target):
        return None
    spec = index.canonical(f"{SPEC_PREFIX}{slug}")
    # Adaptive pickup evidence is for historical lookup only. It never establishes a formal handoff.
    if spec is None or workspace_of(index, spec[0]).kind != "formal":
        return None
    return spec[0].id
