"""The composed handoff commits its own transaction once (``ADR-composed-handoff-commits-its-own-transaction``).

A completed ``devkit spec proposal handoff <slug> --effort`` leaves ``dev-<slug>`` one clean direct child of the
reviewed base and reports HEAD as read after the hooks; a refused commit is a stopped handoff that keeps its writes;
the plain ``handoff <slug>`` stays write-only (``CAP-DLV-proposal-planning``).
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from devkit.advisory import AdvisoryError
from devkit_core.core import StatusRecord, dirty_paths, status_records
from spec_support.delivery import _cli, _complete_proposal, _copy_repo, _start_worktree
from spec_support.scope import git

from devkit_spec.base.errors import HandoffStaleError
from devkit_spec.features.delivery.cli.proposals import proposal_group
from devkit_spec.features.delivery.usecases.native_handoff import HandoffBaseDirtyError, HandoffUseCase, _commit_handoff

SUBJECT = "spec: hand off idea to Development"

# Rewrites the commit's metadata once, so the SHA `git commit` created is not the one HEAD names afterwards.
REWRITE = """#!/bin/sh
marker="$(git rev-parse --git-common-dir)/rewritten"
[ -f "$marker" ] && exit 0
git rev-parse HEAD > "$marker"
GIT_COMMITTER_DATE="2001-01-01T00:00:00Z" git commit -q --amend --no-edit --no-verify
"""
REFUSE = "#!/bin/sh\necho 'RULE-example refused the staged tree' >&2\nexit 1\n"


@pytest.fixture(scope="module")
def accepted_template(committed_synced_template: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A base whose main holds an accepted proposal with completed Planning; copied per case."""
    root = tmp_path_factory.mktemp("handoff-commit-template")
    repo = _copy_repo(committed_synced_template, root)
    wt = _start_worktree(repo, "plan-idea", root / "wt-idea")
    _complete_proposal(wt)
    git(repo, "merge", "-q", "--ff-only", "plan-idea")
    git(repo, "worktree", "remove", "--force", str(wt))
    git(repo, "branch", "-q", "-D", "plan-idea")
    return repo


@pytest.fixture
def base(tmp_path: Path, accepted_template: Path) -> Path:
    repo = tmp_path / "repo"
    shutil.copytree(accepted_template, repo, symlinks=True)
    return repo


def _hook(repo: Path, tmp_path: Path, name: str, body: str) -> None:
    hooks = tmp_path / "hooks"
    hooks.mkdir(exist_ok=True)
    (hooks / name).write_text(body)
    (hooks / name).chmod(0o755)
    git(repo, "config", "core.hooksPath", str(hooks))


def _worktree(repo: Path) -> Path:
    return repo.parent / "repo-wt-dev-idea"


@pytest.mark.parametrize("case", ["excluded", "anchor", "dependency"])
def test_excluded_projection_cannot_start_a_worktree(base: Path, case: str, tmp_path: Path) -> None:
    text = (base / ".devkit/managed/development/workflows/sdd-spec-feature.md").read_text()
    definition = base / ".devkit/workflows/sdd-spec-feature.md"
    definition.parent.mkdir(parents=True, exist_ok=True)
    if case == "dependency":
        # Simulate a legacy base committed before dependency validation was installed.
        _hook(base, tmp_path, "pre-commit", "#!/bin/sh\nexit 0\n")
        proposal = base / "docs/work/proposals/PROP-idea/proposal.md"
        proposal.write_text(proposal.read_text().replace("status: accepted", "status: accepted\ndepends_on: 42"))
        git(base, "add", "docs/work/proposals/PROP-idea/proposal.md")
    else:
        if case == "anchor":
            text = text.replace("anchor: spec.md", "anchor: other.md")
        else:
            text = text.replace("status: [queued, returned]", "status: [queued, returned, planned]")
        definition.write_text(text)
        git(base, "add", "-f", ".devkit/workflows/sdd-spec-feature.md")
    git(base, "commit", "-qm", "unusable handoff")
    evidence = {"task_id": "idea", "approach": "sdd", "origin": "/spec"}
    context = json.dumps({"mode": "continue", "task_id": "idea", "state": "active", "evidence": [evidence]})
    with pytest.raises(AdvisoryError) as error:
        HandoffUseCase(base).execute("idea", "low", task_context=context)
    assert error.value.code == ("SPEC_PROPOSAL_INVALID" if case == "dependency" else "WORKFLOW_NOT_BINDABLE")
    assert not _worktree(base).exists()
    assert not git(base, "branch", "--list", "dev-idea")


