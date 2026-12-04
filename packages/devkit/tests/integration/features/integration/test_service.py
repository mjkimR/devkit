from __future__ import annotations

import ast
from pathlib import Path

import devkit_agt.features.integration as integration
import devkit_agt.features.integration.services.providers as providers
import devkit_agt.features.worktree.services.merging as merging
import devkit_agt.features.worktree.usecases.lifecycle as lifecycle
import pytest
from devkit.advisory import AdvisoryError
from devkit_agt.features.integration import (
    AuthorityError,
    CleanupContractError,
    CleanupResult,
    CleanupTarget,
    IntegrationConfigError,
    IntegrationService,
)
from devkit_agt.features.worktree import PullRequestPolicyError, RemoveFailedError, StartBranch, locate, start
from devkit_core.base.errors import GitError
from testsupport.rules import git, init_repo, write

from .conftest import Entry


def integrate(service: IntegrationService):
    """One Host-approved CLI invocation: the digest pins the scope presented by prepare."""
    digest = service.prepare("dev-demo").request.digest
    return service.execute_cli("dev-demo", expected_digest=digest)


def test_host_approved_cli_integrates_and_cleans_without_network(repo, monkeypatch):
    base, worktree = repo
    git(base, "remote", "add", "origin", "unreachable://fixture")
    git(base, "config", "branch.main.remote", "origin")
    git(base, "config", "branch.main.merge", "refs/heads/main")
    tip = git(worktree, "rev-parse", "HEAD")
    called = []
    original = lifecycle.run_git

    def run(root, *args, **kw):
        called.append(args[0])
        return original(root, *args, **kw)

    target = git(base, "rev-parse", "HEAD")
    monkeypatch.setattr(lifecycle, "run_git", run)
    monkeypatch.setattr(merging, "run_git", run)
    result = integrate(IntegrationService(base))
    assert result.status == "completed" and result.authority == "host-conversation"
    assert result.steps["merge"] == result.steps["worktree_remove"] == result.steps["branch_delete"] == "completed"
    assert git(base, "rev-parse", "HEAD^1", "HEAD^2").split() == [target, tip] and not worktree.exists()
    assert git(base, "log", "-1", "--format=%s") == "chore(merge): integrate dev-demo into main"
    assert git(base, "rev-parse", "HEAD^{tree}") == git(base, "rev-parse", f"{tip}^{{tree}}")
    assert result.compact_dict()["build"] == {
        "confirmation_target": target,
        "build_target": target,
        "result": git(base, "rev-parse", "HEAD"),
    }
    assert result.compact_dict()["request"]["merge_method"] == "no-ff"
    assert "refs/heads/dev-demo" not in git(base, "show-ref")
    assert "merge" in called and not set(called) & {"fetch", "push", "ls-remote"}
    assert result.compact_dict()["request"]["network_operations"] == "excluded"
    assert result.compact_dict()["landed_sha"] == git(base, "rev-parse", "HEAD")


@pytest.mark.contract("CAP-INT-mcp-services#approval")
def test_ask_cli_without_the_presented_digest_has_no_authority(repo):
    base, worktree = repo
    before = git(base, "show-ref")
    with pytest.raises(AuthorityError):
        IntegrationService(base).execute_cli("dev-demo")
    assert git(base, "show-ref") == before and worktree.exists()
    assert not (base / ".git/devkit-integration.lock").exists()


@pytest.mark.parametrize("moved", ["source", "target", "policy", "cleanup"])
def test_changed_scope_invalidates_the_presented_digest(repo, moved):
    base, worktree = repo
    service = IntegrationService(base)
    digest = service.prepare("dev-demo").request.digest
    before = git(base, "rev-parse", "HEAD")
    if moved == "source":
        write(worktree, "changed.txt", "changed\n")
        git(worktree, "add", ".")
        git(worktree, "commit", "-qm", "change scope")
    elif moved == "target":  # rewritten: no longer a descendant of the presented target
        git(base, "commit", "--amend", "-qm", "rewritten target")
        before = git(base, "rev-parse", "HEAD")
    elif moved == "policy":
        write(base, ".devkit/config.toml", "[worktree]\ndelete_branch = false\n")
    else:
        git(base, "worktree", "move", str(worktree), str(worktree.with_name("moved")))
    with pytest.raises(AdvisoryError):
        service.execute_cli("dev-demo", expected_digest=digest)
    assert git(base, "rev-parse", "HEAD") == before


