"""The adaptive-dev kernel guidance: extensions, assignment brief, check tiers, current context and its text boundary."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from distsupport.guidance import assert_rule

from devkit_adaptive.features.context.models.headings import KERNEL_HEADINGS

PACKAGE = Path(__file__).parents[3]
BUNDLE = PACKAGE / "src/devkit_spec/bundles/development/bundle"
SKILL = BUNDLE / "skills/adaptive-dev"
REFERENCES = SKILL / "references"
TEMPLATE = BUNDLE / "adaptive/templates/current-context.md"
FIXTURE_DOMAIN = PACKAGE / "tests/support/fixture_domain/src/fixture_domain/bundle"
KERNEL_ROLES = ("planner", "implementer", "reviewer", "documenter", "clarifier", "lead")
# Domain bundles and tools a kernel asset never names; the fixture domain bundle's own names are added below.
DOMAIN_NAMES = (
    "g-producer",
    "g-foundation",
    "godot",
    "gdscript",
    "fixture-domain",
    "fixture_domain",
    "play-critic",
    "build-critic",
    "playtest",
    "project.godot",
)


def _text(relative: str) -> str:
    return (BUNDLE / relative).read_text()


def _assert_in_order(text: str, steps: tuple[str, ...]) -> None:
    """Each step occurs, case-insensitively, after the previous one."""
    lowered, position = text.lower(), 0
    for step in steps:
        found = lowered.find(step.lower(), position)
        assert found >= 0, f"{step!r} does not follow the previous step"
        position = found + len(step)


def _kernel_asset_files() -> list[Path]:
    """Every Adaptive asset including shared guidance and context."""
    files: list[Path] = []
    for asset in load_bundle(BUNDLE).assets:
        if asset.id not in {
            "adaptive-dev",
            "steer",
            "current-context-template",
            "adaptive-roles",
            "development-pointer",
            "context",
        }:
            continue
        for _, relative in asset.sources:
            source = BUNDLE / relative
            files.extend(sorted(path for path in source.rglob("*") if path.is_file()) if source.is_dir() else [source])
    return files


def _fixture_domain_names() -> set[str]:
    """The fixture domain bundle's name, its non-generic asset IDs, roles, checks, gates and route conditions."""
    manifest = tomllib.loads((FIXTURE_DOMAIN / "bundle.toml").read_text())
    extension = tomllib.loads((FIXTURE_DOMAIN / "adaptive/extension.toml").read_text())
    names = {manifest["name"]}
    names |= {asset["id"] for asset in manifest["assets"]} - {"extension", "roles", "references", "scripts"}
    names |= {role["id"] for role in extension["roles"]}
    names |= {check["id"] for tier in extension["checks"].values() for check in tier}
    names |= {check["id"] for gate in extension["gates"].values() for check in gate.get("checks", [])}
    names |= {route["when"] for route in extension["entry"]["routes"]}
    names |= set(extension["current_context"]["headings"])
    return names


@pytest.mark.contract("CAP-DLV-adaptive-development#kernel-text-boundary")
def test_kernel_assets_name_no_domain_bundle_or_tool() -> None:
    """AC-18: no kernel asset names a domain bundle, the fixture domain bundle or a domain tool."""
    files = _kernel_asset_files()
    assert {path.relative_to(BUNDLE).parts[0] for path in files} == {"skills", "guidance", "adaptive", "context"}
    forbidden = {name.lower() for name in (*DOMAIN_NAMES, *_fixture_domain_names())}
    assert "engine-implementer" in forbidden and "headless-smoke" in forbidden
    for path in [*files, BUNDLE / "AGENTS.md", BUNDLE / "bundle.toml"]:
        text = path.read_text().lower()
        for name in forbidden:
            assert name not in text, (path.relative_to(BUNDLE).as_posix(), name)