# AC-01
def test_a_completed_handoff_is_one_clean_child_of_the_reviewed_base(base: Path, tmp_path: Path) -> None:
    reviewed = git(base, "rev-parse", "HEAD")
    _hook(base, tmp_path, "post-commit", REWRITE)

    result = CliRunner().invoke(proposal_group, ["handoff", "idea", "--effort", "low", "-w", str(base)])

    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    assert lines[0].startswith("[HANDOFF: PROP-idea status=handed_off ")
    assert lines[1].startswith("[NEXT_CMD: uv run devkit workflow next --unit specs/")
    match = re.search(r" commit=([0-9a-f]{40})\]$", lines[0])
    assert match is not None, lines[0]
    worktree = _worktree(base)
    head = git(worktree, "rev-parse", "HEAD")
    original = (base / ".git/rewritten").read_text().strip()
    assert match.group(1) == head != original  # HEAD read after the rewriting hook, not the SHA git commit made
    assert git(worktree, "rev-list", "--parents", "-n", "1", head).split() == [head, reviewed]
    assert git(worktree, "log", "-1", "--format=%s") == SUBJECT
    assert git(worktree, "status", "--porcelain", "--untracked-files=all") == ""
    changed = git(worktree, "diff", "--name-only", "--no-renames", reviewed, head).splitlines()
    assert "docs/work/proposals/PROP-idea/proposal.md" in changed
    assert any(path.startswith("specs/") and path.endswith("/spec.md") for path in changed)


def test_translated_alias_collision_refuses_before_creating_worktree(base: Path) -> None:
    anchor = base / "docs/work/proposals/PROP-idea/proposal.md"
    anchor.write_text(anchor.read_text().replace("id: PROP-idea", "id: PROP-idea\naliases: [PROP-earlier]", 1))
    history = base / "specs/2026-12/20261201-earlier/spec.md"
    history.parent.mkdir(parents=True)
    history.write_text("---\nid: SPEC-earlier\ntitle: Attempt\napproach: adaptive-dev\nstatus: returned\n---\n")
    git(base, "add", ".")
    git(base, "commit", "-qm", "retain a returned attempt")
    result = CliRunner().invoke(proposal_group, ["handoff", "idea", "--effort", "low", "-w", str(base)])
    assert result.exit_code == 2 and "SPEC_PROPOSAL_TARGET_EXISTS" in result.output, result.output
    assert not _worktree(base).exists()
    assert not git(base, "branch", "--list", "dev-idea")
    assert not dirty_paths(base)


def test_a_dirty_base_names_real_paths_and_both_rename_names(base: Path) -> None:
    (base / "old.txt").write_text("content\n" * 20)
    git(base, "add", "old.txt")
    git(base, "commit", "-q", "-m", "old")
    git(base, "mv", "old.txt", "new.txt")
    (base / 'quo"te.txt').write_text("x\n")

    with pytest.raises(HandoffBaseDirtyError) as caught:
        HandoffUseCase(base).execute("idea", "low")

    assert caught.value.code == "SPEC_HANDOFF_BASE_DIRTY"
    assert list(caught.value.target_files) == ["new.txt", "old.txt", 'quo"te.txt']


def test_dirty_paths_read_a_worktree_column_rename(tmp_path: Path) -> None:
    repo = tmp_path / "small"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    (repo / "old.txt").write_text("content\n" * 20)
    git(repo, "add", "old.txt")
    git(repo, "commit", "-q", "-m", "old")
    (repo / "old.txt").rename(repo / "new.txt")
    git(repo, "add", "-N", "new.txt")
    assert status_records(repo, untracked="no") == [StatusRecord(" R", "new.txt", "old.txt")]  # worktree column only
    assert dirty_paths(repo, optional_locks=True) == ["new.txt", "old.txt"]


