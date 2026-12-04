"""Formal documentation checkpoints in the docs and spec bundles (SPEC-formal-doc-authoring-checkpoints AC-01, AC-07,
AC-08): fact-type routing, capability exclusions, datasheet condition, reference pages, the reconcile record index and
the reviewer's reimplementability classes."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw, text

CAPABILITY = Path(__file__).resolve().parents[6] / "docs/capabilities/documents/CAP-DOCS-documentation-ownership.md"


def _fact_rows(markdown: str) -> list[str]:
    """The fact-type table rows, whitespace-normalized, from the table whose header starts with ``Fact type``."""
    lines = [line.strip() for line in markdown.splitlines()]
    start = next(i for i, line in enumerate(lines) if line.startswith("| Fact type |"))
    rows: list[str] = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        rows.append(" ".join(line.split()))
    return rows


@pytest.mark.contract("CAP-DOCS-documentation-ownership#fact-type-routing")
def test_one_routing_table_of_fifteen_fact_types_matches_the_capability() -> None:
    """SPEC-formal-doc-padding-trim AC-03: the fact-type and responsibility tables are one table of 15 rows."""
    guide = raw("instructions/living-spec-writing.md")
    capability = CAPABILITY.read_text()
    rows = _fact_rows(guide)
    assert len(rows) == 15
    assert rows[0].startswith(
        "| Behavior, validity, safety, limit, output order or tie-break a consumer can observe | Capability |"
    )
    assert any(row.startswith("| How an ID, key, hash, token or name is derived | Design;") for row in rows)
    assert any(row.startswith("| Actor goal, scenario and success contract | Use case |") for row in rows)
    assert _fact_rows(capability) == rows  # the canonical copy in this repository's Living Spec
    for document in (guide, capability):
        assert document.count("| Fact type | Owner |") == 1
        assert "| Responsibility / reader question |" not in document


@pytest.mark.contract(
    "CAP-DOCS-documentation-ownership#observable-contract",
    "CAP-DOCS-documentation-ownership#datasheets",
)
def test_capability_design_and_reference_guidance() -> None:
    capability = raw("instructions/capability-writing.md")
    assert "\n## What Stays Out\n" in capability
    assert_rule(capability, "pseudocode", "design")
    assert "Observable contract only" in raw("templates/capability.md")
    for path in ("instructions/design-writing.md", "templates/design.md"):
        assert_rule(raw(path), "later run, another process or another tool reads back", "datasheet")
    writing = raw("instructions/document-writing.md")
    assert "\n## Reference Pages\n" in writing
    assert_rule(writing, "`Code | Level | Condition | Fix`", "observable trigger")
    template = raw("templates/reference.md")
    assert not template.startswith("---") and "| Code | Level | Condition | Fix |" in template


@pytest.mark.contract("CAP-DLV-delivery-workflows#living-spec-before-dev-integration")
def test_the_reconcile_record_indexes_the_formal_assessment() -> None:
    sync = raw("skills/spec-sync/SKILL.md")
    assert "related_designs: [DESIGN-<slug>]" in sync and 'domain: "none: <bounded source-based reason>"' in sync
    assert_rule(text("skills/spec-sync/SKILL.md"), "`formal_docs.<role>", "never both", "body keeps")


@pytest.mark.contract("CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor")
def test_the_reconcile_reviewer_names_four_reimplementability_classes() -> None:
    reviewer = raw("subagents/reconcile-reviewer.md")
    assert_rule(reviewer, "`diff_scope` adds or changes", "never for gaps older")
    classes = re.findall(r"^ {5}- (P[123]): (.+)$", reviewer, flags=re.MULTILINE)
    assert [severity for severity, _ in classes] == ["P1", "P2", "P2", "P3"]
    assert "contradicts" in classes[0][1] and "persisted format" in classes[1][1]
    assert "trigger condition" in classes[2][1] and "restates mechanism" in classes[3][1]


@pytest.mark.contract("CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor")
def test_a_delivered_planned_rule_without_collected_evidence_is_checked() -> None:
    """SPEC-reconcile-rule-evidence AC-01, AC-02: spec-sync runs the uncovered evidence check on delivered rules and
    the reconcile reviewer reports an unexplained listed rule as P2, skipping on the four collection codes
    (SPEC-frontend-contract-evidence AC-12 adds EVIDENCE_SOURCE_FAILED and the runner-neutral coverage fix)."""
    codes = (
        "EVIDENCE_PLUGIN_DISABLED",
        "EVIDENCE_COLLECTION_UNAVAILABLE",
        "EVIDENCE_COLLECTION_FAILED",
        "EVIDENCE_SOURCE_FAILED",
    )
    reviewer = raw("subagents/reconcile-reviewer.md")
    items = re.findall(r"^ {3}- (P[123]): (.+)$", reviewer, flags=re.MULTILINE)
    assert [severity for severity, _ in items] == ["P2", "P2"]
    finding = items[0][1]
    assert "`[planned: <ID>]` marker the diff removes" in finding
    assert "`devkit docs evidence <rule ID>... --uncovered`" in finding and "`reconcile.md` body" in finding
    assert "status other than `review`" in finding
    assert all(code in finding for code in codes) and "skipped check in `summary`" in finding
    sync = text("skills/spec-sync/SKILL.md")
    assert_rule(
        sync,
        "devkit docs evidence <rule ID>... --uncovered",
        "delivered rule",
        "in its suite's form",
        "`contract` marker",
        "`[[tool.docs.evidence.sources]]`",
    )
    assert_rule(sync, *codes, "skipped check in the `reconcile-check` summary")


@pytest.mark.contract("CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor")
def test_a_delivered_rule_may_take_review_and_a_misplaced_review_marker_is_p2() -> None:
    """SPEC-review-verified-rules AC-07: spec-sync names the three outcomes for a listed rule and the reconcile
    reviewer reports a `[review]` marker on a deterministically testable rule as P2."""
    sync = text("skills/spec-sync/SKILL.md")
    assert_rule(sync, "status is not `review`", "add a test", "mark it `[review]`", "agent or a human", "neither")
    reviewer = raw("subagents/reconcile-reviewer.md")
    items = re.findall(r"^ {3}- (P[123]): (.+)$", reviewer, flags=re.MULTILINE)
    misplaced = items[1][1]
    assert "`[review]` marker `diff_scope` adds" in misplaced and "deterministic test" in misplaced
    assert "guidance wording in a bundle asset never makes a rule testable" in misplaced


def test_plan_and_review_route_new_formats_derivations_orderings_and_codes() -> None:
    for path in ("skills/spec-plan/SKILL.md", "skills/spec-review/SKILL.md"):
        assert_rule(raw(path), "persisted format", "identity derivation", "ordering", "code", "fact-type table")
