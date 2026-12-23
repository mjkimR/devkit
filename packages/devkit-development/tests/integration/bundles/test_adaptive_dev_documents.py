"""Adaptive-dev guidance links large builds and each batch to the consuming project's documents."""

from __future__ import annotations

from pathlib import Path

import pytest
from distsupport.bundle_text import bundle_reader
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
BUNDLE = PACKAGE / "src/devkit_spec/bundles/development/bundle"
READER = bundle_reader(BUNDLE)
SKILL_PATH = "skills/adaptive-dev"
SKILL = BUNDLE / SKILL_PATH
DOCUMENTS = SKILL / "references/documents.md"
DOCUMENTER = BUNDLE / "adaptive/roles/documenter.md"


def _section(markdown: str, heading: str) -> str:
    """The body of the ``## heading`` section, up to the next level-2 heading; fails when the heading is gone."""
    lines = markdown.splitlines()
    start = lines.index(f"## {heading}") + 1
    end = next((index for index in range(start, len(lines)) if lines[index].startswith("## ")), len(lines))
    return "\n".join(lines[start:end])


def test_skill_routes_to_the_documents_reference_with_a_read_condition() -> None:
    text = (SKILL / "SKILL.md").read_text()
    assert DOCUMENTS.is_file()
    assert_rule(
        text,
        "`references/documents.md`",
        "before",
        "partitioning",
        "shared interface",
        "batch document step",
        "writing a project document",
    )
    assert_rule(text, "write only documents", "next decision", "retained behavior")


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-current-state-documents")
def test_documents_reference_uses_the_project_document_system_when_one_exists() -> None:
    text = DOCUMENTS.read_text()
    assert_rule(text, "existing document destinations", "`uv run devkit get-context docs`", "`uv run devkit docs")
    assert_rule(text, "docs bundle's instructions own the document rules", "only what adaptive development changes")
    assert_rule(text, "no document yet", "current context", "seed no document tree", "first document")


@pytest.mark.contract(
    "CAP-DLV-adaptive-development#governing-documents",
    "CAP-DLV-adaptive-development#interface-identity",
)
def test_documents_reference_binds_assignments_and_shared_interfaces_to_documents() -> None:
    text = DOCUMENTS.read_text()
    assert_rule(text, "before partitioning", "multi-writer", "govern the goal", "architecture", "decisions")
    assert_rule(text, "assignment brief", "governing documents", "by ID", "absolute path", "`none`")
    assert_rule(text, "assignee", "constraints", "conflict", "Host", "instead of resolving it silently", "`reviewer`")
    assert_rule(
        text,
        "shared interface outlives its assignment",
        "planned capability rule",
        "`status: planned` document",
        "interface identity",
    )
    assert "marked agreed" not in text
    assert "--governing" not in text
    assert_rule(text, "short-lived", "keep it in the assignment")


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-current-state-documents")
def test_batch_document_step_takes_its_targets_from_the_batch_plan() -> None:
    """AC-17: the documenter step from `plan --tier batch` document targets and uncovered paths."""
    step = _section(DOCUMENTS.read_text(), "Batch document step")
    assert_rule(
        step,
        "batch is complete",
        "before it lands",
        "document targets",
        "uncovered paths",
        "`uv run devkit adaptive plan --tier batch --base <batch base>`",
    )
    assert_rule(step, "`entrypoints`", "`docs.ignore`")
    assert_rule(step, "one `documenter` task", "own `boundary snapshot`", "one owner per document")
    assert_rule(step, "current-state documents", "capability or use case", "architecture", "decision", "`undocumented`")
    assert_rule(step, "current state", "not iteration history", "discarded experiment")
    assert_rule(step, "unimplemented behavior", "defect", "this comparison", "no check detects it")
    assert_rule(step, "document checks", "batch tier", "unverified")


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-current-state-documents")
def test_documents_reference_maps_retained_items_without_per_change_records() -> None:
    text = DOCUMENTS.read_text()
    assert_rule(text, "`.devkit/adaptive-dev.md`", "retained behavior, structure or choice", "`undocumented`")
    assert_rule(text, "link the document", "never copy")
    assert_rule(text, "no per-change record", "SDD Unit", "approval", "envelope")


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-current-state-documents")
def test_documenter_role_updates_warranted_documents_or_returns_undocumented() -> None:
    documenter = DOCUMENTER.read_text()
    assert_rule(documenter, "document targets", "uncovered paths", "`devkit adaptive plan --tier batch`")
    assert_rule(documenter, "documents the retained behavior, structure or choices warrant", "current state")
    assert_rule(documenter, "`undocumented`", "context map")
    assert_rule(documenter, "`uv run devkit rules check`", "changed documents", "unverified")


@pytest.mark.contract("CAP-DLV-adaptive-development#governing-documents")
def test_delegation_and_context_name_project_documents() -> None:
    assert_rule(
        (SKILL / "references/delegation.md").read_text(),
        "governing documents",
        "ID",
        "absolute path",
        "`none`",
    )
    assert_rule(
        (SKILL / "references/tiers.md").read_text(),
        "rules check",
        "changed documents",
        "project-defined document checks",
    )
    assert_rule((SKILL / "references/current-context.md").read_text(), "fill `documents` as the template states")
    template = (BUNDLE / "adaptive/templates/current-context.md").read_text()
    assert "\n## Documents\n" in template
    assert_rule(template, "retained behavior, structure or choice", "document ID", "`undocumented`", "never copy")


