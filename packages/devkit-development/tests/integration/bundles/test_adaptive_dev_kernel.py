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
    assert_rule((REFERENCES / "extensions.md").read_text(), "on demand", gate)
    assert_rule((REFERENCES / "tiers.md").read_text(), "route or your judgment", gate)


def _delegation(heading: str) -> str:
    return (REFERENCES / "delegation.md").read_text().split(f"## {heading}", 1)[1].split("\n## ", 1)[0]


@pytest.mark.contract("CAP-DLV-adaptive-development#host-discretion")
def test_the_host_chooses_any_orchestration() -> None:
    delegation = (REFERENCES / "delegation.md").read_text()
    assert_rule(delegation, "whatever orchestration you judge best", "pattern", "number and kind of subagents")
    assert_rule(delegation, "no role, sequence, team", "record or worktree is required")
    patterns = _delegation("Choose a pattern")
    assert_rule(patterns, "Work directly when a separate context adds nothing")
    for pattern in ("Parallel implementers", "Leads", "Competing attempts", "Scouts", "Builder and verifier"):
        assert f"**{pattern}**" in patterns
    assert_rule(_delegation("Aids"), "arrange separate ones when that helps")
    assert_rule(
        (REFERENCES / "tiers.md").read_text(),
        "beyond what must hold",
        "you decide what to check, when and who checks it",
    )


@pytest.mark.contract(
    "CAP-DLV-adaptive-development#one-writer-per-file",
    "CAP-DLV-adaptive-development#one-committer-per-shared-worktree",
    "CAP-DLV-adaptive-development#unfinished-work-kept",
    "CAP-DLV-adaptive-development#role-boundaries",
)
def test_only_the_steering_read_extends_the_four_limits() -> None:
    """ADR-project-steering-reading changes only the timing of the project read."""
    limits = _delegation("Limits")
    assert re.findall(r"^(\d+)\.", limits, re.MULTILINE) == ["1", "2", "3", "4", "5"]
    intro, *items = re.split(r"^\d+\. ", limits, flags=re.MULTILINE)
    assert_rule(intro, "first four limits prevent certain loss", "project steering timing alone is an exception")
    assert_rule(items[4], "set direction", "at the outset", "before defining success", "first experiment")
    assert_rule(items[4], "for any task", "before framing a new or reopened design", "scope and reuse")
    assert not any("\n\n" in item.strip() for item in items)
    assert_rule(limits, "only one agent at a time edit a given file in a worktree", "in sequence", "its own worktree")
    assert_rule(limits, "several agents write in one worktree", "only one commit there", "others have stopped")
    assert_rule(limits, "unfinished work", "never reset or overwrite")
    assert_rule(limits, "no authority you lack", "goal, constraints and permissions")


@pytest.mark.contract("CAP-DLV-adaptive-development#role-boundaries")
def test_a_brief_carries_what_an_agent_needs() -> None:
    brief = _delegation("Brief")
    assert_rule(brief, "the goal", "what to return")
    assert_rule(brief, "paths it may edit", "Host-only path", "whether it may commit")
    assert_rule(brief, "nesting needs a `lead`", "`implementer` and `reviewer` cannot")
    assert_rule(brief, "whether it may start subagents or talk to other agents")
    assert_rule(brief, "checks to run", "governing documents", "user constraints", "agreed interface")
    assert_rule(brief, "repository-wide", "formatter", "report a failure outside them")


@pytest.mark.contract("CAP-DLV-adaptive-development#kernel-roles")
def test_delegation_names_the_kernel_role_file_and_lists_extension_overlays() -> None:
    roles = _delegation("Roles")
    assert_rule(roles, "kernel role", "generic subagent", "`subagent:`", "absolute form", "`file` path")
    assert_rule(roles, "extension overlays", "`extends`", "after the role file")
    assert_rule(roles, "subagent type is unavailable", "another way", "say what changed")


def test_boundary_records_are_an_aid_with_stated_limits() -> None:
    aids = _delegation("Aids")
    for command in ("boundary snapshot", "boundary check", "boundary audit", "boundary clear"):
        assert command in aids
    assert_rule(aids, "audit all of them before you commit or clear any")
    assert_rule(aids, "before a new round of writers", "clear the records left from the last one")
    assert_rule(aids, "cannot tell which writer edited a path", "your own edits")


@pytest.mark.contract("CAP-DLV-adaptive-development#leads-on-request")
def test_a_request_for_leads_starts_one_per_independent_task() -> None:
    patterns = _delegation("Choose a pattern")
    assert_rule(patterns, "names a pattern, use it", "`with lead`", "one lead for each independent task", "together")
    assert_rule(patterns, "a `lead` that splits it and runs its own subagents")


