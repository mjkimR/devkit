"""The post-handoff link check and the worktree reference name where link fixes are committed after the composed
handoff and how a sibling draft's later base-merge conflict is resolved (SPEC-git-operator-result-readiness AC-08,
``FB-handoff-rewrite-edits-sibling-draft``, SPEC-handoff-conflict-resolution AC-07)."""

from __future__ import annotations

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

POST_HANDOFF = "skills/spec-next/references/post-handoff.md"
WORKTREE = "skills/spec/references/worktree.md.jinja"
RECOVERY = "skills/spec-integrate/references/recovery.md"


def test_link_fixes_after_the_composed_handoff_are_a_later_host_commit() -> None:
    text = raw(POST_HANDOFF)
    assert "same change" not in text
    assert_rule(text, "plain handoff commits", "nothing", "commit these fixes with its writes")
    assert_rule(text, "composed handoff", "already committed its transaction", "`commit=`")
    assert_rule(text, "SPEC_PROPOSAL_LINK_UNRESOLVED", "SPEC_PROPOSAL_REFS_REWRITTEN", "outside the new spec")
    assert_rule(text, "later Host commit before a worker", "starts")
    worktree = raw(WORKTREE)
    assert_rule(worktree, "commits its own transaction", "post-handoff link check", "later commit before a worker")
    assert_rule(worktree, "SPEC_HANDOFF_COMMIT_REFUSED", "stay staged", "commit there", "rerun refuses")


def test_a_sibling_conflict_is_settled_by_the_base_merge_recovery() -> None:
    text = raw(POST_HANDOFF).split("## Sibling drafts", 1)[1]
    assert_rule(text, "rewrites a sibling draft's `depends_on`", "own Planning", "would dangle")
    assert_rule(text, "conflicts in", "`docs/work/proposals/PROP-<other>/`")
    assert_rule(text, "base-merge recovery", "`spec-integrate`", "`devkit spec proposal settle-conflicts`")
    assert_rule(text, "`devkit rules fix`", "`PROP-<slug> was handed off`", "`SPEC-<slug>`")
    assert "git checkout --theirs" not in text


def test_the_recovery_settles_id_only_conflicts_after_generated_resolve() -> None:
    recovery = raw(RECOVERY).split("## Base merge after a Git refusal", 1)[1]
    assert_rule(
        recovery,
        "`devkit generated resolve` first",
        "Then run `devkit spec proposal settle-conflicts`",
        "only rewrote handed-off `PROP-` IDs",
        "stages it",
        "remaining by hand: its `[UNSETTLED]` paths",
    )


def test_statements_replace_pointer_clarification() -> None:
    from pathlib import Path

    import devkit_spec

    bundle = Path(devkit_spec.__file__).parent / "bundles/development/bundle"
    post = raw(POST_HANDOFF)
    assert "clarif" not in post
    consolidation = (bundle / "playbooks/adr-consolidation/SKILL.md").read_text()
    assert "devkit docs refs <ID> --supersedes" in consolidation
    assert "superseder's `Supersedes in part` statement" in consolidation
    assert "without the source citation" in consolidation
    assert_rule(consolidation, "keep the statement", "reciprocal pointer", "equal")


def test_review_preserves_examples_and_unrelated_sibling_links() -> None:
    text = raw(POST_HANDOFF)
    assert_rule(text, "[UNRESOLVED_LINK", "reference definitions", "original directory")
    assert_rule(text, "fenced examples", "keep", "intentional")
    assert_rule(text, "sibling", "../proposal.md", "unchanged")
    assert "rg -n" not in text
