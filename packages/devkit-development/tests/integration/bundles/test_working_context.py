"""Check optional Host notes and independent delegation in an installed project."""

import json
from dataclasses import asdict
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli
from devkit_dist.features.distribution.usecases.context import GetContext
from devkit_dist.features.host import DispatchHostHook, InspectHost
from devkit_dist.features.project.usecases.task_approach import ResolveTaskApproach
from devkit_dist.features.project.usecases.working_context import WorkingContext
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw
from spec_support.delivery import _cli, _copy_repo

GUIDE = "context/working-context.md"
DEPLOYED = f".devkit/managed/development/{GUIDE}"
PAYLOAD = "skills/spec-delegate/references/payload.md"
DELEGATION = "skills/adaptive-dev/references/delegation.md"


@pytest.mark.contract("CAP-HARN-agent-guidance#working-context-discovery")
def test_context_loss_routes_only_the_host_to_notes(synced_template: Path) -> None:
    guidance = GetContext().execute(synced_template, "development").constitution
    assert guidance
    assert_rule(guidance, "as Host", "optional long-task notes", DEPLOYED, "context refresh", "read access")
    assert_rule(guidance, "as Host", "distinct thread", "without input", "verify original evidence")
    assert_rule(guidance, "as a delegate", "confirm or reissue", "brief before acting")
    for host in (".agents", ".claude"):
        for path in (PAYLOAD, DELEGATION):
            brief = (synced_template / host / path).read_text()
            assert_rule(brief, "confirm or reissue", "current brief", "corrections", "late results")
            assert GUIDE not in brief and "context refresh" not in brief and "optional notes" not in brief
    guide = (synced_template / DEPLOYED).read_text()
    assert_rule(guidance, "as Host", "Recover", DEPLOYED)
    recover = guide.split("## Recover\n", 1)[1].split("\n## ", 1)[0]
    assert_rule(
        recover, "context refresh", "before reconstructing the task", "CONTEXT_UNVERIFIED", "CONTEXT_UNAVAILABLE"
    )
    assert_rule(recover, "Without a note", "skip", "Do not guess", "--confirm")
    assert_rule(recover, "no authority", "permission to retry", "secrets")
    assert_rule(recover, "interrupted work", "hold unsafe retries")
    assert_rule(recover, "For writes", "Save a decision", "verified direct read", "Exceptions")
    assert "```" not in recover
    assert_rule(guide, "lock is missing", "discovery and updates fail", "preview", "unsafe existing lock")
    assert_rule(guide, "pending", "outstanding", "nonblank string", "null", "array", "evidence")
    assert_rule(guide, "CODEX_THREAD_ID", "shared or uncertain", "skip lookup", "silent reuse")
    assert_rule(guide, "shared: true", "stop reads and checkpoints")
    assert "context correct" not in guide and "bind --replace" not in guide
    assert_rule(guide, "truncated", "--detail --offset N", "--evidence", "no write target")
    assert_rule(guide, "five matches", "--offset N")
    assert_rule(guide, "request", "handoff", "live request", "approach and origin", "never restart intake")
    assert_rule(guide, "continuation", "every attributable task", "actual state")
    assert_rule(guide, "SDD", "session or handoff", "Unit", "spec policy --task-context JSON")
    assert_rule(guide, "Adaptive", "In flight", ".devkit/adaptive-dev.md", "published owner", "config task-approach")


@pytest.mark.contract("CAP-HARN-agent-guidance#working-context-discovery")
def test_first_example_binds_from_independent_evidence(synced_template, tmp_path, monkeypatch) -> None:
    repo = _copy_repo(synced_template, tmp_path).resolve()
    guide = (repo / DEPLOYED).read_text()
    assert_rule(guide, "original task", "conversation or authorized handoff", "same `request`", "every note")
    assert_rule(guide, "temporary worktree", "--workspace-root", "bind", "refresh", "checkpoint", "retire")
    assert_rule(guide, "progress_hint", "--detail")
    assert_rule(guide, "changes", "progress", "next_action", "revision")
    assert_rule(guide, "repository move", "absolute", "do not reattach", "verified handoff")
    assert_rule(guide, "context refresh --confirm --format json", "version 1", "common fields")
    block = guide.split("```sh\n", 1)[1].split("\nJSON\n", 1)[0]
    command, payload = block.split(" <<'JSON'\n")
    assert command == "uv run devkit context bind --format json"
    monkeypatch.chdir(repo)
    monkeypatch.setenv("CODEX_THREAD_ID", "host-thread")
    result = CliRunner().invoke(devkit_cli, command.split()[3:], input=payload)
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["revision"] == 0
    example = json.loads(payload)
    reminder = WorkingContext().execute(repo, "refresh", b"")
    assert reminder["name"] == example["assignment"]
    assert reminder["brief"] == example.pop("brief")
    assert reminder["completion"] == example.pop("completion")
    confirmed = WorkingContext().execute(repo, "refresh", json.dumps(example).encode(), confirm=True)
    assert confirmed == reminder
    assert set(example) == {"task_context", "request", "assignment", "confirmed"}
    assert example["confirmed"] is True
    continuation = example["task_context"]
    assert continuation == {
        "mode": "continue",
        "task_id": continuation["task_id"],
        "state": "active",
        "evidence": [{"task_id": continuation["task_id"], "approach": "sdd", "origin": "default"}],
    }