@pytest.mark.contract("CAP-DLV-adaptive-development#extension-use")
def test_entry_resolves_extensions_reads_entry_documents_and_follows_routes() -> None:
    """AC-17: extension resolution at start (`extensions show`, `entry.read`, `entry.routes`)."""
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(
        skill,
        "`references/extensions.md`",
        "`uv run devkit adaptive extensions show`",
        "every `entry.read` document",
        "`entry.routes`",
    )
    extensions = (REFERENCES / "extensions.md").read_text()
    assert_rule(extensions, "at the start of product work", "`uv run devkit adaptive extensions show`")
    assert_rule(extensions, "every `entry.read` document", "printed order")
    assert_rule(extensions, "each `entry.routes` entry", "`when` condition", "read its document", "run its skill")
    assert_rule(extensions, "`boundary.hub_only`", "`boundary audit`")
    assert_rule(extensions, "current-context headings", "after the kernel headings")
    assert_rule(extensions, "`[tool.devkit-adaptive]`", "`disable", "`uv run devkit adaptive extensions check`")


@pytest.mark.contract("CAP-DLV-adaptive-development#named-gates")
def test_named_gates_run_on_demand_only() -> None:
    """AC-17: named gates on demand through `plan --tier gate:<name>`."""
    gate = "`uv run devkit adaptive plan --tier gate:<name> --paths <path>...`"
    assert_rule((REFERENCES / "extensions.md").read_text(), "on demand", gate, "never run a gate per task")
    assert_rule((REFERENCES / "tiers.md").read_text(), "route or your judgment", "never per task", gate)


@pytest.mark.contract("CAP-DLV-adaptive-development#assignment-brief")
def test_assignment_brief_is_recorded_before_dispatch_and_cleared_on_join() -> None:
    """AC-17: the brief's fields, `boundary snapshot` before dispatch and `boundary clear` on join or drop."""
    delegation = (REFERENCES / "delegation.md").read_text()
    brief = delegation.split("## Assignment brief", 1)[1].split("\n## ", 1)[0]
    for field in (
        "one owner role",
        "literal write scope",
        "commit authority",
        "dependency or `none`",
        "task-tier checks",
        "governing documents",
        "completion evidence",
        "expected integration",
        "Host-only",
        "repair bound",
    ):
        assert field in brief, field
    assert_rule(
        delegation,
        "before dispatch",
        "`uv run devkit adaptive boundary snapshot --task <id> --scope <prefix>... [--commit] [--worktree <path>]`",
        "`uv run devkit adaptive boundary check`",
        "`ADAPTIVE_SCOPE_OVERLAP`",
    )
    assert_rule(delegation, "`uv run devkit adaptive boundary clear --task <id>`", "joins the batch", "is dropped")
    assert_rule(
        delegation,
        "before you merge the base",
        "`uv run devkit adaptive boundary audit --task <id>`",
        "only when it passes",
        "`uv run devkit adaptive boundary snapshot --task <id> --replace`",
        "keeps the recorded scope, worktree and commit authority",
    )
    merge = next(line for line in delegation.splitlines() if "before you merge the base" in line.lower())
    assert "--scope" not in merge and "--commit" not in merge and "--worktree" not in merge


@pytest.mark.contract("CAP-DLV-adaptive-development#kernel-roles")
def test_delegation_names_the_kernel_role_file_and_lists_extension_overlays() -> None:
    delegation = (REFERENCES / "delegation.md").read_text()
    assert_rule(delegation, "generic subagent", "`subagent:`", "`role-worker`", "`implementer`", "`reviewer`")
    assert_rule(delegation, "kernel role file", "role file", "`.devkit/managed/development/adaptive/roles/<role>.md`")
    assert_rule(delegation, "list in the brief", "every extension overlay", "`extends`", "after the kernel role file")
    assert_rule(delegation, "generic subagent is unavailable", "never fall back")


@pytest.mark.contract("CAP-DLV-adaptive-development#hub-only-collaboration")
def test_delegation_keeps_collaboration_hub_only() -> None:
    delegation = (REFERENCES / "delegation.md").read_text()
    assert_rule(delegation, "never delegate", "never address one another", "returns only to the host")
    assert_rule(delegation, "another task's output", "`needs_input`", "dispatch the producing task first")
    assert_rule((SKILL / "SKILL.md").read_text(), "returns only to the host", "never delegates")


@pytest.mark.contract("CAP-DLV-adaptive-development#leads-on-request")
def test_leads_start_only_on_request_one_per_independent_task() -> None:
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(skill, "leads only when the user asks for them", "`with lead`")
    assert_rule(skill, "user asked for leads", "(references/delegation.md#leads)", "every independent task")
    leads = (REFERENCES / "delegation.md").read_text().split("## Leads", 1)[1].split("\n## ", 1)[0]
    assert_rule(leads, "only when the user asks for them", "`with lead`")
    assert_rule(leads, "one `lead` for each independent task", "together", "host's limit", "write scopes overlap")
    assert_rule(leads, "no parts worth separate subagents", "cannot start a subagent from a subagent", "in one line")