@pytest.mark.contract("CAP-INT-mcp-services#content-boundary")
def test_merge_does_not_discover_or_call_readiness(repo, ready_provider, monkeypatch):
    base, worktree = repo
    ready_provider.allowed = False
    original = providers.metadata.entry_points

    def entries(**kw):
        assert kw.get("group") != "devkit.integration.readiness"
        return original(**kw)

    monkeypatch.setattr(providers.metadata, "entry_points", entries)
    result = integrate(IntegrationService(base))
    assert result.status == "completed" and result.verification == "pending"
    assert ready_provider.calls == [] and not worktree.exists()


@pytest.mark.contract("CAP-DLV-delivery-workflows#branch-checks")
def test_generic_integration_parses_no_problem_question_or_stage_evidence_record(repo):
    base, worktree = repo
    unit = "specs/2026-01/20260101-demo"
    write(worktree, f"{unit}/spec.md", "---\nworkflow: sdd-spec-feature\nstatus: in-progress\n---\n# Demo\n")
    write(worktree, f"{unit}/envelopes/worker-01.yaml", "kind: worker\nstatus: problem\nproblem: unresolved scope\n")
    write(worktree, f"{unit}/envelopes/review-01.yaml", "kind: review\nverdict: pending\nevidence: [\n")
    write(worktree, f"{unit}/decisions/01-question.yaml", "kind: question\naction: pending\n")
    git(worktree, "add", ".")
    git(worktree, "commit", "-qm", "unresolved source records")
    tip = git(worktree, "rev-parse", "HEAD")
    # The Host holds such records before approval; the generic path neither reads nor blocks on them.
    result = integrate(IntegrationService(base))
    assert result.status == "completed" and git(base, "rev-parse", "HEAD^2") == tip


@pytest.mark.contract("CAP-DLV-delivery-workflows#branch-checks")
def test_generic_integration_imports_no_workflow_or_spec_record_reader():
    package = Path(integration.__file__).parent
    imported = set()
    for path in package.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
            elif isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
    forbidden = ("devkit_agt.features.workflow", "devkit_spec")
    assert not {name for name in imported if name.startswith(forbidden)}


@pytest.mark.parametrize("dirty", ["base", "source", "locked"])
def test_preflight_preserves_dirty_or_locked_worktrees(repo, dirty):
    base, worktree = repo
    if dirty == "locked":
        git(base, "worktree", "lock", str(worktree))
    else:
        write(base if dirty == "base" else worktree, "untracked.txt", "preserve\n")
    with pytest.raises(AdvisoryError):
        IntegrationService(base).prepare("dev-demo")
    assert worktree.exists()


def test_required_pr_blocks_local_execution(repo):
    base, _ = repo
    write(base, ".devkit/config.toml", '[worktree]\npull_request = "required"\n')
    git(base, "add", ".")
    git(base, "commit", "-qm", "require PR")
    with pytest.raises(PullRequestPolicyError):
        IntegrationService(base).prepare("dev-demo")


def test_delete_branch_false_is_preserved(repo):
    base, worktree = repo
    for root in (base, worktree):
        write(root, ".devkit/config.toml", "[worktree]\ndelete_branch = false\n")
        git(root, "add", ".")
        git(root, "commit", "-qm", "keep branch")
    git(worktree, "merge", "--no-edit", "main")
    result = integrate(IntegrationService(base))
    assert result.status == "completed" and result.steps["branch_delete"] == "skipped"
    assert result.steps["marker_clear"] == "completed" and not worktree.exists()
    assert git(base, "rev-parse", "dev-demo") == git(base, "rev-parse", "HEAD^2")


