"""Formal documentation checkpoints in the ``docs`` bundle (SPEC-formal-doc-authoring-checkpoints AC-01, AC-07):
fact-type routing, capability exclusions, the datasheet condition and reference pages."""

from __future__ import annotations

from pathlib import Path

import pytest
from distsupport.guidance import assert_rule
from docs_support.bundle_text import raw, text
from docs_support.formal_lifecycle import assert_formal_guidance

CAPABILITY = (
    Path(__file__).resolve().parents[6] / "docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md"
)


def test_lifecycle_setup_accepts_wrapped_guidance_but_requires_both_steps() -> None:
    assert_formal_guidance("5. On reclassification, keep source\n   provenance.")
    for incomplete in ("Keep source provenance.", "On reclassification, keep the source."):
        with pytest.raises(AssertionError):
            assert_formal_guidance(incomplete)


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
@pytest.mark.contract("CAP-DOCS-documentation-ownership#knowledge-senses")
def test_one_routing_table_of_eighteen_fact_types_matches_the_capability() -> None:
    """One table routes fact types and responsibilities, with the same rows in both copies."""
    guide = raw("instructions/living-spec-writing.md")
    capability = CAPABILITY.read_text()
    rows = _fact_rows(guide)
    assert len(rows) == 18
    assert (
        "| Reusable internal or external finding or term in a specific sense | Knowledge page or topic glossary entry |"
        in rows
    )
    assert rows[:2] == [
        "| Which states, results or changes are allowed: conditions, precedence, defaults, limits, order or tie-break "
        "| Invariant document of the subject; without one, the capability |",
        "| Purpose and scope of a feature, its interface and how it presents a result | Capability |",
    ]
    assert any(
        row.startswith(
            "| Concept meaning, identity and relationships, and what each lifecycle state means | Domain model;"
        )
        for row in rows
    )
    assert any(row.startswith("| How an ID, key, hash, token or name is derived | Design;") for row in rows)
    assert any("| Intent record as the original or a summary governed by its cited decision" in row for row in rows)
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


def test_capability_guidance_makes_contract_links_optional() -> None:
    """SPEC-opt-in-contract-evidence AC-13: capability-writing and the capability template teach no review marker."""
    writing = text("instructions/capability-writing.md")
    assert "## Planned and Partial Rules" in raw("instructions/capability-writing.md")
    assert_rule(writing, "A test MAY name the rule it checks", "`@pytest.mark.contract(", "No rule needs a test link")
    assert "[review]" not in writing and "RULE_REVIEW_TESTED" not in writing
    assert "[review]" not in raw("templates/capability.md")


@pytest.mark.contract("CAP-DOCS-documentation-ownership#maintenance")
def test_shared_formal_steps_own_support_regeneration_users_and_retirement_provenance() -> None:
    """SPEC-adaptive-docs-followups AC-01: one docs owner states what the approach bundles point at."""
    guide = raw("instructions/living-spec-writing.md")
    assert_rule(guide, "regenerate a support artifact only when its actual source changed")
    assert_rule(guide, "inspect its other users", "one live or retired canonical parent", "historical materials")
    assert_rule(guide, "on a retirement", "source provenance", "explicitly historical prose", "source commit")
    assert len(guide.encode()) <= 12288