@pytest.mark.contract("CAP-DLV-adaptive-development#lead-authority")
def test_the_host_records_and_checks_a_lead_as_one_writer() -> None:
    leads = (REFERENCES / "delegation.md").read_text().split("## Leads", 1)[1].split("\n## ", 1)[0]
    assert_rule(
        leads, "writing-task brief", "one `boundary snapshot`", "every write of the task", "no record of their own"
    )
    assert_rule(leads, "(#worktrees)", "if it shares one", "other tasks' scopes")
    assert_rule(
        leads, "task writes nothing", "read-only brief", "without a worktree or snapshot", "only read-only subagents"
    )
    assert_rule(leads, "starts no other lead", "subagents never delegate or commit")
    assert_rule(leads, "disjoint write paths run together in its worktree", "share a file run in sequence")
    assert_rule(leads, "task tier on its whole result", "never replaces the batch `reviewer` pass")
    assert_rule(leads, "stop a lead", "subagents stopped too", "before you release its scope")
    context = _text("context/adaptive-dev.md")
    assert_rule(
        context, "only a `lead`", "when the user asks for leads", "stands in for the host", "no other host authority"
    )


@pytest.mark.contract("CAP-DLV-adaptive-development#lead-request-continuity")
def test_a_request_for_leads_survives_a_checkpoint() -> None:
    assert_rule((REFERENCES / "current-context.md").read_text(), "a request for leads", "beside the matching task")
    assert_rule((REFERENCES / "delegation.md").read_text(), "request holds until the task ends", "withdraws it")


def _worktrees() -> str:
    return (REFERENCES / "delegation.md").read_text().split("## Worktrees", 1)[1].split("\n## ", 1)[0]


@pytest.mark.contract("CAP-DLV-adaptive-development#writer-isolation")
def test_the_host_arranges_separate_worktrees_by_judgment() -> None:
    assert_rule(_worktrees(), "separate worktrees when you judge", "sharing would disturb the work", "for example")
    assert_rule(_worktrees(), "`uv run devkit worktree start|status|finish`", "documented Git procedure")
    delegation = (REFERENCES / "delegation.md").read_text()
    assert_rule(delegation, "shared glue", "only after the tasks it touches return")
    assert_rule(delegation, "emulated host", "claim no native isolation")


@pytest.mark.contract("CAP-DLV-adaptive-development#shared-worktree")
def test_the_host_runs_disjoint_writers_together_in_one_worktree() -> None:
    assert_rule(_worktrees(), "disjoint write scopes together", "host's limit", "the one checkout you work in")
    assert_rule(_worktrees(), "tasks that share a file in sequence")


@pytest.mark.contract("CAP-DLV-adaptive-development#shared-worktree-safety")
def test_the_host_protects_the_worktree_its_writers_share() -> None:
    shared = _worktrees()
    assert_rule(shared, "stage and commit nothing", "no command that writes outside its scope")
    assert_rule(shared, "commit nothing until all of them have stopped")
    assert_rule(shared, "report a failure outside its scope")
    assert_rule(shared, "start another writer", "disjoint scope", "after its own `boundary snapshot`")
    assert_rule(shared, "edit there yourself", "record a boundary for your paths")
    _assert_in_order(
        shared, ("all of them have stopped", "task tier for each", "all audits pass", "shared formatters", "commit")
    )
    assert_rule(shared, "cannot tell which writer edited a path", "compare the paths each writer reports")
    tiers = (REFERENCES / "tiers.md").read_text()
    assert_rule(tiers, "(delegation.md#worktrees)", "all of them have stopped", "before you commit or clear any")


