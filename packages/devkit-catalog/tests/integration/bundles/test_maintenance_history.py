from pathlib import Path

import pytest
from distsupport.bundle_text import bundle_reader
from distsupport.guidance import assert_rule

PLAYBOOKS = bundle_reader(Path(__file__).parents[3] / "src/devkit_catalog/maintenance/bundle/playbooks")

# The revision recheck each default playbook keeps on its own, without history.
REVISION_RECHECK = {
    "weekly-report.md": ("captured sha",),
    "drift-reconciliation.md": ("recheck head and dirty paths",),
    "review-refactor/SKILL.md": ("recheck head and dirty paths",),
    "performance-pass/SKILL.md": ("recheck head and dirty paths",),
}


@pytest.mark.contract(
    "CAP-DLV-maintenance-history#opt-in-composition", "CAP-DLV-maintenance-history#independent-defaults"
)
@pytest.mark.parametrize("relative", sorted(REVISION_RECHECK))
def test_default_playbooks_are_independent_of_history_availability(relative: str) -> None:
    raw = PLAYBOOKS.raw(relative)
    text = PLAYBOOKS.text(relative)
    # Installing history must not add probes, lifecycle commands, offers or completion gates.
    assert "maintenance history" not in text
    assert "history run" not in text
    assert "History completion" not in text
    assert_rule(raw, *REVISION_RECHECK[relative])
    assert len(raw.encode()) <= 12288
    if relative in ("review-refactor/SKILL.md", "performance-pass/SKILL.md"):
        assert_rule(raw, "outcome:", "update it once each work item integrates or stops")
    if relative == "weekly-report.md":
        assert_rule(raw, "create a companion outcome record", "publication outcome")


def test_drift_reconciliation_reads_a_rule_without_a_test_as_no_gap() -> None:
    """SPEC-opt-in-contract-evidence AC-13: collected tests support a rule; their absence is neither a mismatch nor
    a coverage gap."""
    raw = PLAYBOOKS.raw("drift-reconciliation.md")
    assert_rule(raw, "collected `contract` tests", "supporting evidence for a rule", "never as a requirement")
    assert_rule(raw, "rule without a collected test", "neither a mismatch nor a coverage gap")
    assert "[review]" not in PLAYBOOKS.text("drift-reconciliation.md")


def test_drift_reconciliation_reads_planned_direction_and_reports_a_stale_marker() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: planned direction is not drift; one the implementation already shows
    is a stale-marker finding, with entrypoints and Git age only selecting candidates."""
    raw = PLAYBOOKS.raw("drift-reconciliation.md")
    assert "[planned: <ID>]" not in PLAYBOOKS.text("drift-reconciliation.md")
    assert_rule(raw, "rule marked `[planned]`", "`status: planned`", "as direction, not drift")
    assert_rule(raw, "report as a finding", "implementation already shows", "(a stale marker)")
    assert_rule(raw, "entrypoints and git age only select candidates", "never prove it")