@pytest.mark.contract("CAP-DLV-adaptive-development#lead-request-continuity")
def test_a_request_for_leads_survives_a_checkpoint() -> None:
    assert_rule((REFERENCES / "current-context.md").read_text(), "a request for leads", "beside the matching task")
    assert_rule((REFERENCES / "delegation.md").read_text(), "keep that request until the task ends", "withdraws it")


@pytest.mark.contract("CAP-DLV-adaptive-development#verified-landing")
def test_only_the_projects_required_verification_binds_landing() -> None:
    tiers = (REFERENCES / "tiers.md").read_text()
    must = tiers.split("## What must hold before landing", 1)[1].split("\n## ", 1)[0]
    assert_rule(must, "verification the project itself requires passes", "exact content you land")
    assert_rule(must, "task and batch checks its extensions declare for the changed paths")
    assert_rule(must, "`uv run devkit adaptive plan --tier task --base <base>`", "`--tier batch --base <base>`")
    assert_rule(must, "exists on the base", "user accepts that failure", "report it")
    assert_rule(tiers, "`uv run devkit adaptive plan --tier batch --base <base>`", "declared")
    assert_rule(tiers, "`ADAPTIVE_PROJECT_CHECK_MISSING`", "complete verification")
    assert_rule(tiers, "independent `reviewer`", "several writers contributed or the change is risky")
    assert "Good defaults:" in tiers
    assert_rule(_text("context/adaptive-dev.md"), "verification the project requires", "failure the user accepted")
    assert_rule((SKILL / "SKILL.md").read_text(), "`references/tiers.md`", "before landing")


@pytest.mark.contract("CAP-DLV-adaptive-development#truthful-verification")
def test_combined_pass_is_never_inferred_from_task_passes() -> None:
    tiers = (REFERENCES / "tiers.md").read_text()
    assert_rule(tiers, "commit you checked", "commands", "outcomes", "stayed unverified", "never infer a combined pass")
    assert_rule((BUNDLE / "context/adaptive-dev.md").read_text(), "unverified")


@pytest.mark.contract("CAP-DLV-adaptive-development#interruption-recovery")
def test_failure_and_interruption_collect_agents_and_preserve_work() -> None:
    recovery = (REFERENCES / "tiers.md").read_text().split("## Failure and interruption", 1)[1]
    assert_rule(recovery, "stop or collect the running agents", "dirty and unmerged work", "user agrees to drop it")
    assert_rule(recovery, "later session", "`uv run devkit adaptive boundary list`")


