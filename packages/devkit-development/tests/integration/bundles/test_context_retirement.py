"""Check the Host's route to retirement before an installed SDD procedure can remove a checkout."""

from pathlib import Path

import pytest
from distsupport.guidance import assert_rule

GUIDE = ".devkit/managed/development/context/working-context.md"
SECTION = "Before worktree removal"


@pytest.mark.contract("CAP-DIST-working-context#preserve-conclusions")
def test_installed_retirement_procedure(synced_template: Path) -> None:
    guide = (synced_template / GUIDE).read_text()
    removal = guide.split(f"## {SECTION}\n", 1)[1].split("\n## ", 1)[0]
    before, after = removal.split("retire each stopped binding", 1)
    assert_rule(before, "preserve only applicable conclusions", "survives removal", "reread it before retirement")
    assert_rule(
        after,
        "original checkout",
        "`retired` to be true",
        "context retire --format json",
        "hold cleanup",
        "without notes",
    )
    assert_rule(after, "already removed checkout", "never recreate the checkout")
    assert_rule(after, "explicit authorization", "offline", "preserve unrelated records and holds")


@pytest.mark.parametrize("host", [".agents", ".claude"])
@pytest.mark.parametrize(
    ("path", "operation"),
    [
        ("spec-review-proposal/SKILL.md", "devkit spec proposal accept-plan"),
        ("spec/references/proposal-rejection.md", "devkit worktree finish plan-<slug> --discard"),
        ("spec-integrate/SKILL.md", "devkit integration integrate"),
        ("spec/references/worktree.md", "devkit worktree finish <branch>"),
    ],
)
@pytest.mark.contract("CAP-DIST-working-context#preserve-conclusions")
def test_host_closes_optional_notes_before_removal(synced_template: Path, host: str, path: str, operation: str) -> None:
    procedure = (synced_template / host / "skills" / path).read_text()
    before = procedure[: procedure.index(operation)]
    assert_rule(before, "Host", "optional notes", "while task evidence is active", SECTION, GUIDE)
    if operation == "devkit integration integrate":
        assert_rule(before, "before running or dispatching integration", "including under `auto`")


@pytest.mark.contract("CAP-DIST-working-context#preserve-conclusions")
@pytest.mark.parametrize("host", [".agents", ".claude"])
def test_host_keeps_retirement_when_dispatching_cleanup(synced_template: Path, host: str) -> None:
    dispatch = (synced_template / host / "skills/spec-orchestrate/references/git-operator-dispatch.md").read_text()
    assert_rule(dispatch, "before dispatching `execute-integration`", "under `auto`", "`cleanup`", SECTION, GUIDE)
    assert_rule(dispatch, "optional notes", "while task evidence is active", "keep retirement with the Host")
