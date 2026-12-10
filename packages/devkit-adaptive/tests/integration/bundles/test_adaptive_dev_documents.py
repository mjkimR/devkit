"""Adaptive-dev guidance links large builds to the consuming project's documents."""

from __future__ import annotations

from pathlib import Path

import pytest
from distsupport.bundle_text import bundle_reader
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
BUNDLE = PACKAGE / "src/devkit_adaptive/bundles/adaptive_dev/bundle"
READER = bundle_reader(BUNDLE)
SKILL_PATH = "skills/adaptive-dev"
SKILL = BUNDLE / SKILL_PATH
DOCUMENTS = SKILL / "references/documents.md"


def test_skill_routes_to_the_documents_reference_with_a_read_condition() -> None:
    text = (SKILL / "SKILL.md").read_text()
    assert DOCUMENTS.is_file()
    assert_rule(
        text,
        "`references/documents.md`",
        "before",
        "partitioning",
        "shared interface",
        "integrating a retained result",
        "writing a project document",
    )
    assert_rule(text, "write only documents", "next decision", "retained behavior")


@pytest.mark.contract("CAP-DLV-adaptive-development#current-state-documents")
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
    assert_rule(text, "governing documents", "by ID", "absolute path", "`none`")
    assert_rule(text, "assignee", "constraints", "conflict", "Host", "instead of resolving it silently")
    assert_rule(
        text,
        "shared interface outlives its assignment",
        "planned capability rule",
        "`status: planned` document",
        "interface identity",
    )
    assert "marked agreed" not in text
    assert_rule(text, "short-lived", "keep it in the assignment")


@pytest.mark.contract("CAP-DLV-adaptive-development#current-state-documents")
def test_documents_reference_keeps_current_state_documents_with_retained_results() -> None:
    text = DOCUMENTS.read_text()
    assert_rule(text, "integrates a retained result", "capability or use case", "architecture", "decision")
    assert_rule(text, "current state", "not iteration history", "discarded experiment")
    assert_rule(text, "delegate document writing", "after the code", "integrated", "one owner per document")
    assert_rule(text, "unimplemented behavior", "defect", "this comparison", "no check detects it")
    assert_rule(text, "document checks", "combined checks", "unverified")


@pytest.mark.contract("CAP-DLV-adaptive-development#current-state-documents")
def test_documents_reference_maps_retained_items_without_per_change_records() -> None:
    text = DOCUMENTS.read_text()
    assert_rule(text, "`.devkit/adaptive-dev.md`", "retained behavior, structure or choice", "`undocumented`")
    assert_rule(text, "link the document", "never copy")
    assert_rule(text, "no per-change record", "SDD Unit", "approval", "envelope")


@pytest.mark.contract("CAP-DLV-adaptive-development#governing-documents")
def test_delegation_orchestration_and_context_name_project_documents() -> None:
    assert_rule(
        (SKILL / "references/delegation.md").read_text(),
        "supply one goal",
        "governing documents",
        "ID or absolute path",
        "`none`",
    )
    assert_rule(
        (SKILL / "references/orchestration.md").read_text(),
        "consuming project's",
        "document checks",
        "representative usage checks",
    )
    assert_rule((SKILL / "references/current-context.md").read_text(), "fill each template section")
    template = (BUNDLE / "templates/current-context.md").read_text()
    assert "\n## Documents\n" in template
    assert_rule(template, "retained behavior, structure or choice", "document ID", "`undocumented`", "never copy")


@pytest.mark.contract("CAP-DLV-adaptive-development#role-checks")
def test_architect_and_builder_overlays_hold_to_governing_documents() -> None:
    architect = (SKILL / "roles/architect.md").read_text()
    assert_rule(architect, "governing documents", "report a partition that conflicts")
    assert_rule(architect, "assumptions", "invalidate", "task split")
    planner = (BUNDLE / "subagents/swarm-planner.md").read_text()
    assert_rule(planner, "deliverables", "dependencies", "interface identity and ownership", "completion evidence")
    builder = (SKILL / "roles/builder.md").read_text()
    assert_rule(builder, "governing documents", "report a mismatch", "instead of diverging")
    assert_rule(builder, "agreed interface and failure handling")


