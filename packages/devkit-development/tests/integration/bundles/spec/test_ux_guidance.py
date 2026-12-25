"""The ``development`` bundle's UX guidance: the placement of drafts and the UX review before code (SPEC-ux-documentation
AC-14). The ``docs`` bundle's UX template, seed, ``ux-writing`` and step citations are tested in ``devkit-docs``."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw


def test_drafts_and_the_review_precede_the_plan() -> None:
    entry = raw("skills/spec-specify/SKILL.md")
    assert_rule(entry, "**Screens**", "what a person sees", "UX review", "(references/screens.md)")
    assert_rule(entry, "Screens section", "UX review", "(references/screens.md)", "before the plan")
    specify = raw("skills/spec-specify/references/screens.md")
    assert_rule(specify, "**Screens**", "add", "`Screens` section", "`spec.md`", "`ux`", "`ux-writing`")
    assert_rule(specify, "**Screens**", "carry", "Screens drafts", "`target-docs.md`")
    assert_rule(specify, "Screens section", "offer", "optional UX review", "before the plan", "`ux-reviewer`")
    assert_rule(specify, "`ux-reviewer`", "before `spec-plan` (feature)", "`plan-tasks` (bugfix)")
    for reference in ("feature", "bugfix"):
        assert_rule(raw(f"skills/spec-specify/references/{reference}.md"), "**Screens**", "draft", "`SKILL.md` §4")


def test_spec_sync_writes_the_drafts_and_lists_them() -> None:
    sync = raw("skills/spec-sync/SKILL.md")
    assert_rule(sync, "Screens", "`Screens` section", "(references/screens.md)")
    assert_rule(sync, "every drafted screen", "`docs/behavior/ux/` target")
    sync = raw("skills/spec-sync/references/screens.md")
    assert_rule(sync, "each draft", "`Screens` section", "`docs/behavior/ux/<area>/UX-<slug>.md`")
    assert_rule(sync, "`Screens` section", "register rows", "`docs/reference/background/ux-objects.md`")


def test_the_effort_table_and_acceptance_request_name_the_ux_review() -> None:
    effort = raw("skills/spec/references/effort.md.jinja")
    row = next(line for line in effort.splitlines() if line.startswith("| UX review"))
    cells = [cell.strip() for cell in row.strip("|").split("|")]
    assert cells[2].startswith("recommended when screens change") and cells[3].startswith(
        "recommended when screens change"
    )
    assert_rule(raw("skills/spec/references/effort.md"), "UX review", "optional delegation", "not a stage", "gate")
    assert_rule(raw("workflows/sdd-proposal.md"), "`plan-accept`", "each `ux-review` round", "open findings")
    assert_rule(raw("skills/spec/references/planning.md"), "`ux-reviewer`", "open findings", "`plan-accept` request")


def test_namespace_ux_register_consumers_read_global_and_local() -> None:
    paths = (
        "skills/spec-specify/references/screens.md",
        "skills/spec-sync/references/screens.md",
        "skills/spec-ux-review/SKILL.md",
        "skills/spec-delegate/references/payload.md",
    )
    for path in paths:
        guide = raw(path)
        assert "docs/packages/<name>/reference/background/ux-objects.md" in guide, path
    assert "read both" in raw("skills/spec-sync/references/screens.md")
    assert "root and selected namespace" in raw("skills/spec-ux-review/SKILL.md")