def test_formal_roles_have_source_bound_composed_maintenance_without_sdd() -> None:
    formal = _section(READER.raw(f"{SKILL_PATH}/references/documents.md"), "Formal responsibility and maintenance")
    assert_rule(formal, "design, domain and operations", "source identity", "one owner", "bounded reason")
    assert_rule(formal, "fact-type table of `living-spec-writing`", "`design-writing`", "`domain-writing`")
    assert_rule(formal, "no implicit unit", "preserve existing SDD history bytes")
    assert_rule(formal, "host's context map", "`undocumented`", "invalidate", "recompare")
    documenter = READER.raw("adaptive/roles/documenter.md")
    assert_rule(documenter, "`../../skills/adaptive-dev/references/documents.md`", "composed maintenance", "sole owner")
    assert_rule(documenter, "after source changes", "invalidate", "no implicit SDD Unit")
    context = _section(READER.raw("adaptive/templates/current-context.md"), "Documents")
    assert_rule(context, "DOMAIN, DESIGN and OPS", "bounded unaffected reason", "source changes invalidate")


def test_documenter_reference_path_resolves_from_the_deployed_role_file() -> None:
    """The role file lands at `adaptive/roles/`, so its relative path reaches the skill's reference in the managed tree."""
    assert (DOCUMENTER.parent / "../../skills/adaptive-dev/references/documents.md").resolve() == DOCUMENTS.resolve()


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-current-state-documents")
def test_formal_maintenance_points_to_the_docs_bundle_owners_instead_of_restating_them() -> None:
    """SPEC-adaptive-docs-alignment AC-01, AC-02 and SPEC-adaptive-docs-followups AC-02: the docs bundle owns them."""
    formal = _section(READER.raw(f"{SKILL_PATH}/references/documents.md"), "Formal responsibility and maintenance")
    assert_rule(
        formal,
        "follow `living-spec-writing`",
        "support regeneration",
        "shared support users",
        "source provenance",
        "rename, area and root moves",
        "split",
        "reclassification",
        "folding",
        "retirement",
        "archive move",
    )
    assert_rule(formal, "supersession belongs to adrs", "`decision-writing`", "prose", "`related_*` field")
    assert_rule(formal, "never in `supersedes` or `superseded_by`")
    assert_rule(formal, "`uv run devkit rules check`", "after composed operations", "obsolete DESIGN entrypoints")
    assert_rule(formal, "ordinary link destinations", "no check proves them")
    for restated in (
        "old-ID aliases",
        "whole bundle directory",
        "Use no ADR supersession fields",
        "source-deleting",
        # SPEC-adaptive-docs-followups AC-02: living-spec-writing owns these support and provenance facts.
        "Regenerate only support artifacts",
        "inspect its other users",
        "explicitly historical prose",
        "adaptive ledger",
    ):
        assert restated not in formal, restated


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-current-state-documents")
def test_docs_bundle_opt_out_is_stated_once_with_its_consequence() -> None:
    """SPEC-adaptive-docs-alignment AC-06: the opt-out fallback names that docs pointers then have no target."""
    text = DOCUMENTS.read_text()
    assert_rule(text, "opted the docs bundle out", "its own document conventions", "have no target")
    documenter = DOCUMENTER.read_text()
    assert_rule(
        documenter, "opted the docs bundle out", "item 1 of `../../skills/adaptive-dev/references/documents.md`"
    )
    assert "follow its document conventions" not in documenter


@pytest.mark.contract("CAP-DLV-adaptive-development#planned-direction-documents")
def test_documents_reference_allows_planned_direction_and_flags_unmarked_behavior() -> None:
    """SPEC-living-spec-guidance-cleanup AC-04: planned direction is no defect; unmarked unbuilt behavior is."""
    text = DOCUMENTS.read_text()
    assert_rule(text, "agreed direction", "`status: planned` document", "planned capability rule", "no SDD proposal")
    assert_rule(text, "planned capability rule", "is not a defect", "unmarked", "unimplemented behavior", "`active`")
    documenter = DOCUMENTER.read_text()
    assert_rule(documenter, "planned capability rule", "`status: planned` document", "unless the assignment delivers")


@pytest.mark.contract("CAP-DLV-adaptive-development#planned-direction-upkeep")
def test_documents_reference_activates_or_removes_planned_direction() -> None:
    """SPEC-living-spec-guidance-cleanup AC-04: the batch activates delivered direction and removes dropped."""
    text = DOCUMENTS.read_text()
    assert_rule(text, "delivers planned direction", "`[planned]` marker", "`active`", "in that batch")
    assert_rule(
        text,
        "direction is dropped",
        "remove the planned rule",
        "delete or retire the planned document",
        "retirement procedure of `living-spec-writing`",
        "`status: retired`",
        "`_archive/`",
    )
