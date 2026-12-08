"""The source of the replaced scope and its reciprocal copy are explicit in writing guidance."""

from distsupport.guidance import assert_rule
from docs_support.bundle_text import raw, text


def test_decision_guidance_names_statement_and_source_copy() -> None:
    for relative in ("templates/decision.md", "instructions/decision-writing.md", "seed/docs/decisions/README.md"):
        # The statement is the literal format authors copy, so it stays an exact phrase.
        assert "Supersedes in part `ADR-<old>`: <the replaced clauses>." in text(relative), relative
        assert_rule(raw(relative), "pointer repeats", "code spans included")
