"""``devkit docs show``: one lookup per capability rule after one collection (``ADR-rule-show``).

Each lookup holds the rule's computed status, marker and work, the decisions cited inside its extent, its rule and
document entrypoints, its collected tests and its text as written. Every argument is resolved before the collection
runs, and every failing argument is returned, so a wrong ID costs no collection. Only the evidence sources the rule
arguments' capabilities route to run. A collection that cannot run turns into the warning
``RULE_EVIDENCE_UNCOLLECTED``: the lookups are still produced, without tests and with only the status a marker gives.
An unavailable source keeps the rest of the collection: its ``EVIDENCE_SOURCE_UNAVAILABLE`` is returned and the
untested rules of its scope have no status (``ADR-unavailable-evidence-source``).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase

from devkit_docs.base.errors import DEVKIT
from devkit_docs.features.documents import Document, DocumentIndex, Kind, Rule
from devkit_docs.features.documents.models.ids import split_citation
from devkit_docs.features.evidence.models.errors import (
    EvidenceCollectionFailedError,
    EvidenceCollectionUnavailableError,
    EvidencePluginDisabledError,
    EvidenceSourceFailedError,
    RuleEvidenceUncollectedWarning,
)
from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.repositories.collection import git_head
from devkit_docs.features.evidence.services.entrypoints import rule_entrypoints
from devkit_docs.features.evidence.services.status import planned_document, scoped_status
from devkit_docs.features.evidence.usecases.collect import CollectEvidenceUseCase

DECISION_KINDS = (Kind.DECISION, Kind.PROPOSAL_DECISION)
RULE, DOCUMENT = "rule", "document"
"""The sources of an entrypoint: the rule's own ``Entrypoints:`` line, or the capability's frontmatter."""
_UNCOLLECTED = (
    EvidenceCollectionFailedError,
    EvidencePluginDisabledError,
    EvidenceCollectionUnavailableError,
    EvidenceSourceFailedError,
)


@dataclass(frozen=True)
class RuleLookup:
    """One shown rule. ``tests`` is ``None`` when no collection ran; ``entrypoints`` are ``(path, source)`` pairs, rule
    paths first; ``text`` the rule's lines as written; ``uncollected_scope`` when an unavailable source's scope holds
    its capability."""

    document: Document
    rule: Rule
    alias: str | None
    work_status: str | None
    tests: tuple[EvidenceTest, ...] | None
    decisions: tuple[Document, ...]
    entrypoints: tuple[tuple[str, str], ...]
    text: tuple[str, ...]
    uncollected_scope: bool = False

    @property
    def id(self) -> str:
        return DocumentIndex.rule_id(self.document, self.rule)

    @property
    def status(self) -> str | None:
        return scoped_status(
            self.rule, self.tests, planned=planned_document(self.document), uncollected=self.uncollected_scope
        )

    def _count(self, kind: str) -> int | None:
        if self.tests is None:
            return None
        if kind == "counted":
            return sum(test.counted for test in self.tests)
        if kind == "excluded":
            return sum(not test.counted for test in self.tests)
        return sum(test.conditional for test in self.tests)

    @property
    def counted(self) -> int | None:
        return self._count("counted")

    @property
    def excluded(self) -> int | None:
        return self._count("excluded")

    @property
    def conditional(self) -> int | None:
        return self._count("conditional")

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "document": self.document.id,
            "slug": self.rule.slug,
            "name": self.rule.name,
            "path": self.document.path,
            "line": self.rule.line,
            "document_status": self.document.status,
            "alias": self.alias,
            "status": self.status,
            "marker": self.rule.marker,
            "work": self.rule.work,
            "work_status": self.work_status,
            "counted": self.counted,
            "excluded": self.excluded,
            "conditional": self.conditional,
            "decisions": [
                {"id": decision.id, "status": decision.status, "path": decision.path} for decision in self.decisions
            ],
            "entrypoints": [{"path": path, "source": source} for path, source in self.entrypoints],
            "tests": [test.report_dict() for test in self.tests or ()],
            "text": "\n".join(self.text),
        }


@dataclass(frozen=True)
class RuleShow:
    """The lookups in first-argument order with the collection's ``collected`` count (``None`` without one) and the
    workspace ``head``; ``errors`` holds every argument error, in which case ``rules`` is empty and nothing was
    collected."""

    head: str | None
    collected: int | None
    rules: list[RuleLookup] = field(default_factory=list)
    errors: list[AdvisoryError] = field(default_factory=list)
    notices: list[AdvisoryError] = field(default_factory=list)


Named = tuple[Document, Rule, str | None]


def _resolve(index: DocumentIndex, ids: Sequence[str]) -> tuple[list[Named], list[AdvisoryError]]:
    """The rule each argument names, once per canonical rule in first-argument order, and every argument error."""
    named: dict[str, Named] = {}
    errors: list[AdvisoryError] = []
    for written in ids:
        try:
            if split_citation(written) is None:
                document = index.resolve(written)
                raise ArgumentError(
                    f"{written} is a {document.kind} document; show takes rule IDs <CAP ID>#<slug>",
                    target_files=[written],
                    fix=f"Pass a rule ID <CAP ID>#<slug>; {DEVKIT} docs evidence <CAP ID> lists the rules of a capability",
                )
            document, rule, alias = index.lookup_rule(written)
        except AdvisoryError as error:
            errors.append(error)
            continue
        named.setdefault(DocumentIndex.rule_id(document, rule), (document, rule, alias))
    return list(named.values()), errors


def _decisions(index: DocumentIndex, document: Document, rule: Rule) -> tuple[Document, ...]:
    """The decisions (ADR, PADR) the body references inside ``rule``'s extent resolve to, once each, in citation
    order; a reference that resolves to nothing or to another kind is left out."""
    found: dict[str, Document] = {}
    for ref in sorted(document.references, key=lambda ref: (ref.line, ref.column)):
        if ref.field != "body" or not rule.line <= ref.line <= rule.end_line:
            continue
        target = index.canonical(ref.target)
        if target is not None and target[0].kind in DECISION_KINDS:
            found.setdefault(target[0].id, target[0])
    return tuple(found.values())


def _work_status(index: DocumentIndex, rule: Rule) -> str | None:
    target = index.canonical(rule.work) if rule.work else None
    return (target[0].status or None) if target is not None else None


def _document_entrypoints(document: Document) -> list[str]:
    value = document.frontmatter.get("entrypoints")
    if isinstance(value, str):
        return [value]
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


class ShowRulesUseCase(BaseUseCase):
    """ShowRules execution boundary: the lookup of every rule ``ids`` name, after one collection of ``root``."""

    def __init__(self, collect: CollectEvidenceUseCase | None = None) -> None:
        self._collect = collect or CollectEvidenceUseCase()

    def execute(self, root: Path, ids: Sequence[str]) -> RuleShow:
        index = DocumentIndex.load(root)
        named, errors = _resolve(index, ids)
        notices: list[AdvisoryError] = list(index.problems)
        if errors:
            return RuleShow(None, None, errors=errors, notices=notices)
        evidence: EvidenceIndex | None
        try:
            evidence = self._collect.execute(index.root, index, {document.id for document, _, _ in named})
        except _UNCOLLECTED as cause:
            evidence = None
            notices.append(
                RuleEvidenceUncollectedWarning(
                    f"rule evidence was not collected ({cause.code}): {cause.message}", fix=cause.fix
                )
            )
        else:
            notices.extend(source.notice for source in evidence.unavailable)
        texts: dict[str, list[str]] = {}
        lookups: list[RuleLookup] = []
        for document, rule, alias in named:
            if document.path not in texts:
                texts[document.path] = _read(index.root / document.path)
            text = texts[document.path]
            rule_id = DocumentIndex.rule_id(document, rule)
            own = rule_entrypoints(index.root, "\n".join(text), rule, rule_id, document.path)
            notices.extend(own.invalid)
            entrypoints = [(path, RULE) for path in own.paths]
            entrypoints += [(path, DOCUMENT) for path in _document_entrypoints(document)]
            tests = evidence.tests(rule_id) if evidence is not None else None
            lookups.append(
                RuleLookup(
                    document=document,
                    rule=rule,
                    alias=alias,
                    work_status=_work_status(index, rule),
                    tests=tests,
                    decisions=_decisions(index, document, rule),
                    entrypoints=tuple(entrypoints),
                    text=tuple(text[rule.line - 1 : rule.end_line]),
                    uncollected_scope=evidence is not None and evidence.uncollected(document.id),
                )
            )
        collected = evidence.collected if evidence is not None else None
        return RuleShow(git_head(index.root), collected, lookups, [], notices)


def _read(path: Path) -> list[str]:
    """The lines of the document at ``path`` without line endings; none when it cannot be read any more."""
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []
