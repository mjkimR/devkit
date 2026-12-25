"""Capability rule IDs: slugs, explicit IDs, population, extent and rule citations (``SPEC-capability-rule-ids`` AC-01
to AC-03, ``SPEC-capability-rule-ids-non-ascii``)."""

from __future__ import annotations

import pytest

from devkit_docs.features.documents import Rule, parse_document
from devkit_docs.features.documents.models.ids import (
    effective_rule_slug,
    is_id,
    is_rule_slug,
    rule_id,
    rule_slug,
    split_citation,
)


def _capability(body: str, document_id: str = "CAP-A-x") -> str:
    return f"---\nid: {document_id}\nstatus: active\n---\n{body}"


def _rules(
    body: str, path: str = "docs/behavior/capabilities/a/CAP-A-x.md", document_id: str = "CAP-A-x"
) -> list[Rule]:
    document = parse_document(path, _capability(body, document_id))
    assert document is not None
    return list(document.rules)


@pytest.mark.parametrize(
    ("name", "slug"),
    [
        ("Workspace", "workspace"),
        ("Use `--force` now", "use-force-now"),
        ("Agent's view", "agents-view"),
        ("Agent\u2019s view", "agents-view"),
        ("\u00dcn\u00efcode Name.", "unicode-name"),
        ("A / B (c)", "a-b-c"),
        ("Supersession identity", "supersession-identity"),
        ("  --Edges--  ", "edges"),
        ("v2 API", "v2-api"),
        ("***", ""),
        ("\u65e5\u672c", ""),
        ("HP 회복", "hp"),
        ("장비 강화", ""),
        ("1단계 보상", "1"),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#rule-slug")
def test_the_slug_of_a_rule_name(name: str, slug: str) -> None:
    assert rule_slug(name) == slug
    assert is_rule_slug(slug) is bool(slug)


@pytest.mark.parametrize("value", ["", "Some-Rule", "a--b", "-a", "a-", "a b", "3.1", "a_b"])
@pytest.mark.contract("CAP-DOCS-document-model#rule-slug")
def test_invalid_slugs(value: str) -> None:
    assert not is_rule_slug(value)


@pytest.mark.contract("CAP-DOCS-document-model#rule-id")
def test_the_rule_id_and_the_citation_grammar() -> None:
    assert rule_id("CAP-A-x", "some-rule") == "CAP-A-x#some-rule"
    assert split_citation("CAP-A-x#some-rule") == ("CAP-A-x", "some-rule")
    assert split_citation("CAP-A-x#Bad Name") == ("CAP-A-x", "Bad Name")
    assert split_citation("CAP-A-x#") == ("CAP-A-x", "")
    for value in ("UC-a#frag", "CAP-A-x", "CAP-A-x#a`b", "CAP-A-x#[a]", "xCAP-A-x#a", "CAP-#a"):
        assert split_citation(value) is None
    assert not is_id("CAP-A-x#some-rule")


@pytest.mark.contract("CAP-DOCS-document-model#rule-population")
def test_only_column_0_numbered_items_with_a_leading_bold_span_are_rules() -> None:
    body = (
        "# [CAP-A-x] X\n"  # line 5
        "\n"
        "1. **First**: text\n"  # 7
        "2. **Second.** text\n"  # 8
        "3. **Third** text\n"  # 9
        "- **Bullet**: not a rule\n"
        "   1. **Nested**: not a rule\n"
        "4. Unnamed item\n"
        "5. text **late bold**\n"
        "\n"
        "```\n"
        "6. **Fenced**: not a rule\n"
        "```\n"
        "\n"
        "<!--\n"
        "7. **Commented**: not a rule\n"
        "-->\n"
        "\n"
        "    8. **Indented code**: not a rule\n"
        "\n"
        "## 4. Interfaces\n"
        "\n"
        "1. **Elsewhere** (any section): text\n"  # 27
    )
    rules = _rules(body)
    assert [(rule.name, rule.slug, rule.line) for rule in rules] == [
        ("First", "first", 7),
        ("Second.", "second", 8),
        ("Third", "third", 9),
        ("Elsewhere", "elsewhere", 27),
    ]


@pytest.mark.contract("CAP-DOCS-document-model#rule-population")
def test_other_kinds_have_no_rules() -> None:
    document = parse_document("docs/behavior/usecases/a/UC-a.md", _capability("1. **Step**: text\n", "UC-a"))
    assert document is not None and document.rules == ()


@pytest.mark.contract("CAP-DOCS-document-model#rule-name")
def test_text_after_the_bold_span_never_changes_the_slug() -> None:
    rules = _rules("1. **Name** [planned: x] (note)\n2. **Other**: body with **bold**\n")
    assert [rule.slug for rule in rules] == ["name", "other"]


@pytest.mark.parametrize(
    ("name", "declared", "slug"),
    [
        ("장비 강화", "equipment-upgrade", "equipment-upgrade"),
        ("Name", "other", "other"),
        ("Name", "name", "name"),
        ("Name", None, "name"),
        ("장비 강화", None, ""),
        ("Name", "Bad_ID", ""),
        ("Name", "", ""),
        ("Name", " name ", ""),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#explicit-rule-id")
def test_an_explicit_id_replaces_the_derived_slug_only_when_valid(name: str, declared: str | None, slug: str) -> None:
    assert effective_rule_slug(name, declared) == slug


@pytest.mark.contract("CAP-DOCS-document-model#explicit-rule-id", "CAP-DOCS-document-model#rule-markers")
def test_the_explicit_id_suffix_sits_right_after_the_bold_span_and_markers_follow_it() -> None:
    body = (
        "1. **이름** {#name-a}: [planned] text\n"  # 5
        "2. **이름**{#name-b} text\n"
        "3. **이름**: {#name-c} text\n"
        "4. **이름** `{#name-d}` text\n"
        "5. **이름** {#Name_E}: [partial] text\n"
        "6. **Name** {#pinned} [partial] {#second} text\n"
        "7. **HP 회복**: text\n"
    )
    assert [(rule.name, rule.declared, rule.slug, rule.marker) for rule in _rules(body)] == [
        ("이름", "name-a", "name-a", "planned"),
        ("이름", "name-b", "name-b", None),
        ("이름", None, "", None),
        ("이름", None, "", None),
        ("이름", "Name_E", "", "partial"),
        ("Name", "pinned", "pinned", "partial"),
        ("HP 회복", None, "hp", None),
    ]


@pytest.mark.parametrize(
    ("after", "end_line"),
    [
        ("\nA section paragraph.\n", 9),
        ("\n| a | b |\n| --- | --- |\n", 9),
        ("## 4. Next\n", 9),
        ("2. **Next**: rule\n", 9),
        ("- a bullet\n", 9),
        ("", 9),
        ("\n\n", 9),
        ("\n   more continuation\n", 11),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-model#rule-extent")
def test_the_extent_of_a_rule(after: str, end_line: int) -> None:
    body = (
        "# [CAP-A-x] X\n"  # 5
        "\n"
        "1. **Some Rule**: text\n"  # 7
        "   continuation\n"  # 8
        "   1. **Nested**: belongs to the rule\n"  # 9
        f"{after}"
    )
    rule = _rules(body)[0]
    assert (rule.line, rule.end_line) == (7, end_line)


@pytest.mark.contract("CAP-DOCS-document-model#rule-extent")
def test_a_fenced_heading_inside_a_rule_does_not_end_it() -> None:
    body = "1. **Some Rule**: text\n   ```\n# not a heading\n   ```\n   tail\n"
    rule = _rules(body)[0]
    assert (rule.line, rule.end_line) == (5, 9)


def _references(body: str) -> list[tuple[str, str | None, bool, str, str | None]]:
    text = _capability(body)
    document = parse_document("docs/behavior/capabilities/a/CAP-A-x.md", text)
    assert document is not None
    return [
        (
            ref.target,
            ref.rule,
            ref.bracket,
            text[ref.start : ref.end],
            text[ref.end : ref.rule_end] if ref.rule_end is not None else None,
        )
        for ref in document.references
    ]


@pytest.mark.contract("CAP-DOCS-document-model#prose-references", "CAP-DOCS-document-model#positions")
def test_rule_citations_are_references_to_their_capability() -> None:
    body = "See `CAP-A-y#some-rule`, [CAP-A-y#some-rule], `CAP-A-y#Bad Name`, `CAP-A-y#` and `UC-a`.\n"
    assert _references(body) == [
        ("CAP-A-y", "some-rule", False, "CAP-A-y", "#some-rule"),
        ("CAP-A-y", "some-rule", True, "CAP-A-y", "#some-rule"),
        ("CAP-A-y", "Bad Name", False, "CAP-A-y", "#Bad Name"),
        ("CAP-A-y", "", False, "CAP-A-y", "#"),
        ("UC-a", None, False, "UC-a", None),
    ]


@pytest.mark.parametrize(
    "body",
    [
        "`UC-a#frag` and [UC-a#frag]\n",
        "``CAP-A-y#some-rule``\n",
        "`see CAP-A-y#some-rule`\n",
        "```\n`CAP-A-y#some-rule`\n```\n",
        "<!-- `CAP-A-y#some-rule` -->\n",
        "    `CAP-A-y#some-rule`\n",
        "[CAP-A-y#some-rule](https://example.com)\n",
        "\\`CAP-A-y#some-rule`\n",
        "`[CAP-A-y#some-rule]`\n",
    ],
)
def test_masked_or_non_capability_fragments_are_no_references(body: str) -> None:
    assert _references(body) == []


def test_a_citation_of_the_own_document_on_its_heading_is_kept() -> None:
    assert _references("# [CAP-A-x] X `CAP-A-x#a`\n") == [("CAP-A-x", "a", False, "CAP-A-x", "#a")]


def test_the_reference_json_carries_the_rule() -> None:
    document = parse_document("docs/behavior/capabilities/a/CAP-A-x.md", _capability("`CAP-A-y#a` `UC-a`\n"))
    assert document is not None
    assert [ref.to_dict()["rule"] for ref in document.references] == ["a", None]