def test_merge_then_permission_failure_retries_cleanup_without_second_merge(repo, monkeypatch):
    base, worktree = repo
    original_remove, original_git = lifecycle._remove, lifecycle.run_git
    merged = []

    def run(root, *args, **kw):
        if args[0] == "merge":
            merged.append(args)
        return original_git(root, *args, **kw)

    def deny(_base, _path):
        raise RemoveFailedError(
            "permission denied",
            fix="Grant execution access to the approved path, inspect Git state and rerun the integration CLI after Host approval",
        )

    monkeypatch.setattr(merging, "run_git", run)
    monkeypatch.setattr(lifecycle, "_remove", deny)
    service = IntegrationService(base)
    result = integrate(service)
    assert result.status == "partial" and result.steps["merge"] == "completed" and worktree.exists()
    assert result.failing_operation == "worktree_remove" and result.errors[0].code == "WORKTREE_REMOVE_FAILED"
    monkeypatch.setattr(lifecycle, "_remove", original_remove)
    result = integrate(service)
    assert result.status == "completed" and result.steps["merge"] == "skipped"
    assert not worktree.exists() and len(merged) == 1


def test_unscoped_post_finish_extension_blocks_before_approval(repo, monkeypatch):
    base, _ = repo
    original = providers.metadata.entry_points
    monkeypatch.setattr(
        providers.metadata,
        "entry_points",
        lambda **kw: (
            [Entry("legacy", "legacy:cleanup", lambda *args: None)]
            if kw.get("group") == "devkit.post_finish"
            else original(**kw)
        ),
    )
    with pytest.raises(CleanupContractError):
        IntegrationService(base).prepare("dev-demo")


def test_scoped_cleanup_receives_exact_targets_and_reports_partial_after_git_is_finished(repo, monkeypatch):
    base, _ = repo

    class Cleanup:
        integration_local_only = True
        attempts = 0

        def integration_plan(self, _context):
            return (CleanupTarget("record", "task-1", "revision-1"),)

        def integration_validate(self, _context, targets):
            assert targets == self.integration_plan(_context)

        def integration_run(self, _context, result, targets):
            assert result.branch == "dev-demo" and targets[0].identity == "task-1"
            self.attempts += 1
            return CleanupResult(self.attempts > 1)

    cleanup = Cleanup()
    original = providers.metadata.entry_points
    monkeypatch.setattr(
        providers.metadata,
        "entry_points",
        lambda **kw: (
            [Entry("scoped", "scoped:cleanup", cleanup)] if kw.get("group") == "devkit.post_finish" else original(**kw)
        ),
    )
    service = IntegrationService(base)
    result = integrate(service)
    assert result.status == "partial" and result.steps["merge"] == "completed"
    assert result.cleanup_steps == {"scoped": "failed"} and cleanup.attempts == 1


@pytest.mark.contract("CAP-INT-mcp-services#integration-table")
def test_empty_integration_table_is_supported(repo):
    """AC-03: an empty [integration] table needs no setting (the fixture covers the absent table)."""
    base, worktree = repo
    for root in (base, worktree):
        write(root, ".devkit/config.toml", "[integration]\n")
        git(root, "add", ".")
        git(root, "commit", "-qm", "add an empty integration table")
    assert integrate(IntegrationService(base)).verification == "pending"


@pytest.mark.parametrize(
    ("config", "named"),
    [('[integration]\nunknown = "x"\nother = 1\n', "other, unknown"), ('integration = "x"\n', "[integration]")],
)
@pytest.mark.contract("CAP-INT-mcp-services#integration-table")
def test_unknown_integration_configuration_is_actionable(repo, config, named):
    """AC-02: [integration] accepts no keys; other keys and a non-table shape name what to remove."""
    base, _ = repo
    write(base, ".devkit/config.toml", config)
    with pytest.raises(IntegrationConfigError) as raised:
        IntegrationService(base).prepare("dev-demo")
    assert raised.value.code == "INTEGRATION_CONFIG_INVALID"
    assert f"Remove {named}" in (raised.value.fix or "") and "it accepts no keys" in (raised.value.fix or "")


