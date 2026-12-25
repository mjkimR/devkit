"""``RULE-capability-rule-ids``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules import Violation
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)
CAP = "docs/behavior/capabilities/a/CAP-A-x.md"


def _found(violations: list[Violation]) -> list[tuple[str, int, str, bool]]:
    return [(v.file, v.line, v.message, v.fixable) for v in violations]


def _capability(body: str, document_id: str = "CAP-A-x") -> str:
    return f"---\nid: {document_id}\nstatus: active\n---\n{body}"


@pytest.mark.contract("CAP-GOV-spec-rules#shared-slug", "CAP-DOCS-document-model#slug-collisions")
def test_a_shared_slug_is_reported_at_every_rule_sharing_it(tmp_path: Path) -> None:
    body = "1. **Identity**: a\n2. **Other**: b\n3. **identity.** c\n"
    assert _found(check(RULE, tmp_path, {CAP: _capability(body)})) == [
        (CAP, 5, "rule ID CAP-A-x#identity is shared with the rule at line 7", False),
        (CAP, 7, "rule ID CAP-A-x#identity is shared with the rule at line 5", False),
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#empty-slug", "CAP-DOCS-document-model#slug-collisions")
def test_a_name_without_a_slug_is_reported(tmp_path: Path) -> None:
    assert _found(check(RULE, tmp_path, {CAP: _capability("1. **Good**: a\n2. ***** b\n3. **日本**: c\n")})) == [
        (CAP, 6, "rule name '*' yields no ASCII slug for a rule ID", False),
        (CAP, 7, "rule name '日本' yields no ASCII slug for a rule ID", False),
    ]


@pytest.mark.contract("CAP-GOV-spec-rules#empty-slug")
def test_the_remediation_of_a_name_without_a_slug_spells_out_the_explicit_id(tmp_path: Path) -> None:
    (violation,) = check(RULE, tmp_path, {CAP: _capability("1. **장비 강화**: text\n")})
    assert violation.remediation == (
        "Add an explicit ASCII ID right after the bold name: **장비 강화** {#<id>}, the ID lower-case ASCII letters "
        "and digits joined by single '-' and unique in the document (for example {#damage-formula}); then cite the "
        "rule as CAP-A-x#<id>"
    )


@pytest.mark.contract("CAP-GOV-spec-rules#explicit-id-accepted", "CAP-DOCS-document-model#explicit-rule-id")
def test_explicit_ids_give_non_ascii_rules_their_ids(tmp_path: Path) -> None:
    body = "1. **장비 강화** {#equipment-upgrade}: a\n2. **보상 공식**{#reward-formula} [planned] b\n3. **Name** {#name}: c\n"
    assert check(RULE, tmp_path, {CAP: _capability(body)}) == []


@pytest.mark.contract("CAP-GOV-spec-rules#malformed-explicit-id", "CAP-DOCS-document-model#explicit-rule-id")
@pytest.mark.parametrize(
    ("suffix", "suggestion"),
    [("{#Equipment_Upgrade}", "{#equipment-upgrade}"), ("{#}", "{#name}"), ("{#장비}", "{#name}")],
)
def test_a_malformed_explicit_id_is_reported_with_a_suggestion(tmp_path: Path, suffix: str, suggestion: str) -> None:
    name = "장비 강화" if suggestion == "{#equipment-upgrade}" else "Name"
    (violation,) = check(RULE, tmp_path, {CAP: _capability(f"1. **{name}** {suffix}: text\n")})
    declared = suffix[2:-1]
    assert (violation.line, violation.message, violation.fixable) == (
        5,
        f"explicit rule ID '{{#{declared}}}' is not a valid slug ([a-z0-9] words joined by '-')",
        False,
    )
    assert violation.remediation == (
        f"Write the explicit ID in lower-case ASCII letters and digits joined by single '-', for example {suggestion}"
    )


@pytest.mark.contract("CAP-GOV-spec-rules#shared-slug")
def test_an_explicit_id_shared_with_a_derived_slug_is_reported_at_both(tmp_path: Path) -> None:
    body = "1. **Upgrade**: a\n2. **강화** {#upgrade}: b\n3. **1단계**: c\n4. **1 단계**: d\n"
    violations = check(RULE, tmp_path, {CAP: _capability(body)})
    assert _found(violations) == [
        (CAP, 5, "rule ID CAP-A-x#upgrade is shared with the rule at line 6", False),
        (CAP, 6, "rule ID CAP-A-x#upgrade is shared with the rule at line 5", False),
        (CAP, 7, "rule ID CAP-A-x#1 is shared with the rule at line 8", False),
        (CAP, 8, "rule ID CAP-A-x#1 is shared with the rule at line 7", False),
    ]
    assert violations[0].remediation == (
        "Rename one of the rules, or give one an explicit ID {#<id>} right after its bold name, so each rule ID of "
        "the document is unique; then update the citations of the changed rule's old ID"
    )


def test_unique_slugs_bullets_nested_and_unnamed_items_pass(tmp_path: Path) -> None:
    body = (
        "1. **One**: a\n"
        "   1. **One**: a nested item is no rule\n"
        "- **One**: a bullet is no rule\n"
        "2. One without a bold name\n"
        "```\n1. **Two**: fenced\n```\n"
        "3. **Two**: b\n"
    )
    assert check(RULE, tmp_path, {CAP: _capability(body)}) == []


@pytest.mark.contract("CAP-GOV-spec-rules#scope")
def test_the_same_slug_in_two_capabilities_and_other_kinds_pass(tmp_path: Path) -> None:
    files = {
        CAP: _capability("1. **Same**: a\n"),
        "docs/behavior/capabilities/a/CAP-A-y.md": _capability("1. **Same**: b\n", "CAP-A-y"),
        "docs/behavior/usecases/a/UC-a.md": _capability("1. **Step**: a\n2. **Step**: b\n", "UC-a"),
    }
    assert check(RULE, tmp_path, files) == []


def test_nothing_is_fixed(tmp_path: Path) -> None:
    text = _capability("1. **Twice**: a\n2. **Twice**: b\n")
    check(RULE, tmp_path, {CAP: text}, fix=True)
    assert (tmp_path / CAP).read_text(encoding="utf-8") == text