@pytest.mark.contract("CAP-DLV-adaptive-development#task-check-tier")
def test_task_tier_audits_runs_task_checks_and_rules_check() -> None:
    """AC-17: the task tier (`boundary audit`, `plan --tier task` checks, rules check on changed documents)."""
    tiers = (REFERENCES / "tiers.md").read_text()
    task = tiers.split("## Task tier", 1)[1].split("\n## ", 1)[0]
    _assert_in_order(
        task,
        (
            "`uv run devkit adaptive boundary audit --task <id>`",
            "`uv run devkit adaptive plan --tier task --task <id>`",
            "`uv run devkit rules check <path>...`",
            "`uv run devkit adaptive boundary clear --task <id>`",
        ),
    )
    assert_rule(task, "changed documents")
    assert_rule(task, "bounded repair", "not repaired never joins the batch")
    assert_rule((SKILL / "SKILL.md").read_text(), "`references/tiers.md`", "when a task returns")


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-check-tier")
def test_batch_tier_runs_its_steps_in_order() -> None:
    """AC-17: complete verification and batch checks, one reviewer pass, documenter, context update, checks."""
    tiers = (REFERENCES / "tiers.md").read_text()
    batch = tiers.split("## Batch tier", 1)[1].split("\n## ", 1)[0]
    _assert_in_order(
        batch,
        (
            "complete verification",
            "`uv run devkit adaptive plan --tier batch --base <batch base>`",
            "one independent `reviewer` pass over the combined diff",
            "`documenter` task under its own `boundary snapshot`",
            "current-context update",
            "`uv run devkit rules check <path>...` on the changed documents",
            "project-defined document checks",
            "`uv run devkit adaptive context check`",
            "landing",
        ),
    )
    assert_rule(batch, "`ADAPTIVE_PROJECT_CHECK_MISSING`", "complete verification yourself")
    assert_rule(
        tiers, "batch is the set of tasks that land together", "your judgment", "no tier has a pre-declared red"
    )


@pytest.mark.contract("CAP-DLV-adaptive-development#green-batch-landing")
def test_batch_lands_green_except_a_user_authorized_base_failure() -> None:
    """AC-17: green landing with the user-authorized base-failure exception."""
    tiers = (REFERENCES / "tiers.md").read_text()
    assert_rule(tiers, "a batch lands only green")
    assert_rule(tiers, "bounded repair task scoped to the failure", "new `boundary snapshot`")
    assert_rule(tiers, "non-document paths", "rerun the batch tier from step 1")
    assert_rule(tiers, "confined to documents or the current-context record", "document checks", "`context check`")
    assert_rule(
        tiers, "reproduces on the batch base", "the user authorizes landing", '"open questions and limitations"'
    )
    assert_rule(tiers, "reproduces on the batch base", "base-repair task")
    exception = "except for a user-authorized failure reproduced on the batch base"
    assert_rule((SKILL / "SKILL.md").read_text(), "lands only green", exception)
    assert_rule(_text("context/adaptive-dev.md"), "lands only after its batch tier passes", exception)


@pytest.mark.contract("CAP-DLV-adaptive-development#truthful-verification")
def test_combined_pass_is_never_inferred_from_task_passes() -> None:
    tiers = (REFERENCES / "tiers.md").read_text()
    assert_rule(tiers, "exact checked commit", "commands", "outcomes", "unreached scope", "never infer a combined pass")
    assert_rule((BUNDLE / "context/adaptive-dev.md").read_text(), "unverified")


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-recovery")
def test_failure_and_interruption_collect_roles_and_preserve_worktrees() -> None:
    tiers = (REFERENCES / "tiers.md").read_text()
    recovery = tiers.split("## Failure and interruption", 1)[1]
    assert_rule(recovery, "stop or collect running roles", "before releasing ownership")
    assert_rule(recovery, "preserve active, dirty or unmerged worktrees", "separate authority")
    assert_rule(recovery, "failure checkpoint", "`uv run devkit adaptive boundary list`")


