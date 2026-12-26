"""Verify the wave instructions that callers and activity workers receive from the bundle."""

from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule, states_rule
from spec_support.bundle_text import raw
from spec_support.scope import SPEC, git, write

from devkit_spec.base.errors import WaveReservedOutputError
from devkit_spec.features.worker.usecases.check_wave import CheckWaveUseCase
from devkit_spec.features.worker.usecases.inspect import InspectWorkerUseCase


def test_activity_and_leaf_authorities_reach_both_modes() -> None:
    assert_rule(raw("skills/spec-orchestrate/SKILL.md"), "[waves](references/waves.md)")
    orchestrate = raw("skills/spec-orchestrate/references/waves.md")
    assert_rule(
        orchestrate, "activity worker", "`orchestrated` mode", "`direct`", "Host", "share the activity checkout"
    )
    assert_rule(orchestrate, "For example", "Host → activity worker → leaf")
    assert_rule(orchestrate, "spec-delegate", "each handoff", "implementer never delegates or writes to Git")
    implementer = raw("roles/implementer.md")
    assert_rule(implementer, "Perform the assignment yourself", "Do not delegate")
    assert_rule(implementer, "Leave Git writes", "Unit records", "to the orchestrator")
    assert_rule(orchestrate, "nested leaf invocation is unavailable", "direct Host delegation", "serially")
    assert_rule(orchestrate, "sole owner of Unit records and checkboxes", "`green` or `red` handoff", "verified source")
    development = raw("subagents/development-worker.md")
    assert_rule(development, "spec wave check", "spec-orchestrate/references/waves.md", "shared tools", "wave commits")
    planning = raw("subagents/planning-worker.md")
    assert_rule(planning, "scouts' evidence", "before", "independent challenger", "UX review")
    hosts = raw("skills/spec-delegate/references/hosts.md")
    assert_rule(hosts, "concurrent writes on emulated hosts", "disjoint canonical paths and outputs")


def test_leaf_brief_and_return_follow_the_editing_role_contract() -> None:
    delegate = raw("skills/spec-delegate/SKILL.md")
    assert_rule(delegate, "writing leaf", "`implementer`", "actual edits after all writers stop")
    payload = raw("skills/spec-delegate/references/payload.md")
    assert_rule(payload, "| `implementer` |", "Current interface", "prior wave handoff", "ACs", "baseline HEAD")
    assert_rule(payload, "| `implementer` |", "task IDs", "literal edit paths", "reserved outputs", "read-only checks")
    assert_rule(
        payload, "| `implementer` |", "Do not re-ask", "paths by task", "checks/results", "deviations", "blockers"
    )


def test_wave_authoring_preserves_existing_ordinals() -> None:
    tasks = raw("skills/spec-tasks/SKILL.md")
    assert_rule(tasks, "unmarked checklist", "sequential", "column-zero", "unique spec-local")
    assert_rule(tasks, "direct-child requirements", "exactly one", "_Depends-On:", "earlier waves", "_Exit-Check:")
    assert_rule(tasks, "shared interface", "earlier wave", "dependency of each consumer")
    assert_rule(tasks, "scanner ordinal", "existing task boundary", "Host replanning", "frozen ordinals")


# AC-10
def test_wave_authoring_declares_reds_and_orders_migrations() -> None:
    tasks = raw("skills/spec-tasks/SKILL.md")
    assert_rule(tasks, "at most one optional `_Expected-Red:`", "backticked test IDs", "`until T-NN`", "strictly later")
    assert_rule(tasks, "_Expected-Red:", "recorded starting HEAD")
    assert_rule(tasks, "add-migrate-remove", "expand, migrate, contract", "lint, type and rule checks stay green")
    assert_rule(tasks, "no order keeps repository rules passing", "merge those waves")
    assert_rule(tasks, "non-final wave", "_Exit-Check:", "between-wave tier", "complete verification", "final-wave")
    assert_rule(tasks, "only the final complete set proves", "final-wave task", "names that check")
    assert_rule(tasks, "as finely as disjoint literal boundaries allow")