@pytest.mark.contract("CAP-DLV-adaptive-development#assignment-handoff")
def test_assignment_guidance_records_verifies_and_resumes_without_install_condition():
    delegation = (SKILL / "references/delegation.md").read_text()
    assert_rule(
        delegation,
        "assignment new",
        "--governing",
        "assignment verify <id> --status",
        "--check <name>=<outcome>",
        "result=fail",
        "assignment close",
        "cannot record",
        "unrecorded",
    )
    assert_rule(
        (SKILL / "references/current-context.md").read_text(),
        "assignment list",
        "open",
        "interrupted",
        "assignment list --format json",
        "assignment verify <id> --status",
        "ledger",
    )
    for path in SKILL.glob("references/*.md"):
        assert "assignment show" not in path.read_text() and "assignment return" not in path.read_text(), path
    orchestration = (SKILL / "references/orchestration.md").read_text()
    assert "without assuming a harness is installed" not in orchestration
    assert_rule(orchestration, "uv run devkit worktree", "documented Git procedure")
    assert_rule(orchestration, "--parent", "closes all children", "records nothing")
    assert_rule(DOCUMENTS.read_text(), "first document", "seed no document tree")
    assert_rule(DOCUMENTS.read_text(), "uv run devkit rules check", "unverified")
    assert_rule(DOCUMENTS.read_text(), "--governing", "recording")
    for name in ("product-clarifier", "product-researcher", "usage-reviewer"):
        assert "devkit adaptive assignment" not in (BUNDLE / f"subagents/{name}.md").read_text()


def _section(markdown: str, heading: str) -> str:
    """The body of the ``## heading`` section, up to the next level-2 heading; fails when the heading is gone."""
    lines = markdown.splitlines()
    start = lines.index(f"## {heading}") + 1
    end = next((index for index in range(start, len(lines)) if lines[index].startswith("## ")), len(lines))
    return "\n".join(lines[start:end])


def test_formal_roles_have_source_bound_composed_maintenance_without_sdd() -> None:
    formal = _section(READER.raw(f"{SKILL_PATH}/references/documents.md"), "Formal responsibility and maintenance")
    assert_rule(formal, "design, domain and operations", "source identity", "one owner", "bounded reason")
    assert_rule(formal, "fact-type table of `living-spec-writing`", "`design-writing`", "`domain-writing`")
    assert_rule(formal, "no implicit unit", "preserve existing SDD history bytes")
    assert_rule(formal, "host's context map", "`undocumented`", "invalidate", "recompare")
    documenter = READER.raw(f"{SKILL_PATH}/roles/documenter.md")
    assert_rule(documenter, "`../references/documents.md`", "composed maintenance", "sole owner")
    assert_rule(documenter, "after source changes", "invalidate", "no implicit SDD Unit")
    context = _section(READER.raw("templates/current-context.md"), "Documents")
    assert_rule(context, "DOMAIN, DESIGN and OPS", "bounded unaffected reason", "source changes invalidate")


@pytest.mark.contract("CAP-DLV-adaptive-development#current-state-documents")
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
    ):
        assert restated not in formal, restated


@pytest.mark.contract("CAP-DLV-adaptive-development#current-state-documents")
def test_docs_bundle_opt_out_is_stated_once_with_its_consequence() -> None:
    """SPEC-adaptive-docs-alignment AC-06: the opt-out fallback names that docs pointers then have no target."""
    text = DOCUMENTS.read_text()
    assert_rule(text, "opted the docs bundle out", "its own document conventions", "have no target")
    documenter = (SKILL / "roles/documenter.md").read_text()
    assert_rule(documenter, "opted the docs bundle out", "item 1 of `../references/documents.md`")
    assert "follow its document conventions" not in documenter


@pytest.mark.contract("CAP-DLV-adaptive-development#planned-direction-documents")
def test_documents_reference_allows_planned_direction_and_flags_unmarked_behavior() -> None:
    """SPEC-living-spec-guidance-cleanup AC-04: planned direction is no defect; unmarked unbuilt behavior is."""
    text = DOCUMENTS.read_text()
    assert_rule(text, "agreed direction", "`status: planned` document", "planned capability rule", "no SDD proposal")
    assert_rule(text, "planned capability rule", "is not a defect", "unmarked", "unimplemented behavior", "`active`")
    documenter = (SKILL / "roles/documenter.md").read_text()
    assert_rule(documenter, "planned capability rule", "`status: planned` document", "unless the assignment delivers")


@pytest.mark.contract("CAP-DLV-adaptive-development#planned-direction-upkeep")
def test_documents_reference_activates_or_removes_planned_direction() -> None:
    """SPEC-living-spec-guidance-cleanup AC-04: integration activates delivered direction and removes dropped."""
    text = DOCUMENTS.read_text()
    assert_rule(text, "delivers planned direction", "`[planned]` marker", "`active`", "in that integration")
    assert_rule(
        text,
        "direction is dropped",
        "remove the planned rule",
        "delete or retire the planned document",
        "retirement procedure of `living-spec-writing`",
        "`status: retired`",
        "`_archive/`",
    )