@pytest.mark.contract("CAP-DLV-adaptive-development#current-context-record")
def test_current_context_is_host_written_with_headings_source_and_in_flight_facts() -> None:
    """AC-17: the current-context headings and `Source:` line; In flight facts; resume with `context check`."""
    context = (REFERENCES / "current-context.md").read_text()
    assert_rule(context, "only the host writes it", "roles return evidence or drafts")
    assert_rule(context, "batch is complete", "before it lands", "before pausing", "failure checkpoint")
    assert_rule(context, "`source: <commit>` line", "last work commit")
    assert_rule(context, *(f"`{heading}`" for heading in KERNEL_HEADINGS), "extension headings")
    assert_rule(
        context,
        "`in flight`",
        "source identity",
        "dirty or unmerged results",
        "active ownership",
        "next recovery action",
        "`uv run devkit adaptive boundary list`",
    )
    assert_rule(context, "`uv run devkit adaptive context check`", "`ADAPTIVE_CONTEXT_INVALID`")
    assert_rule(context, "`ADAPTIVE_CONTEXT_STALE`", "hint", "never act on it as current state")
    assert_rule(context, "`uv run devkit adaptive boundary list`", "match each assignment", "foreign", "untouched")
    assert_rule(context, "matched role stopped", "interrupted", "unverified")
    assert_rule(context, "single Host writer", "reread", "unrelated facts", "defer the write")
    assert_rule(context, "unchanged `task`", "working source", "final verification", "sequence pointer drops")
    assert_rule(context, "original ID and origin", "legacy-record", "legacy-confirmed", "user confirmation")
    assert_rule(context, "sdd adoption", "`development/sdd-baseline`", "effective approach stays adaptive-dev")
    assert_rule(context, "never activate sdd")


def test_backlog_pickup_and_checkpoint_recovery_follow_the_shared_procedure() -> None:
    entry = (SKILL / "SKILL.md").read_text()
    assert_rule(entry, "get-context docs", "instructions/shared-backlog.md", "published owner first")
    assert_rule(entry, "before starting delivery", "skip both queue and workspace")
    assert_rule(entry, "completion or explicit return", "first publish the transition")
    context = (REFERENCES / "current-context.md").read_text()
    recovery = context.split("## Verify recovery\n")[1].split("## Resume\n")[0]
    assert_rule(recovery, "previous usable version in Git", "active and paused", "extension content", "inline")
    assert_rule(recovery, "fresh checkout", "supporting files", "before replacing supplemental detail")
    assert_rule(recovery, "broken link", "restore those facts", "concurrent changes")
    assert_rule(context, "working assumptions", "alternatives", "when to reopen")
    assert_rule(context, "shared assumption", "link each dependent choice")
    assert_rule(context, "replacement", "explain why")
    assert_rule(context, "never reopen a returned or completed task", "verify continuation")
    assert_rule(TEMPLATE.read_text(), "active and paused", "inline", "immediate work")


@pytest.mark.contract("CAP-DLV-adaptive-development#current-context-record")
def test_template_carries_the_kernel_headings_and_source_line() -> None:
    """The template's H2 headings are exactly the kernel headings `context check` requires, in order."""
    lines = TEMPLATE.read_text().splitlines()
    assert lines[0].startswith("# ")
    first = next(line for line in lines[1:] if line.strip())
    assert re.fullmatch(r"Source: <commit>", first)
    headings = tuple(line.removeprefix("## ") for line in lines if line.startswith("## "))
    assert headings == KERNEL_HEADINGS
    sections = TEMPLATE.read_text().split("\n## ")[1:]
    for section in sections:
        assert section.split("\n", 1)[1].strip(), section.split("\n", 1)[0]
    assert "ledger" not in TEMPLATE.read_text()


def _sequence() -> str:
    return (REFERENCES / "batch-sequence.md").read_text()


@pytest.mark.contract("CAP-DLV-adaptive-development#batch-sequence")
def test_batch_sequence_runs_large_goals_as_dependency_ordered_green_batches() -> None:
    """SPEC-adaptive-staged-work AC-01, AC-02: the trigger signals, decomposition and per-batch plan and landing."""
    sequence = _sequence()
    assert_rule(
        sequence,
        "later work depends on what earlier work settles",
        "writers or diff",
        "one batch tier",
        "fits one batch runs as one batch",
        "dependency alone does not force a sequence",
    )
    assert_rule(sequence, "success outcomes", "checkable against the combined tree")
    assert_rule(sequence, "dependency-ordered batches", "interfaces it must settle")
    assert_rule(sequence, "sequence base", "first batch starts from")
    assert_rule(
        sequence,
        "plan the batch before dispatching its tasks",
        "unchanged batch tier",
        "`uv run devkit adaptive plan --tier batch --base <batch base>`",
        "land the batch green before planning the next",
    )
    assert_rule(
        (SKILL / "SKILL.md").read_text(),
        "`references/batch-sequence.md`",
        "when",
        "too large for one batch",
        "resuming",
    )
    assert_rule((REFERENCES / "tiers.md").read_text(), "`batch-sequence.md`", "tiers unchanged")


