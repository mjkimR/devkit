"""Planned and partial markers on capability rule titles (``SPEC-planned-rule-markers`` AC-01 to AC-03)."""

from __future__ import annotations

import json

import pytest

from devkit_docs.features.documents import Document, Rule, parse_document
from devkit_docs.features.documents.repositories.memo import decode_entry, digest, encode_entry


def _capability(body: str, document_id: str = "CAP-A-x") -> str:
    return f"---\nid: {document_id}\nstatus: active\n---\n{body}"


def _document(body: str, path: str = "docs/capabilities/a/CAP-A-x.md", document_id: str = "CAP-A-x") -> Document:
    document = parse_document(path, _capability(body, document_id))
    assert document is not None
    return document


def _markers(body: str) -> list[tuple[str, str | None, str | None, bool]]:
    return [(rule.slug, rule.marker, rule.work, rule.malformed) for rule in _document(body).rules]


@pytest.mark.contract("CAP-DOCS-document-model#rule-markers")
def test_each_accepted_position_and_both_keywords() -> None:
    body = (
        "1. **A**: [planned: PROP-x] text\n"
        "2. **B.** [planned: SPEC-y] text\n"
        "3. **C** [partial] text\n"
        "4. **D**: [planned: PROP-x] [partial] text\n"
        "5. **E**:  [planned:PROP-z]  text\n"
        "6. **F**: no marker [planned: PROP-x]\n"
    )
    assert _markers(body) == [
        ("a", "planned", "PROP-x", False),
        ("b", "planned", "SPEC-y", False),
        ("c", "partial", None, False),
        ("d", "planned", "PROP-x", False),
        ("e", "planned", "PROP-z", False),
        ("f", None, None, False),
    ]


@pytest.mark.contract("CAP-DOCS-document-model#rule-markers", "CAP-DOCS-document-model#rule-name")
def test_the_marker_never_changes_the_rule_name_or_slug() -> None:
    rules = _document("1. **Use `--force` now**: [planned: PROP-x] text\n   more\n").rules
    assert rules == (Rule("use-force-now", "Use `--force` now", 1 + 4, 2 + 4, "planned", "PROP-x", False),)


