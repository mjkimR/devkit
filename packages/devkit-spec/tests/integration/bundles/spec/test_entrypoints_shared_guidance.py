"""Shared artifact guidance names only the `devkit shared` CLI, without sweep."""

import re

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw, text


def test_local_orchestration_shared_guidance():
    orchestrate = text("skills/spec-orchestrate/SKILL.md")
    assert "devkit shared put|get|list" in orchestrate
    assert not re.search(r"\bshared_(?:put|get|list|sweep)\b|\bMCP\b", orchestrate, re.I)
    assert not re.search(
        r"\b(?:integration_(?:integrate|prepare|resume|status)|spec_(?:proposal_report(?:_template)?|plan_accept|handoff))\b"
        r"|native (?:approval|confirmation|form)",
        orchestrate,
        re.I,
    )
    assert_rule(
        raw("skills/spec-orchestrate/SKILL.md"), "`devkit shared put|get|list`", "sweeping", "expiration", "internally"
    )