@pytest.mark.contract("CAP-DLV-adaptive-development#sequence-handoff")
def test_batch_sequence_carries_settled_interfaces_and_open_issues_forward() -> None:
    """SPEC-adaptive-staged-work AC-03."""
    sequence = _sequence()
    assert_rule(
        sequence, "after each landing", "interfaces the batch settled", "open issues", "remaining batches", "revise"
    )
    assert_rule(sequence, "interface that outlives its batch", "`documents.md`")
    assert_rule(
        sequence, "open issue that outlives its batch", '"open questions and limitations"', "own current-context update"
    )


@pytest.mark.contract("CAP-DLV-adaptive-development#whole-sequence-review")
def test_last_batch_reviewer_checks_each_success_outcome() -> None:
    """SPEC-adaptive-staged-work AC-04: the whole-sequence review is the last batch's reviewer pass."""
    sequence = _sequence()
    assert_rule(
        sequence,
        "last batch",
        "`reviewer` pass",
        "each success outcome against the combined tree",
        "diff from the sequence base for orientation",
        "did not make out of scope",
        "not an extra pass or landing",
    )
    assert_rule(sequence, "unmet outcome", "green landing", "goal change", "user's direction")
    assert_rule(
        (REFERENCES / "tiers.md").read_text(), "last batch's `reviewer` pass", "success outcomes", "sequence base"
    )


@pytest.mark.contract("CAP-DLV-adaptive-development#sequence-pointer")
def test_sequence_pointer_is_one_in_place_in_flight_entry() -> None:
    """SPEC-adaptive-staged-work AC-05: sequence progress needs only current context and Git."""
    sequence = _sequence()
    assert_rule(
        sequence,
        "one sequence pointer entry",
        "`in flight`",
        "sequence goal (including its checkable success outcomes)",
        "base commit",
        "batches completed through the record's `source:` commit",
        "remaining batches",
        "next batch",
    )
    assert_rule(sequence, "rewrite the entry in place", "never append")
    assert_rule(
        sequence,
        "last batch's update",
        "drops the entry",
        "failure checkpoint or pause",
        "before that landing succeeds restores",
    )
    assert_rule(sequence, "on resume", "confirm from git", "landed", "needs only current context and git")
    context = (REFERENCES / "current-context.md").read_text()
    assert_rule(context, "sequence pointer", "`in flight`", "in place", "adds no heading")
    assert_rule(context, "sequence pointer", "confirm from git", "landed", "no resume source")
    assert_rule(
        TEMPLATE.read_text(),
        "sequence pointer",
        "sequence goal (including its checkable success outcomes)",
        "base commit",
        "`source:`",
        "in place",
        "last batch",
    )


@pytest.mark.contract("CAP-DLV-adaptive-development#host-scratchpad")
def test_scratchpad_is_an_ignored_run_directory_the_user_removes() -> None:
    """SPEC-adaptive-staged-work AC-06: path, ignore check first, never committed or deleted automatically."""
    sequence = _sequence()
    assert "mktemp -d .devkit/transient/adaptive/run-XXXXXX" in sequence
    assert_rule(sequence, "`git check-ignore`", "`git ls-files`", "write no scratchpad", "never edit ignore rules")
    assert sequence.index("git check-ignore --no-index") < sequence.index("mkdir -p .devkit/transient/adaptive")
    assert sequence.index("git ls-files -- .devkit/transient/adaptive") < sequence.index("mktemp -d")
    assert_rule(sequence, "prints nothing", "create no directory", "write no scratchpad")
    assert_rule(sequence, "never commit the scratchpad", "never delete it automatically", "user removes the directory")


@pytest.mark.contract("CAP-DLV-adaptive-development#scratchpad-non-authority")
def test_scratchpad_is_never_authority_or_a_resume_source() -> None:
    """SPEC-adaptive-staged-work AC-06."""
    sequence = _sequence()
    assert_rule(sequence, "free-form")
    assert_rule(
        sequence,
        "no command reads the scratchpad",
        "never pass it to a role as authority",
        "rely on it for resume",
        "current context and git win",
    )


