"""The ``docs`` bundle's milestone template: plain completion assertions and its frontmatter. The ``spec`` bundle's
close-review procedure that fills them is tested in ``devkit-development``."""

from __future__ import annotations

from devkit_core.core.frontmatter import parse
from docs_support.bundle_text import BUNDLE, flat, raw


def test_the_milestone_template_carries_plain_completion_assertions() -> None:
    template = raw("templates/milestone.md")
    body = flat(template.split("## Completion review\n", 1)[1])
    assert body.count("Decomposition: pending") == 1
    assert body.count("Direct proposal work: pending") == 1
    assert "- [ ]" not in body
    data = parse(template).data
    assert data is not None
    assert set(data) == {"id", "title", "summary", "status", "created_at", "depends_on", "proposals"}
    assert data["proposals"] == []
    assert "milestone:" not in raw("templates/queued-proposal.md")


def test_the_milestone_template_is_planned_without_dependencies() -> None:
    template = (BUNDLE / "templates/milestone.md").read_text()
    assert "status: planned" in template and "depends_on: []" in template
