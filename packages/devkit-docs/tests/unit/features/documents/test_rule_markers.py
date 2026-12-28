"""Bare planned and partial markers on capability rule titles (``SPEC-planned-rule-markers`` AC-01 to AC-03,
``SPEC-decouple-planned-rule-markers`` AC-01 to AC-03)."""

from __future__ import annotations

import json

import pytest

from devkit_docs.features.documents import Document, Rule, parse_document
from devkit_docs.features.documents.repositories.memo import decode_entry, digest, encode_entry


def _capability(body: str, document_id: str = "CAP-A-x") -> str:
    return f"---\nid: {document_id}\nstatus: active\n---\n{body}"


def _document(
    body: str, path: str = "docs/behavior/capabilities/a/CAP-A-x.md", document_id: str = "CAP-A-x"
) -> Document:
    document = parse_document(path, _capability(body, document_id))
    assert document is not None
    return document


def _markers(body: str) -> list[tuple[str, str | None, bool]]:
    return [(rule.slug, rule.marker, rule.malformed) for rule in _document(body).rules]


@pytest.mark.contract("CAP-DOCS-document-model#rule-markers")
def test_each_accepted_position_and_both_keywords() -> None:
    body = (
        "1. **A**: [planned] text\n"
        "2. **B.** [planned] text\n"
        "3. **C** [partial] text\n"
        "4. **D**: [planned] [partial] text\n"
        "5. **E**:  [planned]  text\n"
        "6. **F**: no marker [planned]\n"
    )
    assert _markers(body) == [
        ("a", "planned", False),
        ("b", "planned", False),
        ("c", "partial", False),
        ("d", "planned", False),
        ("e", "planned", False),
        ("f", None, False),
    ]


@pytest.mark.contract("CAP-DOCS-document-model#rule-markers", "CAP-DOCS-document-model#rule-name")
def test_the_marker_never_changes_the_rule_name_or_slug() -> None:
    rules = _document("1. **Use `--force` now**: [planned] text\n   more\n").rules
    assert rules == (Rule("use-force-now", "Use `--force` now", 1 + 4, 2 + 4, "planned", False),)


@pytest.mark.contract("CAP-DOCS-document-model#marker-record")
def test_a_rule_record_has_no_work_field() -> None:
    (rule,) = _document("1. **A** [planned: SPEC-x] text\n").rules
    assert not hasattr(rule, "work")
    assert (rule.marker, rule.malformed) == ("planned", True)


@pytest.mark.parametrize(
    "body",
    [
        "```\n1. **A**: [planned] text\n```\n",
        "    1. **A**: [planned] text\n",
        "<!--\n1. **A**: [planned] text\n-->\n",
        "<!-- 1. **A**: [planned] text -->\n",
        "- **A**: [planned] text\n",
        "1. **A**: text\n   1. **N**: [planned] nested\n",
        "1. A: [planned] unnamed\n",
        "Prose **A**: [planned] text\n",
        "1. **A** [planned]: a link label\n",
        "1. **A**: [partially done] text\n",
        "1. **A**: [plannedx] text\n",
        "1. **A**: \\[planned] escaped\n",
        "1. **A**: `[planned]` in code\n",
        "1. **A**:[planned] no whitespace\n",
        "1. **A**: text [planned]\n",
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes")
def test_text_elsewhere_is_never_a_marker(body: str) -> None:
    assert all(rule.marker is None for rule in _document(body).rules)


@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes")
def test_other_document_kinds_have_no_markers() -> None:
    document = _document("1. **A**: [planned] text\n", "docs/behavior/usecases/a/UC-a.md", "UC-a")
    assert document.rules == ()


@pytest.mark.parametrize(
    ("line", "marker"),
    [
        ("1. **G**: [planned: PROP-x] text\n", "planned"),
        ("1. **G** [planned: SPEC-x] text\n", "planned"),
        ("1. **G**: [planned:] text\n", "planned"),
        ("1. **G**: [planned: PROP-a PROP-b] text\n", "planned"),
        ("1. **G**: [planned - PROP-x] text\n", "planned"),
        ("1. **G**: [planned PROP-x] text\n", "planned"),
        ("1. **G**: [planned: prop-x] text\n", "planned"),
        ("1. **G**: [planned: `PROP-x`] text\n", "planned"),
        ("1. **G**: [planned: PROP-x text\n", "planned"),
        ("1. **G**: [partial: PROP-x] text\n", "partial"),
        ("1. **G**: [partial on macOS] text\n", "partial"),
        ("1. **G**: [partial text\n", "partial"),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes")
def test_a_keyword_bracket_with_an_argument_is_a_malformed_marker(line: str, marker: str) -> None:
    assert _markers(line) == [("g", marker, True)]


@pytest.mark.parametrize(
    ("line", "after"),
    [
        ("1. **A**: [planned: PROP-x] cites `UC-b`\n", ["UC-b"]),
        ("1. **A**: [planned: `PROP-x`] cites `UC-b`\n", ["UC-b"]),
        ("1. **A**: [planned: [PROP-x]] cites `UC-b`\n", ["UC-b"]),
        ("1. **A**: [planned: `PROP-x` cites `UC-b`\n", []),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes", "CAP-DOCS-document-model#marker-record")
def test_text_inside_a_marker_yields_no_reference(line: str, after: list[str]) -> None:
    document = _document("See `UC-a`.\n\n" + line)
    assert [ref.target for ref in document.references] == ["UC-a", *after]
    assert all("marker" not in ref.to_dict() for ref in document.references)


@pytest.mark.contract("CAP-DOCS-document-model#parse-memo", "CAP-DOCS-document-model#marker-record")
def test_markers_round_trip_through_the_memo() -> None:
    text = _capability(
        "1. **A**: [planned] text\n2. **B**: [partial: x] text\n3. **C**: [partial] y\n"
        "4. **D**: [planned: PROP-x] cites `UC-b`\n"
    )
    document = parse_document("docs/behavior/capabilities/a/CAP-A-x.md", text)
    assert document is not None
    entry = json.loads(json.dumps(encode_entry(digest(text), document)))
    assert [len(rule) for rule in entry[2][9]] == [7, 7, 7, 7]
    assert entry[2][10] == []  # No glossary entries on a rule-bearing document.
    assert [len(reference) for reference in entry[2][3]] == [11]
    assert entry[2][3][0][-2:] == [None, None]
    restored = decode_entry("docs/behavior/capabilities/a/CAP-A-x.md", entry)
    assert restored == document
    assert isinstance(restored, Document)
    assert [(r.marker, r.malformed) for r in restored.rules] == [
        ("planned", False),
        ("partial", True),
        ("partial", False),
        ("planned", True),
    ]
    assert [ref.target for ref in restored.references] == ["UC-b"]


@pytest.mark.parametrize(
    "line",
    [
        "1. **G**: [review] text\n",
        "1. **G.** [review] text\n",
        "1. **G** [review] text\n",
        "1. **G**: [review] [planned] text\n",
        "1. **G**: [review: guidance] text\n",
        "1. **G**: [review by humans] text\n",
        "1. **G**: [review text\n",
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#rule-markers", "CAP-DOCS-document-model#marker-lookalikes")
def test_a_retired_review_bracket_is_rule_text(line: str) -> None:
    """``SPEC-opt-in-contract-evidence`` AC-05: ``[review]`` is neither a marker nor a lookalike."""
    assert _markers(line) == [("g", None, False)]