@pytest.mark.contract("CAP-DLV-adaptive-development#current-context-record")
def test_current_context_is_host_written_with_headings_source_and_in_flight_facts() -> None:
    """AC-17: the current-context headings and `Source:` line; In flight facts; resume with `context check`."""
    context = (REFERENCES / "current-context.md").read_text()
    assert_rule(context, "the host writes it", "roles return evidence or drafts")
    assert_rule(context, "before pausing or handing off", "failure checkpoint", "landed work changes")
    assert_rule(context, "`source: <commit>` line", "last work commit")
    assert_rule(context, *(f"`{heading}`" for heading in KERNEL_HEADINGS), "extension headings")
    assert_rule(
        context,
        "`in flight`",
        "source identity",
        "dirty or unmerged results",
        "who works on which paths",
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
    links = context.split("## Replace detail with links\n")[1].split("## Resume\n")[0]
    assert_rule(links, "previous usable version in Git", "other tasks' entries")
    assert_rule(links, "paused or unfinished task", "inline")
    assert_rule(links, "open its destination", "confirm that it holds the fact")
    assert_rule(links, "broken link", "restore the detail", "concurrent changes")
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
def test_batch_sequence_lands_large_goals_in_working_steps() -> None:
    sequence = _sequence()
    assert_rule(sequence, "too large to integrate and check well in one go", "you can land it in steps")
    assert_rule(sequence, "observable results", "finished goal must show")
    assert_rule(sequence, "start independent work of a later step whenever it is useful")
    assert_rule(sequence, "each step in a working state", "revise the remaining plan")
    assert_rule(sequence, "carry applicable evidence", "later steps", "reopen", "changed conditions")
    assert_rule(sequence, "at the end", "every result", "combined tree")
    assert_rule((SKILL / "SKILL.md").read_text(), "`references/batch-sequence.md`", "too large", "resuming")


@pytest.mark.contract("CAP-DLV-adaptive-development#sequence-pointer")
def test_sequence_pointer_is_one_in_place_in_flight_entry() -> None:
    sequence = _sequence()
    assert_rule(
        sequence, "one pointer", "`in flight`", "goal with its results", "base commit", "finished and remaining"
    )
    assert_rule(sequence, "rewrite it in place", "drop it at the end")
    assert_rule(sequence, "on resume", "confirm from git what actually landed")
    context = (REFERENCES / "current-context.md").read_text()
    assert_rule(context, "sequence pointer", "`in flight`", "in place", "adds no heading")
    assert_rule(context, "sequence pointer", "confirm from git", "landed", "no resume source")
    assert_rule(TEMPLATE.read_text(), "sequence pointer", "goal with its results", "base commit", "in place")


@pytest.mark.contract("CAP-DLV-adaptive-development#host-scratchpad")
def test_scratchpad_is_an_ignored_run_directory_the_user_removes() -> None:
    sequence = _sequence()
    assert "mktemp -d .devkit/transient/adaptive/run-XXXXXX" in sequence
    assert_rule(sequence, "`run` is empty", "your own context", "instead of editing ignore rules")
    assert sequence.index("git check-ignore --no-index") < sequence.index("mkdir -p .devkit/transient/adaptive")
    assert sequence.index("git ls-files -- .devkit/transient/adaptive") < sequence.index("mktemp -d")
    assert_rule(sequence, "never commit the notes", "removal to the user", "current context or git, trust those")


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


@pytest.mark.contract("CAP-DLV-adaptive-development#upstream-investigation")
@pytest.mark.contract("CAP-DLV-adaptive-development#trial-selection")
@pytest.mark.contract("CAP-DLV-adaptive-development#reuse-eligibility")
def test_adaptive_revisits_open_choices_with_the_shared_method_guidance() -> None:
    shared = ".devkit/managed/development/context/reference-first.md"
    entry = (SKILL / "SKILL.md").read_text()
    assert_rule(entry, "before starting or delegating", "optional trial", shared)
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    implementation = evidence.split("\n## ", 1)[0]
    assert_rule(implementation, "method is uncertain", "#investigate-an-uncertain-method", "during implementation")
    assert_rule(
        implementation,
        "before copying third-party code",
        "adding a dependency",
        "reuse checks",
        shared,
        "even when the method is clear",
    )
    assert_rule(evidence, "contradicts an assumption", "falls short", "revisit the method", shared)


@pytest.mark.contract("CAP-DLV-adaptive-development#pruning")
@pytest.mark.contract("CAP-DLV-adaptive-development#retained-result-check")
def test_settled_choices_stop_optional_work_and_keep_usage_checks() -> None:
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    assert_rule(evidence, "same action", "skip the branch", "reopen", "changed inputs")
    assert_rule(evidence, "skip optional checks", "confidence")
    assert_rule(evidence, "end the trial", "stop condition")
    assert_rule(evidence, "target is met", "retained version", "usage is blocked", "unverified")
    assert_rule(evidence, "exercise actual usage", "expected flow")


@pytest.mark.contract("CAP-DLV-adaptive-development#candidate-selection")
def test_candidates_are_compared_with_the_verified_baseline() -> None:
    evidence = (REFERENCES / "evidence-and-iteration.md").read_text()
    assert_rule(evidence, "verified baseline", "same workload and conditions", "you decide who compares")
    assert_rule(evidence, "skipped required work", "failure")
    assert_rule(evidence, "eligible incumbent", "tie", "inconclusive comparison")


@pytest.mark.contract(
    "CAP-DLV-adaptive-development#competing-trials", "CAP-DLV-adaptive-development#selection-fallback"
)
def test_competing_trials_are_comparable_and_free_in_arrangement() -> None:
    for route in ("delegation", "evidence-and-iteration"):
        assert "(competing-trials.md)" in (REFERENCES / f"{route}.md").read_text()
    trials = (REFERENCES / "competing-trials.md").read_text()
    assert_rule(trials, "distinct hypotheses", "ordinary path")
    assert_rule(trials, "same starting source, workload, environment and required checks", "decide beforehand")
    assert_rule(trials, "smallest probe", "stop a ruled-out trial early")
    assert_rule(trials, "edit the same files", "separate worktrees", "one after another")
    assert_rule(trials, "exact contents", "skipped required work does not count")
    assert_rule(trials, "matters or is close", "other than the author")
    assert_rule(trials, "last verified result", "report the gap")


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
    assert_rule(guide, "unstarted batches", "losing trials")
    assert_rule(guide, "keep the last verified result on a tie")
    assert_rule(guide, "verified fallback")
    assert_rule(guide, "asks to continue exploring", "`/steer resume` or in plain words")
    assert_rule(guide, "unmet outcomes", "unattempted batches", "shortfall")
    context = (REFERENCES / "current-context.md").read_text()
    assert_rule(context, "restore", "constraints and mode", "before you plan or delegate", "preserves convergence")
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