def test_wave_release_uses_the_final_combined_state() -> None:
    orchestrate = raw("skills/spec-orchestrate/references/waves.md")
    assert_rule(orchestrate, "spec wave check", "[WAVE_CHECK: sequential]", "[WAVE_CHECK: valid]", "prerequisites")
    assert_rule(orchestrate, "indirect outputs", "existing ancestors and symlinks", "reserved outputs")
    assert_rule(orchestrate, "indirect outputs", "once per tool invocation pattern", "not per leaf")
    assert_rule(orchestrate, "generate the same file", "withhold concurrent dispatch", "cannot be bounded")
    assert_rule(orchestrate, "Stop all writers", "HEAD, index", "both rename endpoints", "untracked", "admitted union")
    assert_rule(orchestrate, "independent writer attribution", "cannot attribute", "outside-union", "hold")
    assert_rule(orchestrate, "inspect their outputs", "final combined tree", "deduplicating", "in task order")
    assert_rule(orchestrate, "missing return", "failed or skipped exit", "Repeat verification after repair")
    assert_rule(orchestrate, "independent whole-spec", "actual range", "including at low effort")
    assert_rule(orchestrate, "failing check that step 6 does not admit")
    worker = raw("skills/spec-delegate/references/worker.md")
    assert_rule(worker, "actual range", "held wave", "independent whole-spec", "one worker envelope")


# AC-09
def test_wave_procedure_names_the_tiers_and_the_closing_confirmation() -> None:
    orchestrate = raw("skills/spec-orchestrate/references/waves.md")
    assert_rule(
        orchestrate, "module or a few files", "literal `_Boundary:` paths", "read-only scouts", "before dispatch"
    )
    assert_rule(orchestrate, "findings in the briefs")
    assert_rule(orchestrate, "`implementer` briefs", "expected-failure list", "`<probe path>/<task ID>/`")
    assert_rule(orchestrate, "`uv run --frozen`", "fixes a listed test only when its task clears it")
    assert_rule(
        orchestrate, "Non-final wave tier", "declared exits", "carried expected-failure list", "lint, type checks"
    )
    assert_rule(
        orchestrate, "Non-final wave tier", "since the wave's starting HEAD", "without an affected-test selector"
    )
    assert_rule(orchestrate, "Non-final wave tier", "e2e tests", "added, changed or renamed", "tracked or untracked")
    assert_rule(orchestrate, "Final declared wave tier", "one-wave graph", "every declared exit of every wave")
    assert_rule(orchestrate, "Final declared wave tier", "complete verification", "every check must pass")
    assert_rule(orchestrate, "check leaves concurrently", "frozen or locked", "own output and cache paths")
    assert_rule(orchestrate, "check leaves", "after they return and before the handoff commit", "decide the release")
    assert_rule(orchestrate, "`green`, `red` or `held`")
    assert_rule(orchestrate, "Record `red` only", "non-final wave", "fails only on tests", "`_Expected-Red:`")
    assert_rule(orchestrate, "Record `red` only", "recorded starting HEAD", "later-wave clearing task")
    assert_rule(orchestrate, "Record `red` only", "outside every later wave", "later task's `_Boundary:`", "uncertain")
    assert_rule(orchestrate, "When a wave is appended", "re-evaluate every outside-later-wave admission")
    assert_rule(orchestrate, "final-wave repair task", "causing task's affected paths", "exit runs that test")
    assert_rule(orchestrate, "Carry every admitted failure not yet cleared", "item 4", "test ID", "clearing task")
    assert_rule(orchestrate, "still failing at its clearing task's wave holds that wave")
    assert_rule(orchestrate, "Lint, type, rule, sync and generated-output failures always hold")
    assert_rule(orchestrate, "Never record `red` on the final declared wave")
    assert_rule(orchestrate, "final change report", "`devkit spec wave check", "recovery replay", "current `green`")
    body = " ".join(orchestrate.split())
    assert "--diff-filter=AMR" not in body


