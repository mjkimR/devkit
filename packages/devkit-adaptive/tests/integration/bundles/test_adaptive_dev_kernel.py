"""The adaptive-dev kernel guidance: extensions, assignment brief, check tiers, current context and its text boundary."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
from devkit_adaptive.features.context.models.headings import KERNEL_HEADINGS
from devkit_dist.features.distribution.services.bundles import load_bundle
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
BUNDLE = PACKAGE / "src/devkit_adaptive/bundles/adaptive_dev/bundle"
SKILL = BUNDLE / "skills/adaptive-dev"
REFERENCES = SKILL / "references"
TEMPLATE = BUNDLE / "templates/current-context.md"
FIXTURE_DOMAIN = PACKAGE / "tests/support/fixture_domain/src/fixture_domain/bundle"
KERNEL_ROLES = ("planner", "implementer", "reviewer", "documenter", "clarifier")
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
    """Every file the manifest's assets ship."""
    files: list[Path] = []
    for asset in load_bundle(BUNDLE).assets:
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
    assert {path.relative_to(BUNDLE).parts[0] for path in files} == {"skills", "guidance", "templates", "roles"}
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
    assert_rule(delegation, "kernel role file", "role file", "`.devkit/managed/adaptive-dev/roles/<role>.md`")
    assert_rule(delegation, "list in the brief", "every extension overlay", "`extends`", "after the kernel role file")
    assert_rule(delegation, "generic subagent is unavailable", "never fall back")


@pytest.mark.contract("CAP-DLV-adaptive-development#hub-only-collaboration")
def test_delegation_keeps_collaboration_hub_only() -> None:
    delegation = (REFERENCES / "delegation.md").read_text()
    assert_rule(delegation, "never delegate", "never address one another", "returns only to the host")
    assert_rule(delegation, "another task's output", "`needs_input`", "dispatch the producing task first")
    assert_rule((SKILL / "SKILL.md").read_text(), "returns only to the host", "never delegates")


@pytest.mark.contract("CAP-DLV-adaptive-development#writer-isolation")
def test_concurrent_writers_keep_separate_worktrees() -> None:
    delegation = (REFERENCES / "delegation.md").read_text()
    assert_rule(delegation, "concurrent writer", "own worktree", "exclusive write scope", "serialize writers")
    assert_rule(delegation, "`uv run devkit worktree start|status|finish`", "documented Git procedure")
    assert_rule(delegation, "shared glue", "only after that task returns")
    assert_rule(delegation, "emulated host", "claim no native isolation")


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
    assert_rule((SKILL / "SKILL.md").read_text(), "lands only green")


@pytest.mark.contract("CAP-DLV-adaptive-development#truthful-verification")
def test_combined_pass_is_never_inferred_from_task_passes() -> None:
    tiers = (REFERENCES / "tiers.md").read_text()
    assert_rule(tiers, "exact checked commit", "commands", "outcomes", "unreached scope", "never infer a combined pass")
    assert_rule((BUNDLE / "AGENTS.md").read_text(), "unverified")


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
    assert_rule(context, "`uv run devkit adaptive boundary list`", "every recorded task is interrupted")
    assert_rule(context, "sdd adoption", "`sdd-baseline`", "effective approach stays adaptive-dev")
    assert_rule(context, "never activate sdd")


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