@pytest.mark.contract("CAP-HARN-agent-guidance#manual-progress")
def test_scoped_correction_replaces_the_obsolete_action_together(
    synced_template: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = _copy_repo(synced_template, tmp_path).resolve()
    guide = (repo / DEPLOYED).read_text()
    assert_rule(guide, "context bind", "name", "brief", "completion", "generation", "revision")
    assert_rule(guide, "checkpoint explicitly", "pending", "outstanding", "null", "notify affected delegates")
    assert_rule(guide, "completion_status=reconfirm", "original source", "CONTEXT_STALE")
    example = guide.split("uv run devkit context checkpoint --format json <<'JSON'\n", 1)[1].split("\nJSON\n", 1)[0]
    checkpoint = json.loads(example)
    assert set(checkpoint) == {
        "task_context",
        "request",
        "assignment",
        "confirmed",
        "generation",
        "revision",
        "changes",
    }
    change = checkpoint["changes"]
    assert set(change) == {"instruction", "rationale", "next_action", "outstanding"}
    assert "index" in change["instruction"] and "unstaged diff" in change["next_action"]

    assert_rule(guide, "full `instruction`", "`rationale`", "still-active constraints", "recheck", "next_action")
    assert_rule(guide, "restate every open question", "pending", "neither merges instructions nor sends")
    bind = json.loads(guide.split("<<'JSON'\n", 1)[1].split("\nJSON\n", 1)[0])
    proof = {key: value for key, value in bind.items() if key not in ("brief", "completion")}
    assert "without pushing" in bind["brief"] and "without pushing" in change["instruction"]
    assert proof.items() <= checkpoint.items()
    monkeypatch.setenv("CODEX_THREAD_ID", "host-thread")
    notes = WorkingContext()
    receipt = notes.execute(repo, "bind", json.dumps(bind).encode())
    second = notes.execute(repo, "bind", json.dumps(bind | {"assignment": "second"}).encode())
    checkpoint["generation"] = receipt["generation"]
    monkeypatch.chdir(repo)
    result = CliRunner().invoke(devkit_cli, ["context", "checkpoint", "--format", "json"], input=json.dumps(checkpoint))
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["revision"] == 1
    reminder = notes.execute(repo, "refresh", b"", name=bind["assignment"])
    assert reminder["next_action"] == change["next_action"]
    assert reminder["instruction"] == change["instruction"] and "brief" not in reminder
    assert reminder["completion_status"] == "reconfirm" and "completion" not in reminder
    assert reminder["outstanding"] == change["outstanding"]
    confirmed = notes.execute(repo, "refresh", json.dumps(proof).encode(), confirm=True)
    assert confirmed["generation"] == receipt["generation"] and confirmed["revision"] == 1

    # A task-wide change needs a distinct checkpoint even when the two briefs match.
    assert notes.execute(repo, "refresh", b"", name="second")["brief"] == bind["brief"]
    notes.execute(repo, "checkpoint", json.dumps(checkpoint | second).encode())
    rows = notes.execute(repo, "refresh", b"")["contexts"]
    assert isinstance(rows, list)
    assert [row["instruction"] for row in rows] == [change["instruction"]] * 2


@pytest.mark.contract("CAP-HARN-agent-guidance#interrupted-recovery")
def test_effects_and_ownership_are_checked_before_retry() -> None:
    assert_rule(raw("AGENTS.md"), "as Host", "interrupted work", DEPLOYED)
    guide = raw(GUIDE)
    assert_rule(guide, "original task", "live ownership", "Git history", "index", "dirty and untracked")
    assert_rule(guide, "actual contents", "workflow records", "effect receipts", "hold unsafe retries")


@pytest.mark.contract("CAP-HARN-agent-guidance#durable-handoff")
def test_handoff_survives_a_checkout_without_notes() -> None:
    assert_rule(raw("AGENTS.md"), "decisions", "sources", "open checks", "ordinary handoff")
    guide = raw(GUIDE)
    assert_rule(guide, "ordinary handoff", "no authority", "ownership", "approval", "permission to retry")
    assert_rule(guide, "authorized handoff", "source revision", "ownership", "source links", "next authorized action")
    assert_rule(guide, "SDD Unit", "existing records", "SDD session", "without creating a Unit")
    assert_rule(guide, "Adaptive", "references/current-context.md", "pause", "handoff", "unfinished failure", "landing")
    assert_rule(guide, "batch sequence notes", "Host's ignored scratchpad", "references/batch-sequence.md")
    assert_rule(guide, "missing checkout", "unsafe store", "verified handoff", "never recreate")


@pytest.mark.parametrize("default", ["sdd", "adaptive-dev"])
@pytest.mark.parametrize(
    "approach,workspace", [("sdd", True), ("sdd", False), ("adaptive-dev", True), ("adaptive-dev", False)]
)
@pytest.mark.contract("CAP-DIST-working-context#optional-notes")
def test_reload_keeps_the_active_task_and_workflow(
    synced_template: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, default: str, approach: str, workspace: bool
) -> None:
    repo = _copy_repo(synced_template, tmp_path).resolve()
    config = repo / ".devkit/config.toml"
    if workspace:
        _cli(repo, "add", "development:all")
        assert not InspectHost().execute(repo).hooks
        _cli(repo, "add", "context-reminder")
        assert len(InspectHost().execute(repo).hooks) == 1
    original = config.read_text()
    config.write_text(original + f'\n[development]\napproach = "{default}"\n')
    resolver = ResolveTaskApproach()
    request = {"mode": "new", "task_id": "reload", "entry": "/spec" if approach == "sdd" else "/adaptive-dev"}
    task = asdict(resolver.execute(repo, request).task)
    continuation = {"mode": "continue", "task_id": "reload", "state": "active", "evidence": [task]}
    unit = repo / "specs/2026-12/20261231-reload"
    if workspace and approach == "sdd":
        _cli(repo, "workflow", "new", "reload", "--workflow", "sdd-spec-feature", "--date", "2026-12-31")
        assert (unit / "spec.md").is_file()
    elif workspace:
        unit.mkdir(parents=True)
        (unit / "spec.md").write_text(
            "---\nid: SPEC-reload\ntitle: Reload\nstatus: paused\napproach: adaptive-dev\n---\n"
        )

    def evidence():
        return {
            path.relative_to(repo): path.read_bytes()
            for folder in (repo / "specs", repo / ".devkit")
            for path in folder.rglob("*")
            if path.is_file() and "transient" not in path.relative_to(repo).parts
        }

    before = evidence()
    expected = GetContext().execute(repo, "development")
    assert expected.constitution
    assert_rule(expected.constitution, "as Host", "without a hook or remembered task ID", "verify original evidence")
    directory = repo / ".git/devkit-context"
    monkeypatch.setenv("CODEX_THREAD_ID", "host-thread")
    notes = WorkingContext()
    proof = dict(task_context=continuation, request="reload", assignment="host", confirmed=True)

    def check_reload():
        if workspace:
            payload = {"hook_event_name": "SessionStart", "source": "compact", "session_id": "private-session"}
            response = DispatchHostHook().execute(repo, "codex", "context-reminder:refresh", payload)
            assert "context refresh" in response["hookSpecificOutput"]["additionalContext"]
            assert "private-session" not in str(response)
        for _ in range(2):
            assert GetContext().execute(repo, "development") == expected
            assert asdict(resolver.execute(repo, continuation).task) == task
        assert evidence() == before

    check_reload()
    assert not directory.exists()
    bind = dict(**proof, name="Review", completion="Verified", brief="Check")
    receipt = notes.execute(repo, "bind", json.dumps(bind).encode())
    (record,) = directory.glob("*.json")
    saved = record.read_bytes()
    other = "adaptive-dev" if default == "sdd" else "sdd"
    config.write_text(original + f'\n[development]\napproach = "{other}"\n')
    before[config.relative_to(repo)] = config.read_bytes()
    confirmed = json.dumps(proof).encode()
    reminder = notes.execute(repo, "refresh", b"")
    assert reminder["brief"] == "Check" and task.items() <= reminder.items()
    assert notes.execute(repo, "refresh", confirmed, confirm=True)["brief"] == "Check"
    check_reload()
    assert record.read_bytes() == saved
    stop = dict(**proof, stopped=True)
    pair = notes.execute(repo, "retire", json.dumps(stop).encode(), preview=True)
    assert pair == {key: receipt[key] for key in ("generation", "revision")}
    assert notes.execute(repo, "retire", json.dumps(stop | receipt).encode()) == {"retired": True}
    check_reload()
    assert not list(directory.glob("*.json"))


@pytest.mark.contract("CAP-HARN-agent-guidance#retained-conclusions")
def test_correction_route_does_not_depend_on_notes_or_compaction(synced_template: Path) -> None:
    guidance = GetContext().execute(synced_template, "development").constitution
    assert guidance
    assert_rule(guidance, "premise changes", "closed work", "uncertain", "before reuse or handoff", "rechecked")
    assert_rule(guidance, "dependent conclusions", "independently valid evidence")
    assert_rule(guidance, "notify affected delegates", "any result", "late", "scope", "assumptions", "evidence")
    assert_rule(guidance, "delegate", "before the next affected action", "current brief", "edits and external effects")
    guide = raw(GUIDE)
    assert_rule(guide, "next opportunity", "active briefs", "task-wide", "continue independent")
    assert_rule(guide, "task-wide correction", "each affected note separately", "verified assignment and version")
    assert_rule(guide, "No change propagates", "uncovered work", "handoff", "stale")
    assert_rule(guide, "affected delegate", "reason", "next check", "scope or delivery", "hold affected", "handoff")
    assert_rule(guide, "any result", "latest instruction", "late messages", "recorded returns", "scope, assumptions")
    assert_rule(guide, "premise changes", "uncertain", "before reuse or handoff", "independently valid evidence")
