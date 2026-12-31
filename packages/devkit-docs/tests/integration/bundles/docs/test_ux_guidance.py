"""The ``docs`` bundle's UX guidance: template, seed, ``ux-writing`` and step citations (SPEC-ux-documentation AC-11,
AC-12)."""

from __future__ import annotations

import re

from devkit_dist.features.distribution.services.bundles import load_bundle
from distsupport.guidance import assert_rule
from docs_support.bundle_text import BUNDLE, raw, text

COLUMNS = "| Trigger | Step | From | To | Target | Capability | Feedback |"


def test_the_template_carries_the_element_links_and_sections() -> None:
    template = raw("templates/ux.md")
    for line in ("id: UX-<slug>", "element: screen", "status: planned", "usecases:", "capabilities:"):
        assert line in template, line
    assert "# screen | modal | panel" in template and "# planned | active | retired" in template
    for heading in ("## 1. Purpose", "## 2. Content", "## 3. States", "## 4. Interactions", "## 5. Evidence"):
        assert f"\n{heading}\n" in template, heading
    assert COLUMNS in template and "ux-writing" in template


def test_the_bundle_supplies_the_ux_guide_but_no_register() -> None:
    seed = BUNDLE / "seed/docs"
    assert (BUNDLE / "guides/behavior/ux/README.md").is_file()
    assert not (seed / "reference/background/ux-objects.md").exists()
    assert "| **`behavior/ux/`** | UX Documents |" in raw("seed/docs/README.md")
    assert (
        "templates/{capability,invariant,usecase,ux,decision,intent,milestone,design,domain,operations,reference}.md"
        in text(BUNDLE / "AGENTS.md")
    )


def test_ux_writing_is_a_core_instruction_with_the_agreed_rules() -> None:
    bundle = load_bundle(BUNDLE)
    assert "ux-writing" in bundle.select(["core"])
    guide = raw("instructions/ux-writing.md")
    assert_rule(guide, "two or three", "contrasting candidates", "recommendation")
    assert_rule(guide, "never", "character-cell layout")
    assert_rule(guide, "every object", "glossary term", "`docs/reference/background/glossary.md`")
    assert "`docs/reference/background/ux-objects.md`" in guide
    assert_rule(guide, "`docs/reference/background/ux-objects.md`", "first UX document", "nothing seeds")
    assert_rule(guide, "visual style", "background style files", "never restate")
    assert_rule(guide, "medium", "wireframe", "mock-up", "screenshot", "project's")
    assert_rule(guide, "use case steps", "cite", "screens", "`usecase-writing`")
    assert_rule(guide, "draft", "change creates", "UX, UC or CAP ID", "plain text")
    usecase = raw("instructions/usecase-writing.md")
    assert_rule(usecase, "step", "may cite", "UX ID", "screen")
    assert_rule(usecase, "system step", "cites", "screen", "response")


def test_optional_item_example_reuses_a_local_key_across_transitions() -> None:
    guide = raw("instructions/ux-writing.md")
    assert_rule(guide, "declare", "once", "UX document", "{#item:files}")
    assert_rule(guide, "Trigger", "{item:files}", "same document")
    assert_rule(guide, "omit", "suffixes", "matching labels")
    assert_rule(guide, "docs graph paths", "--matrix element-action", "--matrix step-element")
    assert len(re.findall(r"^- .+ \{#item:files\}$", guide, re.MULTILINE)) == 1
    rows = [
        line.strip("|").split("|") for line in guide.splitlines() if line.startswith("|") and "{item:files}" in line
    ]
    assert all(len(row) == 7 for row in rows)
    assert len({row[0].strip() for row in rows}) == 1
    assert all(row[0].rstrip().endswith(" {item:files}") for row in rows)
    assert len({row[2].strip() for row in rows}) >= 2


def test_ux_writing_maps_surfaces_beyond_pages_and_forms_onto_the_contract() -> None:
    """SPEC-ux-writing-non-page-surfaces AC-01 to AC-05, AC-07 and the template comment of AC-02."""
    guide = raw("instructions/ux-writing.md")
    description = re.search(r"^description: (.+)$", guide, re.MULTILINE)
    assert description is not None and "surfaces beyond pages and forms" in description.group(1)
    assert len(description.group(1)) <= 300
    assert "\n## Surfaces beyond pages and forms\n" in guide
    assert_rule(
        guide, "**element**", "perceives as one place", "`screen`", "`panel`", "content names", "`modal`", "dismissed"
    )
    assert_rule(guide, "**continuous input**", "content and states", "advances a use case step", "global control")
    assert_rule(guide, "**continuous input**", "does not list every input")
    assert_rule(guide, "**modes**", "state names", "from and to cells", "`populated`", "only where they apply")
    assert_rule(guide, "**transitions**", "replaces what the person sees", "target is another ux document")
    assert_rule(guide, "**transitions**", "mode on the same surface", "from and to differ", "empty target")
    assert_rule(guide, "**steps**", "outcome is perceived", "`usecase-writing`")
    assert_rule(
        guide, "**no task flow**", "`usecases` empty", "interactions header", "`rule-ux-links`", "`rule-ux-coverage`"
    )
    assert_rule(guide, "**no task flow**", "`close` or `back` row", "global control", "`global: <reason>`")
    assert_rule(guide, "**states**", "`populated`", "modes of a surface", "`surfaces beyond pages and forms`")
    assert_rule(guide, "**mismatch**", "as feedback", "evidence a rule change needs")
    usecase = raw("instructions/usecase-writing.md")
    assert_rule(usecase, "long-running activity", "one step", "outcome is", "perceived")
    assert_rule(usecase, "judgement the system makes", "reaches no element", "`off screen: <reason>`")
    template = raw("templates/ux.md")
    assert_rule(template, "one row per trigger that serves a step or is a global control", "continuous input")
