"""The source of the replaced scope and its reciprocal copy are explicit in writing guidance; ``decision-writing``
owns the supersession procedure and the template, seeded README and rule guide point to it."""

from distsupport.guidance import assert_rule
from docs_support.bundle_text import raw, text

STATEMENT = "Supersedes in part `ADR-<old>`: <the replaced clauses>."


def test_decision_writing_owns_the_statement_and_source_copy() -> None:
    # The statement is the literal format authors copy, so it stays an exact phrase.
    assert STATEMENT in text("instructions/decision-writing.md")
    assert_rule(raw("instructions/decision-writing.md"), "pointer repeats", "code spans included")


def test_the_template_and_seeded_readme_point_to_decision_writing_without_restating_it() -> None:
    for relative in ("templates/decision.md", "seed/docs/direction/decisions/README.md"):
        body = text(relative)
        assert "decision-writing" in body and "supersession" in body.lower(), relative
        assert "pointer repeats" not in body and "code spans included" not in body, relative
        assert STATEMENT not in body, relative


def test_the_rule_guide_maps_findings_to_fixes_and_points_to_decision_writing() -> None:
    guide = raw("rules/decision_supersession/guide.md")
    assert_rule(guide, "`docs:decision-writing` instruction (Supersession)", "owns the policy")
    assert "| Finding | Fix |" in guide
    rows = [row for row in guide.splitlines() if row.startswith("| `")]
    for finding in (
        "needs a partial statement",
        "needs superseded status or a partial pointer",
        "must repeat the statement text",
        "stray partial statement",
        "duplicated partial statement",
        "empty partial statement",
        "superseded_by is valid only with status superseded",
    ):
        assert any(finding in row for row in rows), finding
    assert "## Example" not in guide