@pytest.mark.parametrize("config", ['[integration]\nprovider = "spec"\n', '[integration]\nprovider = "x"\nother = 1\n'])
@pytest.mark.contract("CAP-INT-mcp-services#integration-table")
def test_retired_provider_key_is_refused_with_a_deletion_fix(repo, config):
    """AC-01: the retired provider key is refused before any Git effect, with a fix to delete it."""
    base, _ = repo
    write(base, ".devkit/config.toml", config)
    head = git(base, "rev-parse", "HEAD")
    with pytest.raises(IntegrationConfigError) as raised:
        IntegrationService(base).prepare("dev-demo")
    assert raised.value.code == "INTEGRATION_CONFIG_INVALID" and "provider" in str(raised.value)
    assert raised.value.fix == "Delete provider from [integration]; the readiness-provider selection is retired"
    assert git(base, "rev-parse", "HEAD") == head


@pytest.mark.parametrize("moved", [False, True], ids=["contains-base", "moved-base"])
@pytest.mark.parametrize("kind", ["no-worktree", "plan"])
def test_local_integration_lands_branch_only_and_plan_branches_without_network(
    tmp_path, ready_provider, monkeypatch, kind, moved
):
    """AC-04: the branches ``finish --merge`` landed (a ``start --no-worktree`` branch, a ``plan-<slug>`` worktree)
    land through ``integrate --route local`` under automatic authority, with no fetch, push or ls-remote."""
    base = init_repo(tmp_path / "repo")
    write(
        base,
        ".devkit/config.toml",
        '[workflow.approvals]\ndev-integration = "auto"\n',
    )
    write(base, ".gitignore", ".devkit/transient/\n")
    git(base, "add", ".")
    git(base, "commit", "-qm", "configure integration")
    git(base, "remote", "add", "origin", "unreachable://fixture")
    git(base, "config", "branch.main.remote", "origin")
    git(base, "config", "branch.main.merge", "refs/heads/main")
    if kind == "no-worktree":
        branch, checkout = "dev-solo", base
        StartBranch().execute(locate(base), branch)
    else:
        branch = "plan-solo"
        checkout = start(locate(base), branch).path
    write(checkout, "ready.txt", "ready\n")
    git(checkout, "add", ".")
    git(checkout, "commit", "-qm", "implement fixture")
    tip = git(checkout, "rev-parse", "HEAD")
    if kind == "no-worktree":
        git(base, "switch", "-q", "main")
    if moved:
        write(base, "other.txt", "other\n")
        git(base, "add", ".")
        git(base, "commit", "-qm", "move the base")
    called = []
    original = lifecycle.run_git

    def run(root, *args, **kw):
        called.append(args[0])
        return original(root, *args, **kw)

    monkeypatch.setattr(lifecycle, "run_git", run)
    monkeypatch.setattr(merging, "run_git", run)
    result = IntegrationService(base).execute_cli(branch)
    assert result.status == "completed" and result.authority == "policy"
    assert git(base, "merge-base", "--is-ancestor", tip, "HEAD") == ""
    assert f"refs/heads/{branch}" not in git(base, "show-ref")
    assert kind == "no-worktree" or not checkout.exists()
    assert not set(called) & {"fetch", "push", "ls-remote"}


def test_merge_permission_failure_has_correct_remedy_and_a_fresh_call_completes(repo, monkeypatch):
    base, worktree = repo
    original = merging.run_git

    def deny(root, *args, **kw):
        if args[0] == "merge":
            raise GitError("permission denied", returncode=128, stderr="cannot create index.lock: Permission denied")
        return original(root, *args, **kw)

    monkeypatch.setattr(merging, "run_git", deny)
    service = IntegrationService(base)
    result = integrate(service)
    assert result.status == "blocked" and result.errors[0].code == "WORKTREE_MERGE_FAILED"
    assert worktree.exists()
    monkeypatch.setattr(merging, "run_git", original)
    assert integrate(service).status == "completed"


