"""Host notes stay in the Host checkout across delegated worktree cleanup."""

from pathlib import Path

import pytest
from distsupport.guidance import assert_rule

GUIDE = ".devkit/managed/development/context/working-context.md"


@pytest.mark.contract("CAP-DIST-working-context#preserve-conclusions")
def test_installed_retirement_procedure(synced_template: Path) -> None:
    guide = (synced_template / GUIDE).read_text()
    before, after = guide.split("uv run devkit context retire --preview", 1)
    assert_rule(before, "authorized handoff", "rationale", "source links", "open checks", "next authorized action")
    assert_rule(before, "verify the destination", "applicable conclusions", "scope", "source assignment and version")
    assert_rule(before, "your own note", "task evidence is active", "activity on that assignment has stopped")
    assert_rule(
        after, "stopped: true", "generation", "revision", "context retire --format json", "`retired` to be true"
    )
    assert_rule(after, "CONTEXT_STALE", "repeat the checks and preview")


@pytest.mark.parametrize("host", [".agents", ".claude"])
@pytest.mark.parametrize(
    ("path", "operation"),
    [
        ("spec-review-proposal/SKILL.md", "devkit spec proposal accept-plan"),
        ("spec/references/proposal-rejection.md", "devkit worktree finish plan-<slug> --discard"),
        ("spec-integrate/SKILL.md", "devkit integration integrate"),
        ("spec/references/worktree.md", "devkit worktree finish <branch>"),
        ("spec-orchestrate/references/git-operator-dispatch.md", "quiesce writers"),
    ],
)
def test_delegated_cleanup_needs_no_note_procedure(synced_template: Path, host: str, path: str, operation: str) -> None:
    procedure = (synced_template / host / "skills" / path).read_text()
    assert operation in procedure
    assert GUIDE not in procedure
    assert "context retire" not in procedure and "optional notes" not in procedure