def test_manual_registration_stays_with_the_orchestrator() -> None:
    path = ".devkit/architecture.toml"
    assert_rule(raw("skills/spec-tasks/SKILL.md"), ".devkit/", "leaf", "_Boundary:", "plan.md")
    assert_rule(raw("skills/spec-orchestrate/references/waves.md"), path, "orchestrator", "handoff item 1")
    worker = raw("skills/spec-delegate/references/worker.md")
    assert_rule(worker, path, "initial payload", "manual", "--scope-add")
    assert not any(states_rule(worker, path, label) for label in ("another tracked sync output", "(sync output)"))


def test_sync_receipt_is_admitted_only_to_the_returned_worker_scope(tmp_path: Path) -> None:
    git(tmp_path, "init", "-qb", "main")
    write(tmp_path, ".gitignore", ".devkit/managed/\n.devkit/transient/\n")
    source = "bundle/guide.md"
    receipt = ".devkit/installation.json"
    write(tmp_path, source, "First edition.\n")
    write(
        tmp_path,
        "bundle/bundle.toml",
        'schema = 1\nname = "example"\nversion = "0.1.0"\n'
        '[[assets]]\nid = "guide"\nkind = "document"\nsource = "guide.md"\n',
    )
    update_config(tmp_path, presets={"example": ["all"]})
    installed = [InstalledBundle("example-content", "0.1.0", load_bundle(tmp_path / "bundle"))]
    sync_project(tmp_path, installed)
    assert not sync_project(tmp_path, installed, dry_run=True, preview=False).drift
    tasks = "".join(
        f"## Wave {wave}\n- [ ] [T-{wave:02}] Implement\n  - **_Boundary**: `{path}`\n"
        f"  - _Requirements: AC-01_\n  - _Depends-On: {edge}_\n  - _Exit-Check: true_\n"
        for wave, path, edge in ((1, source, "none"), (2, "consumer", "T-01"))
    )
    write(tmp_path, f"{SPEC}/spec.md", "---\nworkflow: sdd-spec-feature\n---\n")
    task_file = write(tmp_path, f"{SPEC}/tasks.md", tasks)
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "Initial synced fixture")
    base = git(tmp_path, "rev-parse", "HEAD")
    write(tmp_path, source, "Second edition.\n")
    sync_project(tmp_path, installed)
    assert git(tmp_path, "diff", "--name-only").splitlines() == [receipt, source]
    assert not sync_project(tmp_path, installed, dry_run=True, preview=False).drift

    task_file.write_text(tasks.replace(f"`{source}`", f"`{source}`, `{receipt}` (sync output)"))
    with pytest.raises(WaveReservedOutputError):
        CheckWaveUseCase().execute(tmp_path, Path(SPEC))
    task_file.write_text(
        tasks.replace("- [ ]", "- [x]", 1)
        + f"\n## Wave handoffs\n### Wave 1 / attempt 1 — green\nStarting HEAD: {base}\n"
        f"Observed base: {base}\nTask IDs: T-01\n1. T-01 changed {source}; orchestrator: `{receipt}` (sync output).\n"
        "2. No deviations.\n3. Sync check passed.\n4. No issues.\n5. Release wave 2.\n"
    )
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "Release bundle source with its sync receipt")
    assert CheckWaveUseCase().execute(tmp_path, Path(SPEC)) == "valid"

    def inspect(scope: list[str] | None = None, scope_add: tuple[str, ...] = ()):
        return InspectWorkerUseCase().execute(
            tmp_path,
            unit=SPEC,
            base=base,
            head="HEAD",
            scope=scope,
            scope_add=scope_add,
            runner=lambda *_: {"status": "pass"},
        )

    initial = inspect()
    assert initial["outside_scope"] == [receipt]
    complete_scope = [entry["path"] for entry in initial["scope"]] + [receipt]
    assert inspect(complete_scope)["exit_code"] == 0
    added = inspect(scope_add=(receipt,))
    assert added["exit_code"] == 0
    assert added["scope"] == [*initial["scope"], {"path": receipt, "source": "host-added"}]
    assert_rule(raw("subagents/development-worker.md"), "wave graph", "handoff item 1", "worker", "_Boundary:")
    assert_rule(raw("skills/spec-delegate/references/worker.md"), "wave", "handoff item 1", "--scope-add", "verified")
