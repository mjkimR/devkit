"""``RULE-capability-rule-ids``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules import Violation
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)
CAP = "docs/capabilities/a/CAP-A-x.md"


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
        (CAP, 6, "rule name '*' yields no slug for a rule ID", False),
        (CAP, 7, "rule name '日本' yields no slug for a rule ID", False),
    ]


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
        "docs/capabilities/a/CAP-A-y.md": _capability("1. **Same**: b\n", "CAP-A-y"),
        "docs/usecases/a/UC-a.md": _capability("1. **Step**: a\n2. **Step**: b\n", "UC-a"),
    }
    assert check(RULE, tmp_path, files) == []


def test_nothing_is_fixed(tmp_path: Path) -> None:
    text = _capability("1. **Twice**: a\n2. **Twice**: b\n")
    check(RULE, tmp_path, {CAP: text}, fix=True)
    assert (tmp_path / CAP).read_text(encoding="utf-8") == text
