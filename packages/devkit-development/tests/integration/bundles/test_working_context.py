"""Check the recovery route shipped to a Host or delegate, including the no-notes handoff."""

import json
import re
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
def test_context_loss_routes_to_a_current_brief_before_work() -> None:
    assert_rule(raw("AGENTS.md"), "after context loss", "before acting", "current brief", "context refresh", DEPLOYED)
    assert_rule(raw("AGENTS.md"), "long task", "first delegation", "optional notes", DEPLOYED)
    for path in (PAYLOAD, DELEGATION):
        assert_rule(
            raw(path), "optional notes", DEPLOYED, "confirm or reissue", "context refresh --confirm", "read scope"
        )
        assert_rule(
            raw(path), "distinct thread", "context refresh` without input", "request", "handoff", "before acting"
        )
    for path in ("AGENTS.md", GUIDE, PAYLOAD, DELEGATION):
        assert_rule(raw(path), "without a hook or remembered assignment", "uv run devkit context refresh")
    assert_rule(raw(GUIDE), "native child", "unsupported host", "without a read grant", "skip notes", "assigns no work")
    assert_rule(raw(PAYLOAD), "moonshot-designer", "without a reminder, note or receipt")
    assert_rule(raw(DELEGATION), "brief alone", "reader without access")
    guide = raw(GUIDE)
    assert_rule(guide, "context refresh", "before reconstructing the task", "original evidence")
    assert_rule(guide, "live request", "hold the work")
    assert_rule(guide, "shared: true", "generation", "revision", "binding Host")
    assert_rule(guide, "source assignment and version", "parent checkpoint", "Reread the destination")
    assert_rule(guide, "original task", "approach and origin", "never restart intake")
    assert_rule(guide, "optional", "no task", "no workflow record or approval")
    assert_rule(guide, "shared or uncertain", "skip both reads")
    assert_rule(guide, "silent reuse", "CODEX_THREAD_ID", "briefs alone")
    assert_rule(guide, "truncated", "--detail --offset N", "--evidence", "no write target")
    assert_rule(guide, "five matches", "--offset N")
    assert_rule(guide, "request", "existing handoff", "independent source")
    assert_rule(guide, "continuation", "every attributable task", "actual state")
    assert_rule(guide, "SDD", "session or handoff", "Unit", "spec policy --task-context JSON")
    assert_rule(guide, "Adaptive", "In flight", ".devkit/adaptive-dev.md", "published owner", "config task-approach")


@pytest.mark.contract("CAP-HARN-agent-guidance#working-context-discovery")
def test_confirm_example_needs_independent_evidence_but_no_saved_receipt() -> None:
    guide = raw(GUIDE)
    assert_rule(guide, "context refresh", "without input", "CONTEXT_UNVERIFIED", "no private data")
    assert_rule(guide, "CODEX_THREAD_ID", "distinct caller", "current Host confirmation", "thread alone")
    assert_rule(guide, "CONTEXT_UNAVAILABLE", "verified brief alone")
    assert "uv run devkit context refresh --confirm --format json" in guide
    example = json.loads(guide.split("```json\n", 1)[1].split("```", 1)[0])
    assert set(example) == {
        "task_context",
        "project",
        "worktree",
        "request",
        "assignment",
        "caller",
        "role",
        "scope",
        "confirmed",
    }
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
    assert_rule(guide, "brief first", "distinct caller", "batch forbids writes", "comparison passes")
    assert_rule(guide, "permitted writer", "reader never checkpoints", "context checkpoint", "generation", "revision")
    assert_rule(guide, "latest user instruction", "returned report", "hold", "each affected agent")
    assert_rule(guide, "Host's `outstanding`", "same update")
    assert_rule(guide, "pending", "outstanding", "null", "carry it forward", "ARGUMENT_INVALID")
    assert_rule(guide, "completion_status=reconfirm", "original source")
    assert_rule(guide, "direction_source=host", "next_action", "ARGUMENT_INVALID")
    (host,) = re.findall(r"`(\{[^\n]+})`", guide)
    directive = json.loads(host)
    assert set(directive) == {"instruction", "rationale", "completion", "next_action"}
    assert "permission withdrawn" in directive["rationale"].lower() and "changed files" in directive["next_action"]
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
    assert set(change) == {"instruction", "rationale", "next_action"}
    assert "index" in change["instruction"] and "unstaged diff" in change["next_action"]

    proof = json.loads(guide.split("```json\n", 1)[1].split("```", 1)[0])
    del proof["confirmed"]
    assert proof["role"] == "writer"
    proof.update(project=str(repo / ".git"), worktree=str(repo))
    monkeypatch.setenv("CODEX_THREAD_ID", "host-thread")
    notes = WorkingContext()
    bind = dict(**proof, host="host-thread", authorized=True, name="Parser", completion="Staged", brief="Stage")
    receipt = notes.execute(repo, "bind", json.dumps(bind).encode())
    monkeypatch.setenv("CODEX_THREAD_ID", proof["caller"])
    checkpoint["generation"] = receipt["generation"]
    monkeypatch.chdir(repo)
    result = CliRunner().invoke(devkit_cli, ["context", "checkpoint", "--format", "json"], input=json.dumps(checkpoint))
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["revision"] == 1
    reminder = notes.execute(repo, "refresh", b"")
    assert reminder["next_action"] == change["next_action"]
    assert reminder["brief"] == change["instruction"]
    assert reminder["completion_status"] == "reconfirm" and "completion" not in reminder