# AC-02; SPEC-git-operator-result-readiness AC-02
def test_a_refused_commit_stops_with_the_dirty_paths_and_keeps_the_writes(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reviewed = git(base, "rev-parse", "HEAD")
    _hook(base, tmp_path, "pre-commit", REFUSE)
    returned: list[dict[str, Any]] = []
    execute = HandoffUseCase.execute

    def spy(self: HandoffUseCase, slug: str, effort: str, *, task_context: str | None) -> dict[str, Any]:
        assert task_context is None
        returned.append(execute(self, slug, effort))  # the real handoff; only its result is kept for the checks
        return returned[-1]

    monkeypatch.setattr(HandoffUseCase, "execute", spy)

    result = CliRunner().invoke(proposal_group, ["handoff", "idea", "--effort", "low", "-w", str(base)])

    assert result.exit_code == 1, result.output
    lines = result.stdout.splitlines()
    assert lines[0].startswith("[HANDOFF_STOPPED: PROP-idea status=needs_recovery ")
    assert lines[0].endswith(" commit=-]")
    assert lines[1].startswith("[NEXT_ACTION: ") and "dev-idea" in lines[1] and "git -C" in lines[1]
    assert "[NEXT_CMD:" not in result.stdout and "[HANDOFF: " not in result.stdout
    assert "(SPEC_HANDOFF_COMMIT_REFUSED)" in result.stderr and "[ACTION] INPUT_ERROR" in result.stderr
    assert "[DETAIL] RULE-example refused the staged tree" in result.stderr
    target = next(line for line in result.stderr.splitlines() if line.startswith("[TARGET] "))
    assert "docs/work/proposals/PROP-idea/proposal.md" in target and "/spec.md" in target
    worktree = _worktree(base)
    assert git(worktree, "rev-parse", "HEAD") == reviewed
    status = git(worktree, "status", "--porcelain", "--untracked-files=all").splitlines()
    assert status and all(line[0] != " " for line in status)  # every write kept, staged and uncommitted
    assert list((worktree / "specs").glob("*/*-idea/spec.md"))
    # The result the use case returned: no next command anywhere, and the next action is the error's own fix.
    [payload] = returned
    assert payload["status"] == "needs_recovery" and payload["commit"] is None
    assert "next_command" not in payload and payload["handoff"]["next_command"] is None
    assert payload["next_action"] == payload["errors"][0]["advisory"]["fix"]
    error = payload["errors"][0]
    advisory = error["advisory"]
    assert error["code"] == advisory["code"] == "SPEC_HANDOFF_COMMIT_REFUSED" and advisory["mode"] == "INPUT_ERROR"
    assert advisory["details"] == ["RULE-example refused the staged tree"]  # the commit output, nothing else
    staged = git(worktree, "diff", "--cached", "--name-only", "--no-renames").splitlines()
    assert set(advisory["target_files"]) == set(staged)
    # The fix commits in the Development worktree and never reruns the handoff, which refuses that worktree.
    fix = advisory["fix"]
    assert f"git -C {worktree.resolve()} commit" in fix and "do not rerun" in fix
    assert "<" not in fix and "report" not in fix


# AC-01 (spec.md assumption 1): a landed commit that is not clean input is repaired in place, never rerun
def test_a_landed_commit_that_leaves_files_is_repaired_in_place(base: Path, tmp_path: Path) -> None:
    reviewed = git(base, "rev-parse", "HEAD")
    _hook(base, tmp_path, "post-commit", "#!/bin/sh\necho left > left-behind.txt\n")

    result = HandoffUseCase(base).execute("idea", "low")

    worktree = _worktree(base)
    assert result["status"] == "needs_recovery"
    assert result["commit"] == git(worktree, "rev-parse", "HEAD") != reviewed
    assert "next_command" not in result and result["handoff"]["next_command"] is None
    error = result["errors"][0]
    assert error["code"] == "SPEC_HANDOFF_STALE"
    assert "dirty: left-behind.txt" in error["advisory"]["details"]
    assert result["next_action"] == error["advisory"]["fix"]
    assert "do not rerun" in result["next_action"] and str(worktree) in result["next_action"]


# AC-04
def test_the_plain_handoff_stays_write_only(base: Path) -> None:
    worktree = _start_worktree(base, "dev-idea", base.parent / "plain-dev-idea")
    before = git(worktree, "rev-parse", "HEAD")

    result = CliRunner().invoke(proposal_group, ["handoff", "idea", "-w", str(worktree)])

    assert result.exit_code == 0, result.output
    assert result.stdout.startswith("[HANDOFF: PROP-idea spec=SPEC-idea ")
    assert " commit=" not in result.stdout.splitlines()[0]
    assert git(worktree, "rev-parse", "HEAD") == before
    assert git(worktree, "status", "--porcelain", "--untracked-files=all") != ""


# AC-01
@pytest.mark.contract("CAP-DLV-proposal-handoff#verification-boundary")
def test_a_handoff_reports_its_git_effects_and_leaves_landed_verification_pending(base: Path) -> None:
    reviewed = git(base, "rev-parse", "HEAD")

    result = CliRunner().invoke(
        proposal_group, ["handoff", "idea", "--effort", "low", "-w", str(base), "--format", "json"]
    )

    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    worktree = _worktree(base)
    # The confirmed Git effects: the created worktree and the handoff commit HEAD names.
    assert payload["status"] == "handed_off" and payload["errors"] == []
    assert payload["worktree"]["created"] is True and payload["commit"] == git(worktree, "rev-parse", "HEAD")
    # The reviewed base stays where it was, clean: the handoff commits only in the Development worktree.
    assert git(base, "rev-parse", "HEAD") == reviewed and git(base, "status", "--porcelain") == ""
    # No landed-head verification is claimed: the exit 0 is the Git effects, never a final-test pass.
    assert not {"verification", "landed_sha", "target_sha"} & set(payload)
    # That verification stays ahead in the handed-off unit, which starts Development.
    unit = payload["handoff"]["dir"]
    assert payload["next_command"] == f"uv run devkit workflow next --unit {unit}"
    step = json.loads(_cli(worktree, "workflow", "next", "--unit", unit, "--no-lint", "--format", "json"))
    assert step["stage"]["id"] not in {"final-change-report", "integration-approval", "integrate", "merge"}
    assert not {"final-change-report", "integrate"} & set(step["done"])


def test_reused_checkout_policy_is_validated_before_setup(base: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from devkit.advisory import AdvisoryError

    from devkit_spec.features.delivery.usecases import native_handoff

    checkout = base.parent / "reusable"
    (checkout / ".devkit").mkdir(parents=True)
    (checkout / ".devkit/config.toml").write_text('[tool.spec]\nworktree="invalid"\n')
    monkeypatch.setattr(native_handoff, "_existing", lambda *args: True)
    monkeypatch.setattr(native_handoff, "path_for", lambda *args: checkout)
    monkeypatch.setattr(native_handoff, "prepare_worktree", lambda *args: pytest.fail("setup started"))
    evidence = {"task_id": "api7", "approach": "sdd", "origin": "/spec"}
    context = json.dumps({"mode": "continue", "task_id": "api7", "state": "active", "evidence": [evidence]})
    with pytest.raises(AdvisoryError) as error:
        HandoffUseCase(base).execute("idea", "medium", task_context=context)
    assert error.value.code == "SPEC_CONFIG_INVALID"


def test_handoff_does_not_stage_changes_on_a_moved_tip(base: Path) -> None:
    previous = git(base, "rev-parse", "HEAD")
    git(base, "commit", "--allow-empty", "-m", "newer work")
    path = base / "notes.md"
    path.write_text("pending")
    with pytest.raises(HandoffStaleError, match="moved during handoff"):
        _commit_handoff(base, "idea", previous)
    assert git(base, "diff", "--cached", "--name-only") == ""
    assert path.read_text() == "pending"