def test_batch_sequence_adds_no_kernel_command_or_state() -> None:
    """SPEC-adaptive-staged-work AC-07: the sequence is guidance; no command, heading or record names it."""
    for path in (PACKAGE / "src/devkit_adaptive/features").rglob("*.py"):
        text = path.read_text().lower()
        for term in ("batch sequence", "batch-sequence", "sequence pointer", "transient/adaptive"):
            assert term not in text, (path, term)
    assert not any(line.startswith("## ") and "sequence" in line.lower() for line in TEMPLATE.read_text().splitlines())


@pytest.mark.contract("CAP-DLV-adaptive-development#adaptive-clarification")
def test_bounded_action_needs_no_interview_and_only_dependent_work_waits() -> None:
    entry = (SKILL / "SKILL.md").read_text()
    assert_rule(entry, "correcting one example", "usual checks", "without a setup interview or extra record")
    discovery = (REFERENCES / "discovery.md").read_text()
    assert_rule(discovery, "project evidence", "only the user", "smallest question")
    assert_rule(discovery, "no approval", "only dependent work", "local lookups without uploading")


@pytest.mark.contract("CAP-DLV-adaptive-development#outcome-evidence")
@pytest.mark.contract("CAP-DLV-adaptive-development#comparable-gains")
@pytest.mark.contract("CAP-DLV-adaptive-development#revised-measure")
def test_lookup_success_requires_correct_results_and_a_comparable_measure() -> None:
    assert_rule((SKILL / "SKILL.md").read_text(), "delegated outcome", "references/evidence-and-iteration.md")
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    assert_rule(evidence, "expected answers", "failures", "inferred criteria provisional", "only the user")
    assert_rule(evidence, "same workload and conditions", "wrong answers", "weaker checks", "noise")
    assert_rule(evidence, "first search hit", "function outside its directory", "fewer hits")
    assert_rule(evidence, "original target", "without a comparable baseline", "no gain claim")


@pytest.mark.contract("CAP-DLV-adaptive-development#outcome-checkpoint")
def test_resume_distinguishes_verified_inputs_from_unfinished_work() -> None:
    context = (REFERENCES / "current-context.md").read_text()
    assert_rule(
        context, "recoverable revision", "checked inputs", "none qualifies", "in flight", "remaining allowances"
    )
    assert_rule(context, "changed source, inputs", "matching commit", "three remain", "recheck a changed lookup")


@pytest.mark.contract("CAP-DLV-adaptive-development#goal-pursuit")
@pytest.mark.contract("CAP-DLV-adaptive-development#outcome-report")
def test_outcome_work_continues_within_actual_limits_and_reports_the_gap() -> None:
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    assert_rule(evidence, "best verified result", "only the baseline")
    assert_rule(evidence, "change strategy", "actual usage", "sixth run", "cap of five", "free steps")
    entry = (SKILL / "SKILL.md").read_text()
    assert_rule(entry, "return to step 4", "authorized action within actual limits", "blocking uncertainty")
    assert_rule(entry, "original request", "remaining gap", "why work stopped", "another attempt")


@pytest.mark.contract(
    "CAP-DLV-adaptive-development#candidate-selection", "CAP-DLV-adaptive-development#independent-comparison"
)
def test_trial_review_depends_on_the_decision_even_during_convergence() -> None:
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    assert_rule(evidence, "single trial", "Host compares", "verified baseline", "no separate trial reviewer")
    assert_rule(evidence, "same decision", "independent reproduction", "serially", "only one finalist")
    assert_rule(evidence, "pending selection", "competing trials")
    assert_rule(evidence, "both paths", "task and project checks", "representative usage", "independent batch review")
    assert_rule(evidence, "skipped required work", "failure")
    assert_rule(evidence, "eligible incumbent", "tie", "inconclusive comparison")
    steering = (REFERENCES / "steering.md").read_text()
    assert_rule(steering, "single trial", "Host comparison", "competing trials", "independently", "only one")


@pytest.mark.contract("CAP-DLV-adaptive-development#competing-trials", "CAP-DLV-adaptive-development#common-comparison")
def test_competing_trials_are_conditional_and_bounded_before_dispatch() -> None:
    for route in ("delegation", "evidence-and-iteration", "tiers"):
        assert "(competing-trials.md)" in (REFERENCES / f"{route}.md").read_text()
    trials = (REFERENCES / "competing-trials.md").read_text()
    _assert_in_order(
        trials,
        (
            "distinct hypotheses",
            "independent verification fits",
            "ordinary path",
            "common source tree",
            "workload",
            "environment",
            "required checks",
            "ranking and tie rule",
            "effort limit",
            "reserve capacity",
            "smallest probe",
            "assign writers directly",
            "local follow-up",
            "return dependency, scope, budget and selection decisions to the Host",
            "disjoint scopes",
            "prefer a separate worktree",
            "in sequence",
            "serialize overlapping scopes",
        ),
    )


