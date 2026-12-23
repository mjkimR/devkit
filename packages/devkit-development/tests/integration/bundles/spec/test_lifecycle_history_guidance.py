"""The spec constitution keeps the SDD history obligations explicit on the lifecycle side."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw


def test_constitution_keeps_decision_and_spec_history() -> None:
    # The docs bundle text carries no lifecycle markers (devkit-docs test_distribution), so these obligations live here.
    constitution = raw("context/sdd.md")
    assert_rule(constitution, "changed decision", "new ADR", "`supersedes`")
    assert_rule(constitution, "`status: completed`", "in place as history", "new spec")
