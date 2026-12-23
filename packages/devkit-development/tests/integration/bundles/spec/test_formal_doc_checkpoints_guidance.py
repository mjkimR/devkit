"""Formal documentation checkpoints in the ``development`` bundle (SPEC-formal-doc-authoring-checkpoints AC-08): the
reconcile record index and the reviewer's reimplementability classes. The ``docs`` bundle's fact-type routing,
capability exclusions, datasheet condition and reference pages are tested in ``devkit-docs``."""

from __future__ import annotations

import re

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw, text


@pytest.mark.contract("CAP-DLV-delivery-workflows#living-spec-before-dev-integration")
def test_the_reconcile_record_indexes_the_formal_assessment() -> None:
    sync = raw("skills/spec-sync/SKILL.md")
    assert "related_designs: [DESIGN-<slug>]" in sync and 'domain: "none: <bounded source-based reason>"' in sync
    assert_rule(text("skills/spec-sync/SKILL.md"), "`formal_docs.<role>", "never both", "body keeps")


@pytest.mark.contract("CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor")
def test_the_reconcile_reviewer_names_four_reimplementability_classes() -> None:
    reviewer = raw("roles/reconcile-reviewer.md")
    assert_rule(reviewer, "`diff_scope` adds or changes", "never for gaps older")
    classes = re.findall(r"^ {5}- (P[123]): (.+)$", reviewer, flags=re.MULTILINE)
    assert [severity for severity, _ in classes] == ["P1", "P2", "P2", "P3"]
    assert "contradicts" in classes[0][1] and "persisted format" in classes[1][1]
    assert "trigger condition" in classes[2][1] and "restates mechanism" in classes[3][1]


@pytest.mark.contract("CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor")
def test_no_role_requires_a_contract_link_for_a_delivered_rule() -> None:
    """SPEC-opt-in-contract-evidence AC-13: spec-sync runs no evidence check, the reconcile reviewer raises no finding
    for a rule without a counted test or a review marker, and spec-review keeps no marker-assertion audit."""
    sync = text("skills/spec-sync/SKILL.md")
    assert "docs evidence" not in sync and "[review]" not in sync
    reviewer = raw("roles/reconcile-reviewer.md")
    assert re.findall(r"^ {3}- (P[123]): ", reviewer, flags=re.MULTILINE) == []
    assert "docs evidence" not in reviewer and "[review]" not in reviewer
    review = text("skills/spec-review/SKILL.md")
    assert "compare the test's assertions" not in review and "contract` marker the diff adds" not in review


def test_plan_and_review_route_new_formats_derivations_orderings_and_codes() -> None:
    for path in ("skills/spec-plan/SKILL.md", "skills/spec-review/SKILL.md"):
        assert_rule(raw(path), "persisted format", "identity derivation", "ordering", "code", "fact-type table")


def test_spec_sync_settles_planned_direction_in_its_reconcile_targets() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: spec-sync inspects the planned rules and planned documents of its
    reconcile targets instead of looking them up by the spec ID, and leaves undelivered direction as it is."""
    sync = raw("skills/spec-sync/SKILL.md")
    assert_rule(
        sync,
        "the `reconcile.md` targets list",
        "every `[planned]` rule",
        "`replaces` replacements included",
        "every `status: planned` frontmatter",
        "`devkit docs refs spec-<slug>` does not find them",
        "remove the marker",
        "set the document `status: active`",
        "record each outcome in the `reconcile.md` body",
        "never re-point or remove it",
    )
    assert "refs SPEC-<slug> --direction in" not in sync and "Re-point an undelivered rule" not in sync
    assert_rule(sync, "`target-docs.md` rule draft", "as a current rule", "`[planned]` rule for a part the spec defers")


def test_the_reconcile_reviewer_reports_delivered_but_marked_planned_direction_as_p2() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: a target's planned rule or document the diff delivers but leaves
    marked is a P2 finding."""
    reviewer = raw("roles/reconcile-reviewer.md")
    assert_rule(
        reviewer,
        "`diff_scope` adds or changes",
        "as p2",
        "`[planned]` rule",
        "`status: planned` document",
        "`reconcile.md` target",
        "delivers but leaves marked",
    )
