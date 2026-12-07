"""Verify the wave instructions that callers and activity workers receive from the bundle."""

from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw
from spec_support.scope import SPEC, git, write

from devkit_spec.base.errors import WaveReservedOutputError
from devkit_spec.features.worker.usecases.check_wave import CheckWaveUseCase
from devkit_spec.features.worker.usecases.inspect import InspectWorkerUseCase


@pytest.mark.parametrize("environment", ["local", "cloud"])
def test_activity_and_leaf_authorities_reach_both_modes(environment: str) -> None:
    orchestrate = raw("skills/spec-orchestrate/SKILL.md", environment)
    assert_rule(
        orchestrate, "activity worker", "`local-orchestrated`", "`direct`", "Host", "share the activity checkout"
    )
    assert_rule(orchestrate, "Host → activity worker → leaf")
    assert_rule(orchestrate, "nested leaf invocation is unavailable", "direct Host delegation", "serially")
    assert_rule(orchestrate, "sole owner of Unit records and checkboxes", "green handoff", "verified source")
    development = raw("subagents/development-worker.md", environment)
    assert_rule(development, "spec wave check", "spec-orchestrate/SKILL.md", "shared tools", "wave commits")
    planning = raw("subagents/planning-worker.md", environment)
    assert_rule(planning, "read-only scouts concurrently", "independent challenger", "UX review")
    hosts = raw("skills/spec-delegate/references/hosts.md", environment)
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


def test_wave_release_uses_the_final_combined_state() -> None:
    orchestrate = raw("skills/spec-orchestrate/SKILL.md")
    assert_rule(orchestrate, "spec wave check", "[WAVE_CHECK: sequential]", "[WAVE_CHECK: valid]", "prerequisites")
    assert_rule(orchestrate, "indirect outputs", "existing ancestors and symlinks", "reserved outputs")
    assert_rule(orchestrate, "generate the same file", "withhold concurrent dispatch", "cannot be bounded")
    assert_rule(orchestrate, "Stop all writers", "HEAD, index", "both rename endpoints", "untracked", "admitted union")
    assert_rule(orchestrate, "independent writer attribution", "cannot attribute", "outside-union", "hold")
    assert_rule(orchestrate, "inspect their outputs", "final combined tree", "deduplicating", "in task order")
    assert_rule(orchestrate, "missing return", "failed or skipped exit", "Repeat verification after repair")
    assert_rule(orchestrate, "independent whole-spec", "actual range", "including at low effort")
    worker = raw("skills/spec-delegate/references/worker.md")
    assert_rule(worker, "actual range", "held wave", "independent whole-spec", "one worker envelope")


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

    def inspect(scope: list[str] | None = None):
        return InspectWorkerUseCase().execute(
            tmp_path, unit=SPEC, base=base, head="HEAD", scope=scope, runner=lambda *_: {"status": "pass"}
        )

    initial = inspect()
    assert initial["outside_scope"] == [receipt]
    complete_scope = [entry["path"] for entry in initial["scope"]] + [receipt]
    assert inspect(complete_scope)["exit_code"] == 0
    assert_rule(raw("subagents/development-worker.md"), "wave graph", "handoff item 1", "worker", "_Boundary:")
    assert_rule(raw("skills/spec-delegate/references/worker.md"), "wave", "handoff item 1", "--scope", "verified")
