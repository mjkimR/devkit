"""Source delivery assertions supplement the executed lifecycle scenarios, not semantic proof."""

from pathlib import Path

import pytest

BUNDLE = Path(__file__).parents[4] / "src/devkit_spec/bundles/development/bundle"


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#formal-responsibility-impact",
    "CAP-DOCS-documentation-ownership#maintenance",
)
def test_existing_sdd_boundaries_require_change_specific_formal_comparison() -> None:
    paths = [
        "skills/spec-plan/SKILL.md",
        "skills/spec/references/planning.md",
        "skills/spec-review/SKILL.md",
        "skills/spec/references/completion.md",
        "skills/spec-sync/SKILL.md",
    ]
    for path in paths:
        text = (BUNDLE / path).read_text().lower()
        assert all(role in text for role in ("design", "domain", "operations")), path
        assert "source identity" in text and "unaffected" in text, path
    sync = (BUNDLE / paths[-1]).read_text()
    assert "[formal documents](references/formal-documents.md)" in sync
    assert "modified` target" in sync
    maintenance = (BUNDLE / "skills/spec-sync/references/formal-documents.md").read_text()
    for term in (
        "Rename/root move",
        "Split",
        "Reclassify",
        "Retire",
        "old-ID alias",
        "one canonical owner",
        "ordinary",
    ):
        assert term in maintenance
    # SPEC-adaptive-docs-followups AC-03: living-spec-writing owns support regeneration, users and provenance.
    flat = " ".join(maintenance.split())
    assert "other users by the shared steps of `living-spec-writing`" in flat
    assert "keep source provenance by `living-spec-writing`" in flat
    for restated in ("regenerate a supporting artifact only when", "Verify shared support users", "historical prose"):
        assert restated not in maintenance, restated


def test_entrypoint_guidance_consumes_eligibility_and_distinguishes_design_subject() -> None:
    text = " ".join((BUNDLE / "skills/spec-entrypoints/SKILL.md").read_text().split())
    assert "core eligibility" in text and "DOMAIN/OPS" in text and "README/artifact" in text
    assert "For CAP/UC" in text and "For DESIGN" in text and "helpers/models/schemas" in text
    assert "<eligible-document-id>" in text and "--target" in text and "--code" in text
    assert "canonical DESIGN" in (BUNDLE / "skills/spec-entrypoints/references/backfill.md").read_text()


@pytest.mark.contract(
    "CAP-DLV-sdd-baseline-adoption#retained-coverage",
    "CAP-DLV-sdd-baseline-adoption#evidence-freshness",
)
def test_adoption_reuses_canonical_roles_and_requires_evidence() -> None:
    brown = (BUNDLE / "playbooks/brownfield-adoption/SKILL.md").read_text()
    assert "Canonical DESIGN/DOMAIN/OPS" in brown and "not legacy" in brown
    destinations = (BUNDLE / "playbooks/brownfield-adoption/references/migration.md").read_text()
    for role in ("Formal DOMAIN", "Formal DESIGN", "Formal OPS"):
        assert role in destinations
    baseline = (BUNDLE / "playbooks/sdd-baseline/SKILL.md").read_text()
    report = (BUNDLE / "playbooks/sdd-baseline/references/report-template.md").read_text()
    assert "DOMAIN, DESIGN and OPS" in baseline and "missing required documents" in baseline.lower()
    assert "changed source invalidates" in report and "gaps" in report


def test_directory_anchor_review_keeps_cap_uc_and_design_boundaries_distinct() -> None:
    text = " ".join((BUNDLE / "skills/spec-entrypoints/SKILL.md").read_text().split())
    assert "For CAP/UC, use a directory" in text and "owns the whole package" in text
    assert "For DESIGN, use a directory when it bounds the described mechanism" in text
    assert "excluding unrelated shared directories" in text


@pytest.mark.contract("CAP-DOCS-docs-bundle#shared-area-guides", "CAP-DOCS-docs-bundle#project-notes")
def test_brownfield_adoption_preserves_current_documentation() -> None:
    adoption = (BUNDLE / "playbooks/brownfield-adoption/SKILL.md").read_text()
    before_install, command, _ = adoption.partition("uv run devkit add development\n")
    assert command and "LOCAL.md" in before_install
    assert "docs/README.md" in adoption
    assert "/tmp/legacy.txt" not in adoption
