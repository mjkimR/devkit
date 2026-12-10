"""``living-spec-writing`` keeps a one-line authoring essence for summaries, references and steering documents and
points to the rule guides, which own the mechanics; the guides no longer send the reader back for those mechanics."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from docs_support.bundle_text import raw


def _section(heading: str) -> str:
    body = raw("instructions/living-spec-writing.md")
    return body.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def test_summaries_point_to_the_document_summary_guide_which_owns_the_mechanics() -> None:
    section = _section("Summaries")
    assert_rule(section, "double-quoted english sentences", "`devkit rules explain RULE-document-summary`")
    assert "devkit docs search" not in section and "drops out of the index" not in section
    guide = raw("rules/document_summary/guide.md")
    assert_rule(guide, "subject and its boundary", "skip status, history and boilerplate")
    assert_rule(guide, "rewrite the summary whenever", "contract changes")
    assert_rule(guide, "double-quoted yaml string", "`: `", "drops out of the index")
    assert "living-spec-writing" not in guide


def test_references_point_to_the_document_reference_guide_and_keep_the_rename_steps() -> None:
    section = _section("References")
    assert_rule(section, "`devkit rules explain RULE-document-reference`", "full id", "ordinary link")
    assert_rule(section, "to rename a document", "`aliases`", "`devkit rules fix`")
    guide = raw("rules/document_reference/guide.md")
    assert_rule(guide, "`docs:living-spec-writing`", "(references)", "rename steps")
    id_guide = raw("rules/id_convention/guide.md")
    assert_rule(id_guide, "rewriting a reference", "`devkit rules explain RULE-document-reference`")
