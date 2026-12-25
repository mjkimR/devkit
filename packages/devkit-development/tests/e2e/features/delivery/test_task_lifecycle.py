"""Run one identified SDD request across fresh CLI processes in a consumer repository."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from spec_support.delivery import _cli, _copy_repo, _devkit, _start_worktree
from spec_support.scope import git, write

from devkit_spec.features.proposals import SKELETON_MARKER

PROP = "docs/work/proposals/PROP-api"
CONFIG = ".devkit/config.toml"


def _json(root: Path, *args: str, code: int = 0) -> dict:
    result = _devkit(*args, "-w", str(root), "--format", "json")
    assert result.returncode == code, (args, result.stdout, result.stderr)
    return json.loads(result.stdout)


def _intake(root: Path, name: str, *, explicit: bool = False) -> dict:
    request = {"mode": "new", "task_id": name}
    if explicit:
        request["entry"] = "/spec"
    result = subprocess.run(
        [sys.executable, "-m", "devkit_dist", "config", "task-approach", "-w", str(root)],
        input=json.dumps(request),
        capture_output=True,
        text=True,
        check=True,
        env={k: v for k, v in os.environ.items() if not k.startswith("DEVKIT_")},
    )
    return json.loads(result.stdout)["task"]


def _context(task: dict) -> tuple[str, str]:
    assert task["origin"] == "/spec" and task["approach"] == "sdd"
    return "--task-context", json.dumps(
        {"mode": "continue", "task_id": task["task_id"], "state": "active", "evidence": [task]}, indent=2
    )


def _commit(root: Path, message: str) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-qm", message)
    return git(root, "rev-parse", "HEAD")


def _project(root: Path, default: str, policy: str = "ask") -> str:
    path = root / CONFIG
    path.write_text(
        path.read_text()
        + f'\n[development]\napproach = "{default}"\n[workflow.approvals]\n'
        + "".join(f'{gate} = "{policy}"\n' for gate in ("plan-accept", "proposal-handoff", "dev-integration"))
    )
    write(root, "notes/current.txt", "An independent adaptive task.\n")
    return _commit(root, "Configure the consumer")


def test_session_and_direct_entry_leave_other_tasks_adaptive(tmp_path: Path, committed_synced_template: Path):
    root = _copy_repo(committed_synced_template, tmp_path)
    base = _project(root, "adaptive-dev")
    session = _intake(root, "session", explicit=True)
    assert _json(root, "spec", "policy", *_context(session))["task"] == session
    assert git(root, "status", "--porcelain") == ""
    assert not (root / "specs").exists()

    direct = _start_worktree(root, "dev-api", tmp_path / "direct")
    evidence = _context(_intake(direct, "api7", explicit=True))
    args = ("spec", "new", "api", "--summary", "Add an API.")
    refs = git(direct, "show-ref")
    index = git(direct, "write-tree")
    assert _json(direct, *args, code=2)["error"]["code"] == "SPEC_LIFECYCLE_INACTIVE"
    assert git(direct, "show-ref") == refs and git(direct, "write-tree") == index
    assert not (direct / "specs").exists()
    created = _json(direct, *args, *evidence)
    assert created["workflow"] == "sdd-spec-feature"
    assert _intake(direct, "parallel")["approach"] == "adaptive-dev"
    assert _json(direct, "workflow", "next", "--unit", created["dir"])["stage"]["id"] == "specify"
    assert git(direct, "diff", base, "--", ".devkit", "notes") == ""
    assert _intake(root, "following")["approach"] == "adaptive-dev"


def _feedback(root: Path, unit: str) -> None:
    _cli(
        root,
        "workflow",
        "envelope",
        "new",
        "--unit",
        unit,
        "--kind",
        "feedback",
        "--stage",
        "collect-feedback",
        "--summary",
        "Checked fixture feedback.",
        "--check",
        "swept=PASS",
    )


def _verify(root: Path, base: str) -> None:
    for command in (("sync", "--check"), ("rules", "check", "--ci", "--base", base)):
        result = _devkit(*command, "-w", str(root))
        assert result.returncode == 0, result.stdout + result.stderr


def _complete(root: Path, unit: str, policy: str) -> None:
    # Stand in for the developer and reviewer. Let the installed workflow evaluate their records.
    def stage() -> str:
        return json.loads(_cli(root, "workflow", "next", "--unit", unit, "--format", "json"))["stage"]["id"]

    assert stage() == "specify"
    for name in ("spec.md", "plan.md", "tasks.md"):
        path = root / unit / name
        path.write_text(path.read_text().replace(SKELETON_MARKER, "").replace("- [ ]", "- [x]"))
    write(root, "src/app.py", "VALUE = 2\n")
    _cli(root, "rules", "fix", f"{unit}/spec.md")
    head = _commit(root, "Implement API")
    assert stage() == "review-refine"
    _cli(
        root,
        "workflow",
        "envelope",
        "review",
        "--unit",
        unit,
        "--stage",
        "review-refine",
        "--summary",
        "Checked API.",
        "--head",
        head,
    )
    assert stage() == "living-spec-draft"
    write(
        root,
        f"{unit}/reconcile.md",
        "---\nreconcile_id: REC-api\nstatus: resolved\ntargets: []\nformal_docs:\n"
        "  design: 'none: No design change in the sample.'\n"
        "  domain: 'none: No domain change in the sample.'\n"
        "  operations: 'none: No operations change in the sample.'\n---\n\nNo document impact.\n",
    )
    _cli(root, "rules", "fix", f"{unit}/spec.md")
    _cli(
        root,
        "workflow",
        "envelope",
        "new",
        "--unit",
        unit,
        "--kind",
        "reconcile-check",
        "--stage",
        "living-spec-draft",
        "--summary",
        "Checked sample impact.",
        "--head",
        head,
    )
    assert stage() == "collect-feedback"
    _feedback(root, unit)
    assert stage() == "final-change-report"
    _cli(
        root,
        "workflow",
        "envelope",
        "new",
        "--unit",
        unit,
        "--kind",
        "final-report",
        "--stage",
        "final-change-report",
        "--summary",
        "Fixture verified.",
        "--check",
        "tests=PASS",
        "--check",
        "build=PASS",
        "--check",
        "lint=PASS",
    )
    assert stage() == ("integration-approval" if policy == "ask" else "integrate")
    _commit(root, "Record fixture checks and completion")


def _plan(root: Path, tmp_path: Path, context: tuple[str, str]) -> Path:
    plan = _start_worktree(root, "plan-api", tmp_path / "planning")
    _json(plan, "spec", "proposal", "new", "api", "--summary", "Add an API.", *context)
    _feedback(plan, PROP)
    anchor = plan / PROP / "proposal.md"
    anchor.write_text(anchor.read_text().replace("status: draft", "status: reviewing"))
    _commit(plan, "Submit the direction for acceptance")
    return plan


@pytest.mark.parametrize(
    ("default", "policy"),
    [
        pytest.param("adaptive-dev", "ask", id="adaptive-dev-ask"),
        pytest.param("sdd", "ask", id="sdd-ask"),
        pytest.param("sdd", "auto", id="sdd-auto"),
    ],
)
def test_identified_proposal_through_verified_landing(
    tmp_path: Path, committed_synced_template: Path, default: str, policy: str
):
    root = _copy_repo(committed_synced_template, tmp_path)
    base = _project(root, default, policy)
    task = _intake(root, "api7", explicit=True)
    context = _context(task)
    authority = "policy" if policy == "auto" else "host-conversation"
    actor = "policy" if policy == "auto" else "user"
    _plan(root, tmp_path, context)
    assert _intake(root, "parallel")["approach"] == default
    acceptance = _json(
        root,
        "spec",
        "proposal",
        "accept-plan",
        "api",
        "--by",
        actor,
        "--mode",
        "accept_and_handoff",
        "--effort",
        "medium",
        *context,
    )
    assert acceptance["acceptance_authority"] == actor and acceptance["verification"] == "pending"
    assert acceptance["handoff_status"] == "not_started" and not git(root, "branch", "--list", "dev-api")
    continuation = acceptance["continuation"]
    assert continuation["authority"] == authority and continuation["handoff_authorized"]
    assert continuation["landed_sha"] == git(root, "rev-parse", "HEAD")
    _verify(root, base)

    if default == "sdd" and policy == "auto":
        # An independent project decision between acceptance and the fresh handoff.
        path = root / CONFIG
        path.write_text(path.read_text().replace('approach = "sdd"', 'approach = "adaptive-dev"'))
        _commit(root, "Switch the default for subsequent requests")
        default = "adaptive-dev"
    settings = (root / CONFIG).read_bytes()
    verified = _json(root, "spec", "policy", *context)
    assert verified["task"] == task and verified["development"]["approach"] == default
    command = continuation["command"]
    assert command in acceptance["next_action"]
    tokens = shlex.split(command)
    assert tokens[:3] == ["uv", "run", "devkit"]
    assert json.loads(tokens[tokens.index("--task-context") + 1]) == json.loads(context[1])
    hook = write(
        root,
        ".git/hooks/pre-commit",
        f"#!/bin/sh\nexec {shlex.quote(sys.executable)} -m devkit_dist gate run pre-commit\n",
    )
    hook.chmod(0o755)
    # Execute the emitted arguments with the installed interpreter, including the shell-quoted continuation.
    result = _json(root, *tokens[3:])
    assert result["authority"] == authority and result["status"] == "handed_off"
    unit = result["handoff"]["dir"]
    dev = Path(result["worktree"]["path"])
    assert _json(dev, "spec", "policy", *context)["task"] == task
    _verify(dev, base)
    _complete(dev, unit, policy)
    _verify(dev, base)

    prepared = _json(root, "integration", "prepare", "dev-api")["request"]
    assert prepared["approval"]["policy"] == policy
    approval = ["--expected-digest", prepared["digest"]] if policy == "ask" else []
    landed = _json(root, "integration", "integrate", "dev-api", *approval)
    assert landed["authority"] == authority and landed["status"] == "completed"
    assert landed["landed_sha"] == git(root, "rev-parse", "HEAD")
    assert _json(root, "spec", "policy", *context)["task"] == task
    _verify(root, base)
    assert "status: completed" in (root / unit / "spec.md").read_text()
    assert (root / CONFIG).read_bytes() == settings
    assert git(root, "diff", base, "--", ".devkit/installation.json", "notes") == ""
    assert _intake(root, "next")["approach"] == default


@pytest.mark.parametrize(
    ("workflow", "operation", "error"),
    [
        ("sdd-spec-feature", ("new", "api"), "SPEC_WORKFLOW_INVALID"),
        ("sdd-proposal", ("proposal", "new", "api"), "SPEC_PROPOSAL_WORKFLOW_INVALID"),
    ],
)
def test_identified_entry_requires_its_workflow(
    tmp_path: Path, committed_synced_template: Path, workflow: str, operation: tuple[str, ...], error: str
):
    root = shutil.copytree(
        committed_synced_template,
        tmp_path / "missing",
        symlinks=True,
        ignore=shutil.ignore_patterns(f"{workflow}.md"),
    )
    _project(root, "adaptive-dev")
    if workflow == "sdd-spec-feature":
        git(root, "switch", "-qc", "dev-api")
    evidence = _context(_intake(root, "api7", explicit=True))
    refs = git(root, "show-ref")
    index = git(root, "write-tree")
    failure = _json(root, "spec", *operation, *evidence, code=2)["error"]
    assert failure["code"] == error and workflow in failure["advisory"]["fix"]
    assert git(root, "show-ref") == refs and git(root, "write-tree") == index
    assert git(root, "status", "--porcelain") == ""
    assert not (root / "specs").exists() and not (root / PROP).exists()


def test_direct_acceptance_and_plain_handoff(tmp_path: Path, committed_synced_template: Path):
    root = _copy_repo(committed_synced_template, tmp_path)
    _project(root, "adaptive-dev")
    context = _context(_intake(root, "api7", explicit=True))
    proposal = ("spec", "proposal")
    _json(root, *proposal, "new", "api", "--summary", "Add an API.", *context)
    _json(root, *proposal, "new", "api", "--with-target-docs", *context)
    assert (root / PROP / "target-docs.md").is_file()
    _feedback(root, PROP)
    command = (*proposal, "accept", "api", "--by", "user", "--direct", "--note", "Settled direction.", *context)
    checked = _json(root, *command, "--check")
    assert checked["eligible"] and checked["status"] == "draft" and checked["decision"] is None
    accepted = _json(root, *command)
    assert accepted["status"] == "accepted" and (root / accepted["decision"]).is_file()
    head = _commit(root, "Accept API direction")
    dev = _start_worktree(root, "dev-api", tmp_path / "plain")
    result = _json(dev, *proposal, "handoff", "api", *context)
    assert (dev / result["dir"] / "spec.md").is_file()
    assert git(dev, "rev-parse", "HEAD") == head
    git(dev, "add", "-A")
    assert _devkit("rules", "check", "--staged", "-w", str(dev)).returncode == 0


@pytest.mark.parametrize("stale", [False, True])
def test_fresh_handoff_from_text_requires_an_unchanged_direction(
    tmp_path: Path, committed_synced_template: Path, stale: bool
):
    root = _copy_repo(committed_synced_template, tmp_path)
    base = _project(root, "adaptive-dev")
    task = _intake(root, "api7", explicit=True)
    # Two independently retained copies agree and both must survive shell quoting.
    context = _context(task)
    plan = _plan(root, tmp_path, context)
    evidence = json.loads(context[1]) | {"evidence": [task, task]}
    command = (
        "spec",
        "proposal",
        "accept-plan",
        "api",
        "--by",
        "user",
        "--mode",
        "accept_and_handoff",
        "--effort",
        "medium",
        "--task-context",
        json.dumps(evidence, indent=2),
    )
    if stale:
        write(root, f"{PROP}/note.txt", "A competing change to the proposal.\n")
        _commit(root, "Modify the proposal after review")
        refs = git(root, "show-ref")
        worktrees = git(root, "worktree", "list", "--porcelain")
        index = git(plan, "write-tree")
        failure = _json(root, *command, code=2)["error"]
        assert failure["code"] == "SPEC_PROPOSAL_APPROVAL_NOT_READY"
        assert git(root, "show-ref") == refs and git(plan, "write-tree") == index
        assert git(root, "worktree", "list", "--porcelain") == worktrees
        assert git(plan, "status", "--porcelain") == ""
        assert not list((plan / PROP / "decisions").glob("*plan-accept*"))
        return

    result = _devkit(*command, "-w", str(root))
    assert result.returncode == 0, result.stdout + result.stderr
    [line] = [line for line in result.stdout.splitlines() if line.startswith("[NEXT_ACTION: ")]
    action = json.loads(line.removeprefix("[NEXT_ACTION: ").removesuffix("]"))
    [command_text] = [part for part in action.split("`") if part.startswith("uv run devkit spec proposal handoff")]
    tokens = shlex.split(command_text)
    assert json.loads(tokens[tokens.index("--task-context") + 1]) == evidence
    _verify(root, base)
    assert _json(root, "spec", "policy", *command[-2:])["task"] == task
    assert _json(root, *tokens[3:])["status"] == "handed_off"
