"""A missing style file uses project ownership without seeding or expanding scope."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from docs_support.bundle_text import BUNDLE, raw


def test_style_source_fallback_is_conditional_project_owned_and_scoped() -> None:
    guide = raw("instructions/ux-writing.md")
    section = guide.split("## What stays with the project", 1)[1].split("## Candidates", 1)[0]
    assert_rule(section, "visual style", "cite", "existing project-owned style/token source")
    assert_rule(
        section,
        "If no style source exists and the change decides visual style",
        "shared project-owned style source",
        "within the agreed task/document scope",
        "cite it from the Screens drafts and UX documents",
    )
    assert_rule(section, "steering background", "follow `living-spec-writing` for its location, title and summary")
    assert_rule(section, "existing style-source convention", "no fixed filename or seeded file is required")
    assert_rule(
        section,
        "outside the authorized write scope",
        "record the needed path for the scope",
        "before writing it",
        "fallback grants no additional write authority",
    )
    assert not (BUNDLE / "seed/docs/reference/background/visual-style.md").exists()
