"""Classify a base-merge conflict three-way against the merge base (``CAP-DLV-proposal-handoff`` rules 3-4).

A side is ID-only when it exists at the merge base, differs from it, and equals it once the same replacement is
applied to both texts: in the reference positions the handoff's ID rewrite reads (reference fields, `` `ID` `` and
``[ID]`` in prose, the provenance fields), each ``PROP-<slug>`` becomes ``SPEC-<slug>`` when ``SPEC-<slug>`` is in
``declared`` (read by the caller from the committed trees of both sides) and every ``[ID]`` is written `` `ID` ``.
No alias and no ``PADR-`` ID takes part. A side is never compared with the other side: comparing the sides would drop
a real edit one side made and fail crossing rewrites on one line.
"""

from __future__ import annotations

from collections.abc import Collection
from enum import StrEnum

from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import locate
from devkit_docs.features.documents import Reference, body_references, parse_document
from devkit_docs.features.documents.repositories.index import SOURCE_DIRECTORIES
from devkit_docs.features.documents.services.rewrite import rewrite

from devkit_spec.features.proposals.models.conflicts import (
    BASE,
    NOT_MARKDOWN,
    OUTSIDE_SCAN,
    REASON_CONTENT,
    TASK,
    UNREADABLE,
)

PROPOSAL_PREFIX = "PROP-"
SPEC_PREFIX = "SPEC-"
FEEDBACK_DIRECTORY = "feedback"


class SideState(StrEnum):
    """How one side's stage differs from the merge base."""

    DELETED = "deleted"
    SAME = "same"
    UNREADABLE = "unreadable"
    ID_ONLY = "id-only"
    CONTENT = "content"


class UnreadableText(ValueError):
    """A stage is not UTF-8 text or its frontmatter does not parse."""


def scan_reason(path: str, completed: Collection[str]) -> str | None:
    """Why ``path`` is outside the handoff's rewrite scan set (``CAP-DLV-proposal-handoff`` 4.3), or ``None``.

    The set is every Markdown file under ``docs/`` and ``specs/`` outside directories starting with ``.``, except the
    files of the bundles in ``completed`` (repository-relative directories of spec bundles with ``status:
    completed``), whose ``feedback/`` stays in the set.
    """
    if not path.endswith(".md"):
        return NOT_MARKDOWN
    parts = path.split("/")
    if len(parts) < 2 or parts[0] not in SOURCE_DIRECTORIES or any(part.startswith(".") for part in parts[:-1]):
        return OUTSIDE_SCAN
    for bundle in completed:
        if path.startswith(bundle + "/") and not path.startswith(f"{bundle}/{FEEDBACK_DIRECTORY}/"):
            return OUTSIDE_SCAN
    return None


def _references(path: str, text: str) -> list[Reference]:
    """The references the handoff's ID rewrite reads: fields, prose and provenance of a document, or the prose
    references of a file that declares no ID."""
    document = parse_document(path, text)
    if document is not None:
        return [*document.references, *document.provenance]
    block = locate(text)
    start, first_line = (block.end, block.body_line) if block is not None else (0, 1)
    return body_references(text, path=path, start=start, first_line=first_line)


def normalize(path: str, text: str, declared: Collection[str]) -> str:
    """``text`` with the replacement map applied: ``PROP-<slug>`` to a declared ``SPEC-<slug>``, ``[ID]`` to
    `` `ID` ``. Raises ``UnreadableText`` when the frontmatter does not parse."""
    try:
        references = _references(path, text)
    except FrontmatterError as exc:
        raise UnreadableText(path) from exc
    mapping: dict[str, str] = {}
    for reference in references:
        target = reference.target
        new = target
        if target.startswith(PROPOSAL_PREFIX):
            candidate = SPEC_PREFIX + target.removeprefix(PROPOSAL_PREFIX)
            if candidate in declared:
                new = candidate
        if new != target or reference.bracket:
            mapping[target] = new
    return rewrite(text, references, mapping) if mapping else text


def decode(data: bytes) -> str:
    """``data`` as UTF-8 text; raises ``UnreadableText`` otherwise."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise UnreadableText("not UTF-8") from exc


def side_state(path: str, base: bytes, side: bytes | None, declared: Collection[str], *, same_mode: bool) -> SideState:
    """How the side's stage ``side`` (``None`` when the side deleted the path) relates to the merge base ``base``."""
    if side is None:
        return SideState.DELETED
    if side == base and same_mode:
        return SideState.SAME
    try:
        base_text, side_text = normalize(path, decode(base), declared), normalize(path, decode(side), declared)
    except UnreadableText:
        return SideState.UNREADABLE
    return SideState.ID_ONLY if same_mode and side_text == base_text else SideState.CONTENT


def decide(task: SideState, base: SideState) -> tuple[str | None, str | None]:
    """``(kept side, None)`` for a settled path, ``(None, reason)`` for one left unmerged.

    If one side is ID-only the other side wins unchanged; if both are, the base side wins.
    """
    if task is SideState.ID_ONLY:
        return BASE, None
    if base is SideState.ID_ONLY:
        return TASK, None
    if SideState.UNREADABLE in (task, base):
        return None, UNREADABLE
    return None, REASON_CONTENT
