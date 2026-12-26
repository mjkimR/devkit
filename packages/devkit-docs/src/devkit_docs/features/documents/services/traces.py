"""The state of a decision outcome trace against the index (``CAP-DOCS-document-model#trace-state``).

A trace marked ``(planned)`` or naming a drafted rule (``the **<name>** draft``) is ``stale`` once what it names has
landed: every rule it names resolves, by fragment or by bold rule name (``ADR-explicit-rule-ids``: a name matches the
one rule whose bold name derives the same non-empty slug, else the one whose bold name is the same text, so a rule
with an explicit ID is found by its name), to a rule of a current document that is not planned, or, when it names no rule, every document it names is a current document whose status is not ``planned``.
Otherwise it stays ``planned``. Any other trace is ``restated``. ``RULE-*`` targets resolve to no document, so they
never make a trace stale. Nothing here reads a file: ``decision_traces`` reads the decisions through the index's
repository helper.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from devkit_docs.features.documents.models.ids import rule_id, rule_slug
from devkit_docs.features.documents.models.kinds import living_status
from devkit_docs.features.documents.models.model import Document, Rule
from devkit_docs.features.documents.models.rules import PLANNED
from devkit_docs.features.documents.models.traces import ARROW, OutcomeTrace, TraceTarget
from devkit_docs.features.documents.repositories.index import DocumentIndex

RESTATED = "restated"
STALE = "stale"
TRACE_STATES: tuple[str, ...] = (RESTATED, PLANNED, STALE)
"""Every trace state, in report order; ``planned`` is the rule-status word."""


@dataclass(frozen=True)
class ResolvedTarget:
    """A trace target as the index reads it: its canonical document (``None`` when no single current document
    declares it), the rule IDs it names that resolve to a rule that is not planned, and whether every rule or, without
    rules, the document itself has landed."""

    target: TraceTarget
    document: Document | None
    rules: tuple[str, ...]
    landed: bool


def _current(index: DocumentIndex, written: str) -> Document | None:
    found = index.canonical(written)
    if found is None or index.is_browsing_historical(found[0]):
        return None
    return found[0]


def _planned_document(document: Document) -> bool:
    return living_status(document.frontmatter.get("status")) == PLANNED


def _rule(document: Document, slug: str) -> Rule | None:
    found = [rule for rule in document.rules if rule.slug == slug]
    return found[0] if len(found) == 1 else None


def _named(document: Document, name: str) -> Rule | None:
    """The one rule of ``document`` that the bold rule name ``name`` names, with an ID no other rule shares: the one
    rule whose bold name derives the same non-empty slug, else the one rule whose bold name is the same text."""
    slug = rule_slug(name)
    found = [rule for rule in document.rules if slug and rule_slug(rule.name) == slug]
    if len(found) != 1:
        found = [rule for rule in document.rules if rule.name.strip() == name.strip()]
    if len(found) != 1 or not found[0].slug:
        return None
    return _rule(document, found[0].slug)


def resolve_target(index: DocumentIndex, target: TraceTarget) -> ResolvedTarget:
    """Read ``target`` against ``index``: a rule lands when it resolves to exactly one rule of a current document
    that is not planned (its capability not ``status: planned``, the rule not marked ``[planned]``); a target naming
    no rule lands when its document is current and not ``status: planned``."""
    document = _current(index, target.document)
    if document is None:
        return ResolvedTarget(target, None, (), False)
    if not target.names_rules:
        return ResolvedTarget(target, document, (), not _planned_document(document))
    named = [_rule(document, slug) if slug else None for slug in target.slugs]
    named += [_named(document, name) for name in (*target.titles, *target.drafts)]
    landed: list[str] = []
    for rule in named:
        if rule is None or rule.marker == PLANNED or _planned_document(document):
            return ResolvedTarget(target, document, tuple(landed), False)
        landed.append(rule_id(document.id, rule.slug))
    return ResolvedTarget(target, document, tuple(dict.fromkeys(landed)), True)


def trace_state(index: DocumentIndex, trace: OutcomeTrace) -> str:
    """``restated``, ``planned`` or ``stale`` for ``trace`` (module docstring)."""
    if not (trace.planned or trace.drafted):
        return RESTATED
    resolved = [resolve_target(index, target) for target in trace.targets]
    naming = [item for item in resolved if item.target.names_rules]
    considered = naming or resolved
    return STALE if considered and all(item.landed for item in considered) else PLANNED


def replacement(index: DocumentIndex, trace: OutcomeTrace) -> str:
    """The backticked trace that replaces a stale ``trace``'s marker: each landed rule as `` `<document ID>#<slug>` ``, a
    landed document named without rules as `` `<ID>` `` with its section text, any other target as written, and the
    keyword in parentheses."""
    parts: list[str] = []
    for item in (resolve_target(index, target) for target in trace.targets):
        section = f" {item.target.section}" if item.target.section else ""
        if item.rules and item.landed:
            parts.append(" and ".join(f"`{rule}`" for rule in item.rules))
        elif item.document is not None and item.landed:
            parts.append(f"`{item.document.id}`{section}")
        else:
            parts.append(f"{item.target.document}{section}")
    keyword = f" ({trace.keyword})" if trace.keyword else ""
    return f"{ARROW} {'; '.join(parts)}{keyword}"


def targets_into(index: DocumentIndex, trace: OutcomeTrace, documents: Iterable[str]) -> bool:
    """Whether a target of ``trace`` names one of the document IDs ``documents`` (an alias counting as its document)."""
    wanted = set(documents)
    return any(index.canonical_id(target.document) in wanted for target in trace.targets)
