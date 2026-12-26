"""Retirement guidance in the ``docs`` bundle: retiring or restoring a Living Spec document moves it across its docs
root's archive with an authored ``git mv``, checked destination, created parent and repaired links."""

from __future__ import annotations

from pathlib import Path

from distsupport.guidance import assert_rule

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_docs/bundles/docs/bundle"


def test_living_spec_writing_states_the_retirement_move_steps() -> None:
    body = (BUNDLE / "instructions/living-spec-writing.md").read_text()
    assert_rule(body, "to retire a document", "`status: retired`", "same commit", "docs root's archive")
    assert_rule(body, "`<docs-root>/_archive/<kind-directory>/<remainder>`", "`docs/packages/<name>/`")
    assert_rule(body, "`design-<slug>/` bundle", "`<id>/artifacts/` subtree", "invariant document's `<id>/`")
    assert_rule(
        body, "destination exists", "stop without moving", "parent directory", "`git mv <source> <destination>`"
    )
    assert_rule(body, "repair the relative links", "cross the moved boundary", "both directions")
    assert_rule(body, "`devkit rules check`", "`rule-id-convention`", "`rule-markdown-link`")
    assert_rule(body, "to restore a retired document", "move it back out of the archive", "same steps")


def test_the_id_convention_guide_points_to_the_retire_steps_without_restating_them() -> None:
    guide = (BUNDLE / "rules/id_convention/guide.md").read_text()
    assert_rule(guide, "placement finding", "expected path", "`docs:living-spec-writing`", "retire steps")
    assert "git mv" not in guide and "`<docs-root>/_archive/<kind directory>/<remainder>`" not in guide