def test_unknown_merge_outcome_is_inspected_and_not_merged_twice(repo, monkeypatch):
    base, _ = repo
    original = merging.run_git
    calls = []

    def ambiguous(root, *args, **kw):
        value = original(root, *args, **kw)
        if args[0] == "merge":
            calls.append(args)
            raise GitError("merge timed out after ref update")
        return value

    monkeypatch.setattr(merging, "run_git", ambiguous)
    service = IntegrationService(base)
    result = integrate(service)
    assert result.steps["merge"] == "unknown" and result.observed["target_sha"] == result.result_sha
    assert result.verification == "not_started" and result.landed_sha is None
    monkeypatch.setattr(merging, "run_git", original)
    retried = integrate(service)
    assert retried.status == "completed" and retried.steps["merge"] == "skipped" and len(calls) == 1


def test_server_runtime_inside_worktree_is_refused_even_with_symlinked_python(repo, monkeypatch):
    import sys

    from devkit_agt.features.integration import RuntimeLocationError

    base, worktree = repo
    monkeypatch.setattr(sys, "executable", str(worktree / ".venv/bin/python"))
    with pytest.raises(RuntimeLocationError):
        IntegrationService(base).prepare("dev-demo")


def test_confirmation_lists_scoped_cleanup_effects_without_internal_revisions(repo, monkeypatch):
    base, worktree = repo

    class Cleanup:
        integration_local_only = True

        def integration_plan(self, _context):
            return (CleanupTarget("record", "task-1", "internal-revision-1"),)

        def integration_validate(self, _context, targets):
            assert targets == self.integration_plan(_context)

        def integration_run(self, _context, _result, _targets):
            return CleanupResult(True)

    original = providers.metadata.entry_points
    monkeypatch.setattr(
        providers.metadata,
        "entry_points",
        lambda **kw: (
            [Entry("scoped", "scoped:cleanup", Cleanup())]
            if kw.get("group") == "devkit.post_finish"
            else original(**kw)
        ),
    )
    result = IntegrationService(base).prepare("dev-demo")
    assert worktree.exists()
    compact = result.compact_dict()
    assert compact["request"]["repository"] == str(base) and compact["request"]["worktree"]["path"] == str(worktree)
    assert compact["request"]["delete_branch"] is True and compact["request"]["network_operations"] == "excluded"
    assert compact["request"]["cleanup"] == [
        {"extension": "scoped", "targets": [{"kind": "record", "identity": "task-1"}]}
    ]
    assert result.request.cleanup[0].targets[0].revision == "internal-revision-1"
    assert compact["request"]["digest"] == result.request.digest


def test_cloud_execution_environment_blocks_the_cli_before_effects(repo):
    from devkit_dist.features.project.repositories.invocation import ExecutionBinding, McpInteractiveError
    from devkit_dist.features.project.usecases.invocation import invocation

    base, worktree = repo
    with (base / ".git/info/exclude").open("a") as stream:
        stream.write("\n.devkit/config.local.toml\n")
    local = worktree / ".devkit/config.local.toml"
    local.write_text('[execution]\nenvironment="cloud"\n')
    before = git(base, "show-ref")
    service = IntegrationService(base)
    with pytest.raises(McpInteractiveError), invocation(ExecutionBinding(worktree, base)):
        service.execute_cli("dev-demo", expected_digest="0" * 64)
    assert git(base, "show-ref") == before and worktree.exists()


