"""The document ID grammar: ``<PREFIX>-<slug>``, the prefix naming the document kind.

An ID starts with one of the prefixes below, a dash, then a letter or digit
followed by letters, digits, ``_`` and ``-``. Path and naming conventions per
kind (``CAP-<AREA>-<slug>`` under ``docs/behavior/capabilities/<area>/``, dated
partitions for decisions and specs) are checked by the rules, not here: the
index accepts any well-formed ID wherever it is declared. ``Kind`` and the facts of each
kind live in ``kinds``.

A capability rule has the ID ``<capability ID>#<slug>`` (``ADR-capability-rule-ids``): ``rule_slug`` derives the slug
from the rule's bold name, ``is_rule_slug`` tells a valid one and ``effective_rule_slug`` applies an explicit
``{#<id>}`` suffix written after the name, which replaces the derived slug (``ADR-explicit-rule-ids``). A rule citation is a capability ID, ``#`` and a
fragment (``ADR-rule-references``): ``CITATION_SOURCE`` matches one inside a code span or bracket and
``split_citation`` splits an exact one. Only the ``CAP`` prefix takes a fragment.
"""

from __future__ import annotations

import re
import unicodedata

from devkit_docs.features.documents.models.kinds import Kind, definitions

__all__ = [
    "CITATION_SOURCE",
    "ID_PATTERN",
    "ID_SOURCE",
    "PREFIXES",
    "RULE_PREFIX",
    "Kind",
    "effective_rule_slug",
    "is_id",
    "is_legacy_id",
    "is_rule_slug",
    "is_word_led_slug",
    "kind_of",
    "legacy_references",
    "rule_id",
    "rule_slug",
    "split_citation",
    "word_led",
]

# Built from the kind table at import (``ADR-kind-definition-table-keyed-on-the-declared-kind-enum``), in its order.
PREFIXES: dict[str, Kind] = {row.prefix: row.kind for row in definitions()}

ID_SOURCE = rf"(?:{'|'.join(PREFIXES)})-[A-Za-z0-9][A-Za-z0-9_-]*"
ID_PATTERN = re.compile(rf"^{ID_SOURCE}$")

# The one prefix whose IDs take a rule fragment; any other ``ID#...`` is not a citation.
RULE_PREFIX = "CAP"
# A rule citation: the capability ID (group 1), ``#`` and the fragment as written (group 2), every character up to the
# end of the code span or bracket. A fragment never holds a backtick, a bracket or a line break, so a code span and a
# bracket citation never overlap.
CITATION_SOURCE = rf"({RULE_PREFIX}-[A-Za-z0-9][A-Za-z0-9_-]*)#([^`\[\]\n]*)"
_CITATION = re.compile(rf"^{CITATION_SOURCE}$")
_RULE_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*", re.ASCII)
_NOT_SLUG = re.compile(r"[^a-z0-9]+")

# Date- or number-based references that are never valid identifiers (``RULE-id-convention`` reports them, and an
# alias of that form is refused, so the two never disagree).
_LEGACY_REF = re.compile(
    r"\b(SPEC-\d{8}(?:-[a-z0-9-]+)?|FB-\d{8}(?:-[a-z0-9-]+)?|P?ADR-\d{4}|UC-\d{3,}|CAP-[A-Z0-9]+-\d{3,}|(?:DESIGN|DOMAIN|OPS)-\d+(?:-[a-z0-9-]+)?)\b",
    re.ASCII,
)
# The arc42 chapter number is part of an architecture slug: ARCH-03-context is valid, a bare ARCH-03 is not.
_ARCH_REF = re.compile(r"\bARCH-\d{2}(?:-[0-9a-z]+)*", re.ASCII)
_ARCH_SUBDOCUMENT = re.compile(r"^-[1-9](?=-|$)")
_HAS_LETTER = re.compile(r"[a-z]")
_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*", re.ASCII)


def word_led(slug: str) -> bool:
    """Whether the first ``-`` segment of ``slug`` has a letter: ``001-foo`` is a retired sequence number, and
    ``2024-budget`` reads as the number-based ``2024``."""
    return _HAS_LETTER.search(slug.split("-", 1)[0]) is not None


def is_word_led_slug(value: str) -> bool:
    """Whether ``value`` is a kebab-case slug (``[a-z0-9]`` words joined by ``-``) whose first segment has a letter."""
    return _SLUG.fullmatch(value) is not None and word_led(value)


def is_id(value: str) -> bool:
    """Whether ``value`` is a well-formed document ID."""
    return ID_PATTERN.match(value) is not None


def split_citation(value: str) -> tuple[str, str] | None:
    """The capability ID and the fragment of ``value`` when the whole value is a rule citation, else ``None``. The
    fragment is returned as written, valid slug or not."""
    match = _CITATION.match(value)
    return (match.group(1), match.group(2)) if match is not None else None


def rule_slug(name: str) -> str:
    """The slug of a rule's bold ``name``: code-span text kept without its backticks, apostrophes dropped, ASCII-folded
    (NFKD, non-ASCII dropped), lower-cased, every other run of characters outside ``[a-z0-9]`` turned into one ``-``
    and ``-`` trimmed at both ends. ``""`` when nothing remains (an invalid name)."""
    text = name.replace("`", "").replace("'", "").replace("\u2019", "")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return _NOT_SLUG.sub("-", text).strip("-")


def is_rule_slug(value: str) -> bool:
    """Whether ``value`` is a valid rule slug: ``[a-z0-9]`` words joined by single ``-``."""
    return _RULE_SLUG.fullmatch(value) is not None


def effective_rule_slug(name: str, declared: str | None) -> str:
    """The slug of a rule named ``name`` whose explicit ``{#...}`` suffix holds ``declared`` (``None`` without one):
    ``declared`` when it is a valid slug, ``""`` when it is not (a malformed explicit ID gives the rule no ID), else
    ``rule_slug(name)``."""
    if declared is None:
        return rule_slug(name)
    return declared if is_rule_slug(declared) else ""


def rule_id(document_id: str, slug: str) -> str:
    """The ID of the rule ``slug`` of the capability ``document_id``."""
    return f"{document_id}#{slug}"


def kind_of(document_id: str) -> Kind | None:
    """The kind named by the prefix of a well-formed ID, else ``None``."""
    if not is_id(document_id):
        return None
    return PREFIXES[document_id.split("-", 1)[0]]


def legacy_references(text: str) -> list[re.Match[str]]:
    """The date- or number-based identifier references in ``text`` (one line), in order."""
    found = list(_LEGACY_REF.finditer(text))
    for match in _ARCH_REF.finditer(text):
        rest = match.group(0)[len("ARCH-") + 2 :]
        rest = _ARCH_SUBDOCUMENT.sub("", rest, count=1)
        if not _HAS_LETTER.search(rest):
            found.append(match)
    return sorted(found, key=lambda match: match.start())


def is_legacy_id(value: str) -> bool:
    """Whether ``value`` contains a date- or number-based identifier form ``RULE-id-convention`` reports."""
    return bool(legacy_references(value))
