"""Documents and the references between them."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from devkit_docs.base.layout import PROPOSALS, bundle_of, is_proposal_anchor, is_spec_anchor, unnamespaced
from devkit_docs.features.documents.models.ids import Kind, is_word_led_slug

# Frontmatter fields the parser recognizes as document identity, in precedence order.
IDENTITY_FIELDS = ("id", "reconcile_id")

# The invariant documents a capability follows; one way, so no other kind declares it.
INVARIANTS = "invariants"

# Frontmatter fields that reference other documents. A list field holds IDs, a scalar field one ID.
LIST_FIELDS = (
    "usecases",
    "capabilities",
    "related_usecases",
    "related_capabilities",
    "depends_on",
    "proposals",
    "related_designs",
    "related_domains",
    "related_operations",
    INVARIANTS,
    "related",
)
SCALAR_FIELDS = ("spec", "plan")
# Where a document came from: an edge of its history, not of the current contract.
PROVENANCE_FIELDS = ("proposal", "decomposed_from", "supersedes")
# Previous or alternate IDs of the document itself: identity, never a reference (``ADR-document-id-aliases``).
ALIASES = "aliases"
BODY = "body"
KNOWLEDGE_PAGE_TYPES = ("concept", "method", "pattern", "standard", "case")


@dataclass(frozen=True, slots=True)
class Reference:
    """One mention of ``target`` in ``source``'s document at ``path``.

    ``field`` is the frontmatter field, or ``body`` for prose. ``line`` and ``column`` are 1-based; ``start`` and
    ``end`` are character offsets of the ID in the document text (for a quoted frontmatter value, the quotes are
    included), so a rewrite replaces exactly what was read. ``bracket`` marks a ``[ID]`` body reference rather than
    the canonical `` `ID` ``.

    A rule citation (``<document ID>#<fragment>``, ``ADR-rule-references``) keeps the document ID as ``target`` with its
    offsets; ``rule`` is the fragment as written, valid slug or not, and ``rule_end`` the offset after it. Both are
    ``None`` for a reference to a whole document. Knowledge citations use ``entry`` and ``entry_end``
    for the explicit key and exclusive end instead.
    """

    target: str
    source: str
    path: str
    field: str
    line: int
    column: int
    start: int
    end: int
    bracket: bool = False
    rule: str | None = None
    rule_end: int | None = None
    entry: str | None = None
    entry_end: int | None = None

    def to_dict(self) -> dict[str, object]:
        return {
            "target": self.target,
            "source": self.source,
            "path": self.path,
            "field": self.field,
            "line": self.line,
            "column": self.column,
            "bracket": self.bracket,
            "rule": self.rule,
            "entry": self.entry,
        }


@dataclass(frozen=True, slots=True)
class Rule:
    """One rule of a capability or invariant document (``ADR-capability-rule-ids``): a column-0 numbered item opening with a bold span.

    ``name`` is the bold span's content and ``declared`` the text of the explicit ``{#...}`` ID suffix written right
    after it (``None`` without one, ``ADR-explicit-rule-ids``). ``slug`` is the rule's ID fragment,
    ``ids.effective_rule_slug(name, declared)``: the declared ID when it is valid, ``""`` when it is malformed, else
    the name's ``ids.rule_slug`` (``""`` when the name yields none). ``line`` is the 1-based line of the item and
    ``end_line`` the last non-blank line of its extent.

    ``marker`` is the keyword of the bracket right after the bold span (``ADR-bare-planned-markers``,
    ``ADR-opt-in-contract-links``): ``"planned"``, ``"partial"`` or ``None``; it names no work item. ``malformed``
    tells a bracket at the marker position that does not match the grammar (any argument, a legacy
    ``[planned: <ID>]`` included, a wrong separator or a missing ``]``).
    """

    slug: str
    name: str
    line: int
    end_line: int
    marker: str | None = None
    malformed: bool = False
    declared: str | None = None


@dataclass(frozen=True, slots=True)
class KnowledgeEntry:
    """A glossary heading and its inclusive line range. Keep invalid declarations for diagnostics."""

    key: str | None
    name: str
    line: int
    end_line: int

    @property
    def valid(self) -> bool:
        return bool(self.name) and self.key is not None and is_word_led_slug(self.key)


@dataclass(frozen=True, slots=True)
class Issue:
    """A malformed reference field the parser skipped; the rules report it."""

    line: int
    message: str


@dataclass(slots=True)
class Document:
    """A Markdown file under ``docs/`` or ``specs/`` whose frontmatter declares a well-formed ID.

    ``id`` is the frontmatter ``id`` (``reconcile_id`` for a reconcile file), ``path`` workspace-relative.
    ``frontmatter`` is the parsed header as it is. ``references`` are the edges of the current contract (reference
    fields and prose), ``provenance`` the proposal and Unit origin fields retained outside the current reference graph.
    ``aliases`` are the well-formed previous or alternate IDs the document declares, ``alias_spans`` their
    ``(start, end)`` character offsets in the text (the quotes of a quoted item included), and ``alias_issues`` the
    malformed ``aliases`` items the parser left out: identity issues, reported over every document. ``rules`` are the
    rules of a capability or invariant document in document order (empty for any other kind). A parsed document is shared between index loads
    of the same text and is never modified afterwards.
    """

    id: str
    path: str
    kind: Kind
    frontmatter: dict[str, Any]
    references: list[Reference] = field(default_factory=list)
    provenance: list[Reference] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)
    aliases: tuple[str, ...] = ()
    alias_spans: tuple[tuple[int, int], ...] = ()
    alias_issues: list[Issue] = field(default_factory=list)
    rules: tuple[Rule, ...] = ()
    entries: tuple[KnowledgeEntry, ...] = ()

    @property
    def topic(self) -> str:
        """The immediate directory of a knowledge document, independent of namespace."""
        return self.path.rpartition("/")[0].rpartition("/")[2] if self.kind is Kind.KNOWLEDGE else ""

    @property
    def knowledge_type(self) -> str:
        return _text(self.frontmatter.get("type")) if self.kind is Kind.KNOWLEDGE else ""

    @property
    def layout_path(self) -> str:
        """The path used to recognize an anchor, projected only for pinned historical documents."""
        return self.path

    @property
    def proposals(self) -> tuple[str, ...]:
        """Direct milestone members in declaration order, excluding incidental prose references."""
        return tuple(ref.target for ref in self.references if ref.field == "proposals")

    @property
    def status(self) -> str:
        return _text(self.frontmatter.get("status"))

    @property
    def title(self) -> str:
        return _text(self.frontmatter.get("title"))

    @property
    def summary(self) -> str:
        """The frontmatter ``summary``: one or two English sentences saying what the document defines."""
        return _text(self.frontmatter.get("summary"))

    @property
    def area(self) -> str:
        return _text(self.frontmatter.get("area"))

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "kind": str(self.kind),
            "path": self.path,
            "status": self.status,
            "title": self.title,
            "area": self.area,
            "summary": self.summary,
        }


def _text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def is_unit_anchor(document: Document) -> bool:
    """A proposal or spec anchor (``base.layout``), excluding target blueprints and other bundle files: a proposal
    bundle's ``proposal.md`` under ``docs/work/proposals/`` or a namespace's ``docs/packages/<name>/work/proposals/``, and a
    global single-file proposal only when its file stem is its ID."""
    if document.kind is Kind.SPEC:
        return is_spec_anchor(document.path)
    path = unnamespaced(document.layout_path)
    return (
        document.kind is Kind.PROPOSAL
        and is_proposal_anchor(path)
        and (bundle_of(path) is not None or document.layout_path == f"{PROPOSALS}/{document.id}.md")
    )