@pytest.mark.contract("CAP-HARN-agent-guidance#interrupted-recovery")
def test_effects_and_ownership_are_checked_before_retry_or_takeover() -> None:
    guide = raw(GUIDE)
    assert_rule(guide, "published owner", "Git history", "index", "dirty and untracked", "workflow records", "receipts")
    assert_rule(guide, "uncertain effects", "hold unsafe retries", "unmerged file")
    assert_rule(guide, "previous caller has stopped", "ownership and authorization", "stop that change")
    assert_rule(
        guide, "bind --replace --preview", "retire --preview", "previous_caller", "stopped", "generation", "revision"
    )
    assert_rule(guide, "observed pair", "CONTEXT_STALE", "repeat the checks and preview")


@pytest.mark.contract("CAP-HARN-agent-guidance#durable-handoff")
def test_handoff_survives_a_checkout_without_notes() -> None:
    guide = raw(GUIDE)
    cleanup = guide.split("## Before worktree removal", 1)[1].split("\n## ", 1)[0]
    assert_rule(cleanup, "task evidence is active", "applicable conclusions", "reread", "before retirement")
    assert_rule(cleanup, "authorized Host", "retire", "original checkout", "hold cleanup")
    assert_rule(cleanup, "fresh clone", "authorized handoff", "live evidence")
    assert_rule(cleanup, "removed checkout", "malformed store", "never recreate")
    assert_rule(cleanup, "authorization", "offline", "private backup", "sharing holds", "quarantine", "unrelated")
    assert_rule(
        guide, "original task", "source revision", "ownership", "source links", "next authorized", "run and verify"
    )
    assert_rule(guide, "SDD Unit", "proposal or spec", "SDD session", "without creating a Unit")
    assert_rule(guide, "verify the destination", "before", "retires", "hold dependent actions")
    assert_rule(
        guide,
        ".devkit/adaptive-dev.md",
        "pause",
        "handoff",
        "failure with unfinished work",
        "landing that changes what a later session needs",
        "may delegate",
        "one writer",
        "reread",
        "preserve unrelated",
        "discretion",
    )
    assert_rule(
        guide,
        "one pointer",
        "In flight",
        "current context and Git",
        ".devkit/transient/adaptive/",
        "never checkpoint or commit",
        "no command reads",
        "only the user removes",
    )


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
    assert expected.constitution and "context refresh" in expected.constitution
    assert "without a hook or remembered assignment" in expected.constitution
    assert "read scope allows optional notes" in expected.constitution
    directory = repo / ".git/devkit-context"
    monkeypatch.setenv("CODEX_THREAD_ID", "host-thread")
    notes = WorkingContext()
    proof = dict(
        task_context=continuation,
        project=str(repo / ".git"),
        worktree=str(repo),
        request="reload",
        assignment="host",
        role="host",
        scope="review",
        caller="host-thread",
    )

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
    bind = dict(**proof, host="host-thread", authorized=True, name="Review", completion="Verified", brief="Check")
    notes.execute(repo, "bind", json.dumps(bind).encode())
    (record,) = directory.glob("*.json")
    saved = record.read_bytes()
    other = "adaptive-dev" if default == "sdd" else "sdd"
    config.write_text(original + f'\n[development]\napproach = "{other}"\n')
    before[config.relative_to(repo)] = config.read_bytes()
    confirmed = json.dumps(dict(**proof, confirmed=True)).encode()
    reminder = notes.execute(repo, "refresh", b"")
    assert reminder["brief"] == "Check" and task.items() <= reminder.items()
    assert notes.execute(repo, "refresh", confirmed, confirm=True)["brief"] == "Check"
    check_reload()
    assert record.read_bytes() == saved
    stop: dict[str, object] = {
        key: proof[key] for key in ("task_context", "project", "worktree", "request", "assignment")
    }
    stop.update(host="host-thread", authorized=True, previous_caller="host-thread", stopped=True)
    pair = notes.execute(repo, "retire", json.dumps(stop).encode(), preview=True)
    assert notes.execute(repo, "retire", json.dumps(stop | pair).encode()) == {"retired": True}
    check_reload()
    assert not list(directory.glob("*.json"))


def test_correction_route_does_not_depend_on_notes_or_compaction() -> None:
    for path in ("AGENTS.md", PAYLOAD, DELEGATION):
        assert_rule(raw(path), "Recheck affected work", DEPLOYED, "even without notes")
    guide = raw(GUIDE)
    assert_rule(guide, "next opportunity", "active briefs", "task-wide", "continue independent")
    assert_rule(
        guide,
        "affected delegate",
        "reason",
        "next check",
        "uncertain scope or delivery",
        "hold affected",
        "interrupted",
    )
    assert_rule(guide, "delegate", "before the next affected action", "current brief", "edits and external effects")
    assert_rule(
        guide,
        "any result",
        "latest instruction",
        "late messages",
        "recorded returns",
        "after a successful refresh",
        "source, scope, assumptions",
    )
    assert_rule(
        guide,
        "premise changes",
        "downstream actions",
        "before presenting",
        "closed investigation",
        "publication permission",
        "local test result",
    )
    assert_rule(guide, "Adaptive", "choose how", "original permissions")
    assert_rule(guide, "binding Host", "live reader or writer", "read-only batch free of writes")
    assert_rule(guide, "context correct --preview", "child", "scope", "generation", "revision")
    assert_rule(guide, "context correct", "complete", "still applicable constraints", "CONTEXT_STALE")
    assert_rule(guide, "direction_source=host", "independently", "newer checkpoint")
    assert_rule(guide, "unchanged access", "brief and completion", "matching both")