@pytest.mark.parametrize(
    "body",
    [
        "```\n1. **A**: [planned: PROP-x] text\n```\n",
        "    1. **A**: [planned: PROP-x] text\n",
        "<!--\n1. **A**: [planned: PROP-x] text\n-->\n",
        "<!-- 1. **A**: [planned: PROP-x] text -->\n",
        "- **A**: [planned: PROP-x] text\n",
        "1. **A**: text\n   1. **N**: [planned: PROP-x] nested\n",
        "1. A: [planned: PROP-x] unnamed\n",
        "Prose **A**: [planned: PROP-x] text\n",
        "1. **A** [planned: PROP-x]: a link label\n",
        "1. **A**: [partially done] text\n",
        "1. **A**: [plannedx: PROP-x] text\n",
        "1. **A**: \\[planned: PROP-x] escaped\n",
        "1. **A**: `[planned: PROP-x]` in code\n",
        "1. **A**:[planned: PROP-x] no whitespace\n",
        "1. **A**: text [planned: PROP-x]\n",
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes")
def test_text_elsewhere_is_never_a_marker(body: str) -> None:
    document = _document(body)
    assert all(rule.marker is None for rule in document.rules)
    assert not [ref for ref in document.references if ref.marker]


@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes")
def test_other_document_kinds_have_no_markers() -> None:
    document = _document("1. **A**: [planned: PROP-x] text\n", "docs/usecases/a/UC-a.md", "UC-a")
    assert document.rules == ()
    assert not [ref for ref in document.references if ref.marker]


@pytest.mark.parametrize(
    ("line", "marker"),
    [
        ("1. **G**: [planned] text\n", "planned"),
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
def test_a_keyword_bracket_that_does_not_parse_is_a_malformed_marker(line: str, marker: str) -> None:
    document = _document(line)
    assert _markers(line) == [("g", marker, None, True)]
    assert not [ref for ref in document.references if ref.marker]


@pytest.mark.contract("CAP-DOCS-document-model#marker-references")
def test_the_work_id_is_a_flagged_body_reference_covering_the_id_only() -> None:
    body = "See `UC-a`.\n\n1. **A**: [planned: PROP-x] cites `UC-b`\n2. **B**: [planned: ADR-y] text\n"
    text = _capability(body)
    document = parse_document("docs/capabilities/a/CAP-A-x.md", text)
    assert document is not None
    found = [(ref.target, ref.line, ref.marker, text[ref.start : ref.end]) for ref in document.references]
    assert found == [
        ("UC-a", 5, None, "UC-a"),
        ("PROP-x", 7, "planned", "PROP-x"),
        ("UC-b", 7, None, "UC-b"),
        ("ADR-y", 8, "planned", "ADR-y"),
    ]
    planned = document.references[1]
    assert planned.column == len("1. **A**: [planned: ") + 1
    assert planned.to_dict()["marker"] == "planned"
    assert document.references[0].to_dict()["marker"] is None


@pytest.mark.contract("CAP-DOCS-document-model#parse-memo", "CAP-DOCS-document-model#marker-record")
def test_markers_round_trip_through_the_memo() -> None:
    text = _capability("1. **A**: [planned: PROP-x] text\n2. **B**: [partial: x] text\n3. **C**: [partial] y\n")
    document = parse_document("docs/capabilities/a/CAP-A-x.md", text)
    assert document is not None
    entry = json.loads(json.dumps(encode_entry(digest(text), document)))
    restored = decode_entry("docs/capabilities/a/CAP-A-x.md", entry)
    assert restored == document
    assert isinstance(restored, Document)
    assert [(r.marker, r.work, r.malformed) for r in restored.rules] == [
        ("planned", "PROP-x", False),
        ("partial", None, True),
        ("partial", None, False),
    ]
    assert [ref.marker for ref in restored.references] == ["planned"]


@pytest.mark.contract("CAP-DOCS-document-model#rule-markers")
def test_a_bare_review_marker_in_each_position() -> None:
    """``SPEC-review-verified-rules`` AC-01."""
    body = (
        "1. **A**: [review] text\n"
        "2. **B.** [review] text\n"
        "3. **C** [review] text\n"
        "4. **D**: [review] [planned: PROP-x] text\n"
        "5. **E**: text [review]\n"
        "6. **F**: `[review]` in code\n"
        "7. **G**: [reviewed] text\n"
    )
    assert _markers(body) == [
        ("a", "review", None, False),
        ("b", "review", None, False),
        ("c", "review", None, False),
        ("d", "review", None, False),
        ("e", None, None, False),
        ("f", None, None, False),
        ("g", None, None, False),
    ]


@pytest.mark.parametrize(
    "line",
    ["1. **G**: [review: guidance] text\n", "1. **G**: [review by humans] text\n", "1. **G**: [review text\n"],
)
@pytest.mark.contract("CAP-DOCS-document-model#marker-lookalikes")
def test_a_review_bracket_with_an_argument_or_no_closing_bracket_is_malformed(line: str) -> None:
    """``SPEC-review-verified-rules`` AC-01."""
    document = _document(line)
    assert _markers(line) == [("g", "review", None, True)]
    assert not [ref for ref in document.references if ref.marker]


@pytest.mark.contract("CAP-DOCS-document-model#parse-memo", "CAP-DOCS-document-model#marker-record")
def test_review_markers_round_trip_through_the_memo() -> None:
    """``SPEC-review-verified-rules`` AC-01."""
    text = _capability("1. **A**: [review] text\n2. **B**: [review: x] text\n")
    document = parse_document("docs/capabilities/a/CAP-A-x.md", text)
    assert document is not None
    restored = decode_entry(
        "docs/capabilities/a/CAP-A-x.md", json.loads(json.dumps(encode_entry(digest(text), document)))
    )
    assert restored == document
    assert isinstance(restored, Document)
    assert [(r.marker, r.work, r.malformed) for r in restored.rules] == [
        ("review", None, False),
        ("review", None, True),
    ]