def test_unknown_merge_outcome_is_a_partial_effect(repo, monkeypatch):
    """CAP-INT: a possibly-applied mutation is a partial effect, never "nothing happened"."""
    base, _ = repo
    original = merging.run_git

    def ambiguous(root, *args, **kw):
        value = original(root, *args, **kw)
        if args[0] == "merge":
            raise GitError("merge timed out after ref update")
        return value

    monkeypatch.setattr(merging, "run_git", ambiguous)
    result = integrate(IntegrationService(base))
    assert result.steps["merge"] == "unknown" and result.status == "partial"


def test_landed_commit_mismatch_after_fast_forward_is_partial(repo, monkeypatch):
    import devkit_agt.features.integration.usecases.service as service_module

    base, _ = repo
    original = service_module.fast_forward

    def amended(root, sha):
        original(root, sha)
        write(base, "hook.txt", "changed by a post-merge hook\n")
        git(base, "add", "hook.txt")
        git(base, "commit", "--amend", "-qm", "amended")

    monkeypatch.setattr(service_module, "fast_forward", amended)
    result = integrate(IntegrationService(base))
    assert result.errors and result.failing_operation == "merge"
    assert result.steps["merge"] == "unknown" and result.status == "partial"


def test_refused_fast_forward_discloses_no_seeded_artifacts(repo, monkeypatch):
    """A refused integrate reports no seeded artifacts: nothing landed on the target."""
    import hashlib
    import json

    import devkit_agt.features.integration.usecases.service as service_module

    base, worktree = repo

    def receipt(root, side):
        record = {".agents/skill.md": {"sha256": hashlib.sha256(side.encode()).hexdigest(), "mode": 420}}
        data = {"schema": 1, "packages": [], "selection": {"agents": [], "presets": {}}, "assets": [], "files": record}
        (root / ".devkit").mkdir(exist_ok=True)
        (root / ".devkit/installation.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        git(root, "add", ".devkit/installation.json")
        git(root, "commit", "-qm", f"receipt {side}")

    receipt(base, "base")
    git(worktree, "merge", "-q", "main")
    receipt(worktree, "source")
    receipt(base, "target")
    service = IntegrationService(base)
    assert service.prepare("dev-demo").seeded

    def refuse(_root, _sha):
        raise GitError("not a fast-forward", returncode=1)

    monkeypatch.setattr(service_module, "fast_forward", refuse)
    result = integrate(service)
    assert result.status == "blocked" and result.errors[0].code == "WORKTREE_MERGE_FAILED"
    assert result.seeded == ()
    assert "INTEGRATION_GENERATED_SEEDED" not in [notice.code for notice in result.notices]


def test_rerun_after_unknown_fast_forward_keeps_the_seeded_disclosure(repo, monkeypatch):
    """A fast-forward that may have landed keeps its seeded disclosure when a rerun of the request is refused."""
    import hashlib
    import json

    import devkit_agt.features.integration.usecases.service as service_module

    base, worktree = repo

    def receipt(root, side):
        record = {".agents/skill.md": {"sha256": hashlib.sha256(side.encode()).hexdigest(), "mode": 420}}
        data = {"schema": 1, "packages": [], "selection": {"agents": [], "presets": {}}, "assets": [], "files": record}
        (root / ".devkit").mkdir(exist_ok=True)
        (root / ".devkit/installation.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        git(root, "add", ".devkit/installation.json")
        git(root, "commit", "-qm", f"receipt {side}")

    receipt(base, "base")
    git(worktree, "merge", "-q", "main")
    receipt(worktree, "source")
    receipt(base, "target")
    service = IntegrationService(base)
    original = service_module.fast_forward

    def timed_out(root, sha):
        original(root, sha)
        raise GitError("fast-forward timed out after ref update")

    monkeypatch.setattr(service_module, "fast_forward", timed_out)
    first = integrate(service)
    seeded = first.seeded
    assert first.steps["merge"] == "unknown" and seeded
    monkeypatch.setattr(service_module, "fast_forward", original)
    rerun = service._run(first.request.id)
    assert rerun.steps["merge"] == "completed" and rerun.seeded == seeded
    assert [notice.code for notice in rerun.notices].count("INTEGRATION_GENERATED_SEEDED") == 1