@pytest.mark.contract(
    "CAP-DLV-adaptive-development#trial-redirection", "CAP-DLV-adaptive-development#overlapping-trials"
)
def test_trial_returns_are_checked_and_preserved_before_reassignment() -> None:
    tiers = (REFERENCES / "tiers.md").read_text()
    _assert_in_order(
        tiers, ("every writing return", "losing trial", "before integrating or dropping", "boundary clear")
    )
    _assert_in_order(
        (REFERENCES / "competing-trials.md").read_text(),
        (
            "before its next probe",
            "reconcile actual edits",
            "uncertain ownership intact",
            "stopped or returned",
            "task tier",
            "including losers",
            "bounded repair",
            "base, exact contents and check evidence",
            "drop the exploratory assignment",
            "boundary clear",
            "same starting tree",
            "fresh brief",
            "boundary snapshot",
            "boundary check",
            "before dispatch",
            "counterexample",
        ),
    )


@pytest.mark.contract(
    "CAP-DLV-adaptive-development#independent-comparison",
    "CAP-DLV-adaptive-development#selection-fallback",
    "CAP-DLV-adaptive-development#reapplied-winner",
)
def test_independent_comparison_precedes_integration_and_combined_review() -> None:
    _assert_in_order(
        (REFERENCES / "competing-trials.md").read_text(),
        (
            "fresh read-only `reviewer`",
            "independent of all authors",
            "exact baseline and each finalist",
            "independent reproduction",
            "actual test list",
            "compatibility",
            "failure case",
            "authorized probe outputs",
            "incomplete workloads",
            "repeat the affected comparison",
            "combination as a distinct candidate",
            "eligible incumbent",
            "last verified result",
            "report the gap",
            "fresh bounded writing task",
            "repeat the task tier",
            "match the contents",
            "refresh independent reproduction",
            "integrate only the verified selection",
            "batch tier",
            "separate independent combined review",
        ),
    )


def test_steering_routes_only_active_work_and_keeps_convergence_across_resume() -> None:
    control = (BUNDLE / "skills/steer/SKILL.md").read_text()
    guide = (REFERENCES / "steering.md").read_text()
    forms = re.findall(r"^   /steer (.+)$", control, re.MULTILINE)
    assert forms == [
        "note <idea>",
        "consider <idea>",
        "require <constraint>",
        "redirect <direction>",
        "converge",
        "resume",
        "stop",
    ]
    assert re.findall(r"^- `(\w+)`:", guide, re.MULTILINE) == [form.split()[0] for form in forms]
    assert_rule(control, "continuation path", "active adaptive task", "untouched")
    assert_rule(guide, "stop", "halt product work", "preserve dirty work", "skip integration")
    assert_rule(
        guide, "defer only the expansion", "block selection, integration and completion", "constraint still applies"
    )
    assert_rule(guide, "unstarted batches", "ownership", "losing trials")
    assert_rule(guide, "existing finalists", "independently", "last verified result")
    assert_rule(guide, "bounded repair", "verified fallback", "green landing")
    assert_rule(guide, "unmet outcomes", "unattempted batches", "shortfall")
    context = (REFERENCES / "current-context.md").read_text()
    assert_rule(
        context, "restore", "constraints and mode", "before redispatch", "preserves convergence", "/steer resume"
    )
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    assert_rule(evidence, "unmet outcome", "observation", "when to stop", "skip the branch", "reopen")


@pytest.mark.contract("CAP-DLV-adaptive-development#no-progress-diagnosis")
def test_a_strategy_change_starts_from_the_premise_the_failed_attempts_share() -> None:
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    assert_rule(
        evidence,
        "two consecutive attempts",
        "change strategy",
        "write down the premise the failed attempts share",
        "observation that would differ if it were false",
    )


def test_a_trial_confirms_that_its_measure_discriminates() -> None:
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    assert_rule(
        evidence,
        "before measuring a candidate",
        "separates a known-good case from a known-bad one",
        "cannot test as unverified",
    )
