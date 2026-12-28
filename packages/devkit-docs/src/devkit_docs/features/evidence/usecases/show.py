"""``devkit docs show``: rule evidence, knowledge text and Living Spec documents
(``ADR-rule-show``, ``ADR-active-work-overlay``).

Each rule lookup holds the rule's computed status and marker (no work, ``ADR-bare-planned-markers``), the decisions
cited inside its extent, its own entrypoints and those its document declares (a kind that may declare none, such as an
invariant document, adds none), its collected tests and its text as written; each document lookup its ID, kind, status,
path and title. Every capability named, by itself or by a rule, carries a pointer to each invariant document it follows,
never the text of a followed rule (``ADR-invariant-documents``). Every named document and the document of every named
rule carry their active-work items (``collect_active_work``), computed independently of any marker. Every argument is
resolved before the collection runs, and every failing argument is returned, so a wrong ID costs no collection; a call
naming only documents runs none. Only the evidence sources the rule arguments' documents route to run. A collection
that cannot run turns into the warning ``RULE_EVIDENCE_UNCOLLECTED``: the lookups are still produced, without tests and
with only the status a marker gives. An unavailable source keeps the rest of the collection: its
``EVIDENCE_SOURCE_UNAVAILABLE`` is returned and the untested rules of its scope have no status
(``ADR-unavailable-evidence-source``). A
``planned``-marked rule with a counted test adds the notice ``RULE_PLANNED_LINKED``.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from shlex import quote

from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.base.usecase import BaseUseCase
from devkit_dist.base.invocation import AGENT_INVOCATION as DEVKIT
from devkit_dist.base.invocation import devkit_command

from devkit_docs.features.documents import (
    Document,
    DocumentIndex,
    Kind,
    Rule,
    WorkItem,
    collect_active_work,
    definition,
    kind_of,
)
from devkit_docs.features.documents.models.ids import split_citation, split_entry
from devkit_docs.features.documents.models.model import INVARIANTS, KnowledgeEntry
from devkit_docs.features.documents.repositories.index import read_only_index
from devkit_docs.features.evidence.models.errors import UNCOLLECTED_CAUSES, RuleEvidenceUncollectedWarning
from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.repositories.collection import git_head
from devkit_docs.features.evidence.services.entrypoints import rule_entrypoints
from devkit_docs.features.evidence.services.status import planned_document, planned_linked, scoped_status
from devkit_docs.features.evidence.usecases.collect import CollectEvidenceUseCase

DECISION_KINDS = (Kind.DECISION, Kind.PROPOSAL_DECISION)
DOCUMENT_KINDS = (
    Kind.CAPABILITY,
    Kind.INVARIANT,
    Kind.USECASE,
    Kind.UX,
    Kind.ARCHITECTURE,
    Kind.DECISION,
    Kind.DESIGN,
    Kind.DOMAIN,
    Kind.OPERATIONS,
    Kind.KNOWLEDGE,
)
"""The kinds of document ``show`` takes beside rule IDs."""
RULE, DOCUMENT = "rule", "document"
"""The sources of an entrypoint: the rule's own ``Entrypoints:`` line, or its document's frontmatter."""
UNRESOLVED = "unresolved"
"""The status of a followed ID that names no invariant document."""


@dataclass(frozen=True)
class RuleLookup:
    """One shown rule. ``tests`` is ``None`` when no collection ran; ``entrypoints`` are ``(path, source)`` pairs, rule
    paths first; ``text`` the rule's lines as written; ``uncollected_scope`` when an unavailable source's scope holds
    its document."""

    document: Document
    rule: Rule
    alias: str | None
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
class FollowedInvariant:
    """One invariant document the ``invariants`` field of ``capability`` names: its ID (as written when it resolves to
    no invariant document, ``document`` then ``None``), declared status, rule count and path."""

    capability: str
    written: str
    document: Document | None

    @property
    def id(self) -> str:
        return self.document.id if self.document else self.written

    @property
    def status(self) -> str:
        return self.document.status if self.document else UNRESOLVED

    @property
    def rules(self) -> int | None:
        return sum(1 for rule in self.document.rules if rule.slug) if self.document else None

    @property
    def path(self) -> str | None:
        return self.document.path if self.document else None

    def to_dict(self) -> dict[str, object]:
        return {
            "capability": self.capability,
            "document": self.id,
            "status": self.status,
            "rules": self.rules,
            "path": self.path,
        }


@dataclass(frozen=True)
class DocumentLookup:
    """One shown Living Spec document with the alias it was named by (``None`` for its declared ID)."""

    document: Document
    alias: str | None

    def to_dict(self) -> dict[str, object]:
        document = self.document
        return {
            "id": document.id,
            "kind": str(document.kind),
            "status": document.status,
            "path": document.path,
            "title": document.title,
            "alias": self.alias,
        }


@dataclass(frozen=True)
class KnowledgeLookup(DocumentLookup):
    """A whole knowledge document or one entry, with the source lines for that address."""

    id: str
    line: int
    title: str
    text: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "document": self.document.id,
            "kind": str(self.document.kind),
            "topic": self.document.topic,
            "type": self.document.knowledge_type,
            "path": self.document.path,
            "line": self.line,
            "title": self.title,
            "alias": self.alias,
            "text": "\n".join(self.text),
        }


@dataclass(frozen=True)
class RuleShow:
    """The lookups in first-argument order with the collection's ``collected`` count (``None`` without one) and the
    workspace ``head``; ``active_work`` maps every named document and every named rule's document, in first-argument
    order, to its items; ``invariants`` lists the invariant documents every named capability follows, once per
    capability, in the same order. ``errors`` holds every argument error, in which case nothing was looked up or
    collected."""

    head: str | None
    collected: int | None
    rules: list[RuleLookup] = field(default_factory=list)
    errors: list[AdvisoryError] = field(default_factory=list)
    notices: list[AdvisoryError] = field(default_factory=list)
    documents: list[DocumentLookup] = field(default_factory=list)
    active_work: dict[str, tuple[WorkItem, ...]] = field(default_factory=dict)
    invariants: list[FollowedInvariant] = field(default_factory=list)


Named = tuple[Document, Rule, str | None]


@dataclass
class _Arguments:
    """The rules and documents the arguments name, once each in first-argument order, the documents whose active
    work and followed invariant documents are shown (a rule counting as its document) by ID and every argument
    error."""

    rules: dict[str, Named] = field(default_factory=dict)
    documents: dict[str, tuple[Document, str | None, KnowledgeEntry | None]] = field(default_factory=dict)
    subjects: dict[str, Document] = field(default_factory=dict)
    errors: list[AdvisoryError] = field(default_factory=list)


def _example(address: str) -> str:
    """Keep a malformed fragment in one shell argument in the recovery command."""
    parent, separator, key = address.partition("#")
    return devkit_command(f"docs show {parent}{separator}{quote(key) if separator else ''}")


def _resolve(index: DocumentIndex, ids: Sequence[str], knowledge: str | None) -> _Arguments:
    """Resolve every address before any collection, deduplicating by canonical address."""
    found = _Arguments()
    first_rule = None
    for written in ids:
        try:
            if split_citation(written) is not None:
                first_rule = first_rule or written
                document, rule, alias = index.lookup_rule(written)
                found.rules.setdefault(DocumentIndex.rule_id(document, rule), (document, rule, alias))
            elif split_entry(written) is not None:
                document, entry, alias = index.lookup_entry(written)
                found.documents.setdefault(DocumentIndex.entry_id(document, entry), (document, alias, entry))
            else:
                document, alias = index.lookup(written)
                if document.kind not in DOCUMENT_KINDS:
                    kinds = ", ".join(str(kind) for kind in DOCUMENT_KINDS)
                    raise ArgumentError(
                        f"{written} is a {document.kind} document; show takes rule IDs <document ID>#<slug> and "
                        f"documents of kind {kinds}",
                        target_files=[written],
                        fix=f"Pass a rule ID or a Living Spec document ID; {DEVKIT} docs resolve {written} "
                        "prints its path",
                    )
                found.documents.setdefault(document.id, (document, alias, None))
        except AdvisoryError as error:
            found.errors.append(error)
            continue
        found.subjects.setdefault(document.id, document)
    if knowledge is not None and first_rule is not None:
        found.errors.append(
            ArgumentError(
                "Knowledge and rule IDs require separate show calls because rules collect test evidence",
                target_files=[knowledge, first_rule],
                fix=f"Run {_example(knowledge)} and {_example(first_rule)} separately",
            )
        )
    return found


def _documents(root: Path, arguments: _Arguments) -> list[DocumentLookup]:
    """Read each knowledge source once even when several arguments select different entries."""
    texts: dict[str, list[str]] = {}
    shown: list[DocumentLookup] = []
    for address, (document, alias, entry) in arguments.documents.items():
        if document.kind is not Kind.KNOWLEDGE:
            shown.append(DocumentLookup(document, alias))
            continue
        if document.path not in texts:
            texts[document.path] = _read(root / document.path)
        lines = texts[document.path]
        if entry is None:
            shown.append(KnowledgeLookup(document, alias, address, 1, document.title, tuple(lines)))
        else:
            text = tuple(lines[entry.line - 1 : entry.end_line])
            shown.append(KnowledgeLookup(document, alias, address, entry.line, entry.name, text))
    return shown


def _followed(index: DocumentIndex, document: Document) -> list[FollowedInvariant]:
    """The invariant documents the ``invariants`` field of ``document`` names, in written order and once each; empty
    for a document without the field, which only a capability has. An ID that resolves to no invariant document is kept
    unresolved (``RULE-document-reference`` reports it)."""
    found: dict[str, FollowedInvariant] = {}
    for ref in document.references:
        if ref.field != INVARIANTS:
            continue
        target = index.canonical(ref.target)
        followed = target[0] if target is not None and target[0].kind is Kind.INVARIANT else None
        item = FollowedInvariant(document.id, ref.target, followed)
        found.setdefault(item.id, item)
    return list(found.values())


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


def _document_entrypoints(document: Document) -> list[str]:
    """The paths the frontmatter ``entrypoints`` of ``document`` names; none for a kind that may not declare them."""
    if not definition(document.kind).entrypoints:
        return []
    value = document.frontmatter.get("entrypoints")
    if isinstance(value, str):
        return [value]
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


class ShowRulesUseCase(BaseUseCase):
    """ShowRules execution boundary: the lookup of every rule and document ``ids`` name, after one collection of
    ``root`` when a rule is named, with their active work and followed invariant documents."""

    def __init__(self, collect: CollectEvidenceUseCase | None = None) -> None:
        self._collect = collect or CollectEvidenceUseCase()

    def execute(self, root: Path, ids: Sequence[str]) -> RuleShow:
        knowledge = next((arg for arg in ids if kind_of(arg.partition("#")[0]) is Kind.KNOWLEDGE), None)
        with read_only_index(enabled=knowledge is not None):
            return self._show(root, ids, knowledge)

    def _show(self, root: Path, ids: Sequence[str], knowledge: str | None) -> RuleShow:
        index = DocumentIndex.load(root)
        arguments = _resolve(index, ids, knowledge)
        named = list(arguments.rules.values())
        notices: list[AdvisoryError] = list(index.problems)
        if arguments.errors:
            return RuleShow(None, None, errors=arguments.errors, notices=notices)
        evidence: EvidenceIndex | None = None
        if named:
            try:
                evidence = self._collect.execute(index.root, index, {document.id for document, _, _ in named})
            except UNCOLLECTED_CAUSES as cause:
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
            if (linked := planned_linked(rule_id, rule, tests, document.path)) is not None:
                notices.append(linked)
            lookups.append(
                RuleLookup(
                    document=document,
                    rule=rule,
                    alias=alias,
                    tests=tests,
                    decisions=_decisions(index, document, rule),
                    entrypoints=tuple(entrypoints),
                    text=tuple(text[rule.line - 1 : rule.end_line]),
                    uncollected_scope=evidence is not None and evidence.uncollected(document.id),
                )
            )
        documents = _documents(index.root, arguments)
        work = collect_active_work(index)
        notices.extend(work.notices)
        collected = evidence.collected if evidence is not None else None
        return RuleShow(
            git_head(index.root),
            collected,
            lookups,
            [],
            notices,
            documents,
            {document_id: work.of(document_id) for document_id in arguments.subjects},
            [item for document in arguments.subjects.values() for item in _followed(index, document)],
        )


def _read(path: Path) -> list[str]:
    """The lines of the document at ``path`` without line endings; none when it cannot be read any more."""
    try:
        # Keep Unicode separators inside the same Markdown line as the parser.
        with path.open(encoding="utf-8") as source:
            return [line.removesuffix("\n") for line in source]
    except (OSError, UnicodeDecodeError):
        return []
