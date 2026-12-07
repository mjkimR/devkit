from pathlib import Path

import pytest

ROOT = Path(__file__).parents[3] / "src/devkit_catalog/maintenance/bundle/playbooks"


@pytest.mark.contract(
    "CAP-DLV-maintenance-history#opt-in-composition", "CAP-DLV-maintenance-history#independent-defaults"
)
@pytest.mark.parametrize(
    "relative", ["weekly-report.md", "drift-reconciliation.md", "review-refactor/SKILL.md", "performance-pass/SKILL.md"]
)
def test_default_playbooks_are_independent_of_history_availability(relative: str) -> None:
    text = (ROOT / relative).read_text()
    # Installing history must not add probes, lifecycle commands, offers or completion gates.
    assert "maintenance history" not in text
    assert "history run" not in text
    assert "History completion" not in text
    assert "Recheck HEAD and dirty paths" in text or "captured SHA" in text
    assert len(text.encode()) <= 12288
    if relative in ("review-refactor/SKILL.md", "performance-pass/SKILL.md"):
        assert "Update it once each work item integrates or stops." in text
    if relative == "weekly-report.md":
        assert "Create a companion outcome record" in text


def test_drift_reconciliation_reads_a_rule_without_a_test_as_no_gap() -> None:
    """SPEC-opt-in-contract-evidence AC-13: collected tests support a rule; their absence is neither a mismatch nor
    a coverage gap."""
    text = " ".join((ROOT / "drift-reconciliation.md").read_text().split())
    assert "supporting evidence for a rule, never as a requirement" in text
    assert "Record a rule without a collected test as neither a mismatch nor a coverage gap." in text
    assert "[review]" not in text


def test_drift_reconciliation_reads_planned_direction_and_reports_a_stale_marker() -> None:
    """SPEC-decouple-planned-rule-markers AC-09: planned direction is not drift; one the implementation already shows
    is a stale-marker finding, with entrypoints and Git age only selecting candidates."""
    text = " ".join((ROOT / "drift-reconciliation.md").read_text().split())
    assert "[planned: <ID>]" not in text
    assert "Read a rule marked `[planned]` or a document with `status: planned` as direction, not drift" in text
    assert "report as a finding one whose behavior the implementation already shows (a stale marker)" in text
    assert "Entrypoints and Git age only select candidates" in text
