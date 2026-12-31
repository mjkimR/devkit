"""Real adaptive-dev kernel asset selection, projection and project-context ownership."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
import yaml
from devkit_dist.features.distribution.models.errors import SelectionError
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.context import GetContext
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
BUNDLE = PACKAGE / "src/devkit_spec/bundles/development/bundle"
ESSENTIAL_SUBAGENTS = (
    PACKAGE.parents[1] / "bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents"
)
ADAPTIVE_ASSETS = {"adaptive-dev", "steer", "current-context-template", "adaptive-roles"}
SDD_SUBAGENTS = {"decomposer", "development-worker", "git-operator", "planning-worker", "triage"}
# Kernel role -> the essential bundle generic subagent it runs on.
KERNEL_ROLES = {
    "planner": "role-worker",
    "implementer": "implementer",
    "reviewer": "reviewer",
    "documenter": "implementer",
    "clarifier": "role-worker",
    "lead": "role-worker",
}
REMOVED_ASSETS = {
    "swarm-planner",
    "swarm-worker",
    "swarm-verifier",
    "product-clarifier",
    "product-researcher",
    "usage-reviewer",
    "adaptive-import",
    "agent-asset-conversion",
}
REMOVED_PATHS = (
    "adaptive/subagents",
    "adaptive/playbooks",
    "skills/adaptive-import",
    "skills/adaptive-dev/roles",
    "skills/adaptive-dev/references/orchestration.md",
)
SKILL = BUNDLE / "skills/adaptive-dev"
REFERENCE_FIRST = ".devkit/managed/development/context/reference-first.md"


def _installed() -> list[InstalledBundle]:
    bundle = load_bundle(BUNDLE)
    return [InstalledBundle("devkit-development", bundle.version, bundle)]


def _frontmatter(path: Path) -> dict[str, str]:
    return yaml.safe_load(path.read_text().split("---\n", 2)[1])


def _source_files(source: str) -> set[str]:
    root = BUNDLE / source
    if root.is_file():
        return {source}
    return {path.relative_to(BUNDLE).as_posix() for path in root.rglob("*") if path.is_file()}


def _adaptive_files() -> set[Path]:
    sources = (
        "adaptive",
        "skills/adaptive-dev",
        "skills/steer",
        "context/adaptive-dev.md",
        "context/reference-first.md",
        "context/settled-decisions.md",
        "context/shared-code.md",
        "context/project-steering.md",
        "guidance",
        "AGENTS.md",
        "bundle.toml",
    )
    return {BUNDLE / path for source in sources for path in _source_files(source)}


def test_adaptive_dev_requires_explicit_selection(tmp_path: Path) -> None:
    update_config(tmp_path, agents=["codex"])
    sync_project(tmp_path, _installed())
    assert not (tmp_path / ".devkit/managed/development").exists()
    assert not (tmp_path / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert not (tmp_path / ".devkit/adaptive-dev.md").exists()
    assert not (tmp_path / ".agents/skills/spec/SKILL.md").exists()
    assert not load_bundle(BUNDLE).auto_select


@pytest.mark.contract("CAP-DLV-adaptive-development#kernel-selection")
def test_core_is_the_only_declared_preset_and_contains_both_approaches() -> None:
    bundle = load_bundle(BUNDLE)
    assert set(bundle.presets) == {"core"}
    kinds = {asset.id: asset.kind for asset in bundle.assets}
    assert set(bundle.presets["core"]) == set(kinds)
    assert REMOVED_ASSETS.isdisjoint(kinds)
    assert {key: kinds[key] for key in ADAPTIVE_ASSETS} == {
        "adaptive-dev": "skill",
        "steer": "skill",
        "current-context-template": "document",
        "adaptive-roles": "document",
    }
    assert kinds["spec"] == "skill"
    assert kinds["roles"] == kinds["context"] == "document"
    assert {key for key, kind in kinds.items() if kind == "guidance"} == {"development-pointer"}
    assert {key for key, kind in kinds.items() if kind == "subagent"} == SDD_SUBAGENTS
    manifest = (BUNDLE / "bundle.toml").read_text()
    for removed in (*REMOVED_ASSETS, "[presets.agents]", "[presets.import]"):
        assert removed not in manifest, removed


def test_removed_sources_are_gone_from_the_bundle() -> None:
    """AC-02: the Adaptive subagents, playbook, import skill, skill-local overlays and orchestration reference are deleted."""
    for relative in REMOVED_PATHS:
        assert not (BUNDLE / relative).exists(), relative
    assert {path.name for path in (BUNDLE / "adaptive/roles").iterdir()} == {f"{role}.md" for role in KERNEL_ROLES}


@pytest.mark.contract("CAP-HARN-agent-guidance#reference-first")
def test_both_approaches_route_uncertain_methods_to_the_installed_reference(synced_template: Path) -> None:
    constitution = GetContext().execute(synced_template, "development").constitution
    assert constitution
    assert_rule(constitution, "experiment resolves uncertainty", "choose a method", "test verifies expected behavior")
    assert_rule(
        constitution,
        "SDD and Adaptive",
        "method is uncertain",
        REFERENCE_FIRST,
        "Host or delegate",
        "during implementation",
        "before starting or delegating an optional experiment",
    )
    guidance = (synced_template / REFERENCE_FIRST).read_text()
    assert_rule(guidance, "clear change", "implement and verify", "without research or an experiment")
    assert_rule(guidance, "requested experiments", "tests", "required verification", "whether or not a reference")


@pytest.mark.contract("CAP-HARN-agent-guidance#reference-first")
@pytest.mark.contract("CAP-DLV-adaptive-development#local-prediction")
@pytest.mark.contract("CAP-DLV-adaptive-development#reuse-eligibility")
def test_installed_guidance_reserves_optional_experiments_for_open_choices(synced_template: Path) -> None:
    guidance = (synced_template / REFERENCE_FIRST).read_text()
    assert_rule(guidance, "only local conditions", "directly to local evidence")
    assert_rule(guidance, "before an optional experiment", "prefer", "reliable external reference", "best suited")
    assert_rule(guidance, "open-source", "question", "community", "papers")
    assert_rule(guidance, "public search terms", "private inputs", "project details local")
    assert_rule(guidance, "date or revision", "operating conditions", "local prediction")
    assert_rule(guidance, "access fails", "continue with local evidence")
    assert_rule(guidance, "settles the choice", "stop searching", "without a speculative experiment")
    assert_rule(guidance, "licence obligations", "authorization", "exclude reuse")
    assert_rule(guidance, "reuse existing observations", "brief", "reuse applicable evidence")
    assert_rule(guidance, "weak", "conflicting", "unavailable", "local question", "observation alone")
    assert_rule(guidance, "skip an optional experiment", "unless", "could change the next action")
    assert_rule(guidance, "cheapest authorized experiment", "distinguishes", "alternatives")
    assert_rule(guidance, "stop once", "selects the next action")


@pytest.mark.contract("CAP-DLV-adaptive-development#kernel-selection")
def test_kernel_selection_deploys_entry_roles_template_and_pointer_without_seeding(tmp_path: Path) -> None:
    """AC-01: both skills with their references, the six role files, the template and the pointer."""
    update_config(tmp_path, agents=["codex", "claude-code", "antigravity"], presets={"development": ["core"]})
    sync_project(tmp_path, _installed())
    managed = tmp_path / ".devkit/managed/development"
    deployed = {path.relative_to(managed).as_posix() for path in managed.rglob("*") if path.is_file()}
    expected = (
        _source_files("skills/adaptive-dev")
        | _source_files("skills/steer")
        | _source_files("adaptive/roles")
        | {
            "adaptive/templates/current-context.md",
            "guidance/development-pointer.md",
            "AGENTS.md",
            "bundle.toml",
            "context/adaptive-dev.md",
            "context/reference-first.md",
            "context/settled-decisions.md",
            "context/shared-code.md",
            "context/project-steering.md",
        }
    )
    assert {
        path
        for path in deployed
        if path.startswith(("skills/adaptive-dev/", "skills/steer/", "adaptive/", "guidance/"))
        or path
        in {
            "AGENTS.md",
            "bundle.toml",
            "context/adaptive-dev.md",
            "context/reference-first.md",
            "context/settled-decisions.md",
            "context/shared-code.md",
            "context/project-steering.md",
        }
    } == expected
    assert (managed / "roles/implementer.md").read_bytes() != (managed / "adaptive/roles/implementer.md").read_bytes()
    assert (managed / "skills/spec/SKILL.md").is_file()
    # Sync renders the skill entry and the manifest; every reference, role file and the template land byte for byte.
    for relative in expected - {"skills/adaptive-dev/SKILL.md", "skills/steer/SKILL.md", "bundle.toml", "AGENTS.md"}:
        assert (managed / relative).read_bytes() == (BUNDLE / relative).read_bytes(), relative
    for role in KERNEL_ROLES:
        assert (managed / f"adaptive/roles/{role}.md").is_file()
    for projection in (".agents/skills/adaptive-dev", ".claude/skills/adaptive-dev"):
        projected = {
            path.relative_to(tmp_path / projection).as_posix()
            for path in (tmp_path / projection).rglob("*")
            if path.is_file()
        }
        assert projected == {path.removeprefix("skills/adaptive-dev/") for path in _source_files("skills/adaptive-dev")}
        entry = tmp_path / projection
        control = entry.parent / "steer/SKILL.md"
        assert control.is_file()
        for router in (entry / "SKILL.md", control):
            for link in re.findall(r"\]\(([^)#]+)", router.read_text()):
                assert (router.parent / link).is_file(), link
        impact = "references/choice-impact.md"
        assert_rule((entry / "SKILL.md").read_text(), f"]({impact})", "when asked", "evidence challenges")
        resume = (entry / "references/current-context.md").read_text().split("## Resume")[1].split("## Recovery")[0]
        assert_rule(resume, "challenged premise", "](choice-impact.md)", "after these checks")
        procedure = (entry / impact).read_text()
        assert_rule(procedure, "current choice", "explicitly depends", "cite the choice and premise")
        assert_rule(procedure, "sources examined", "coverage gaps", "zero confirmed")
        assert_rule(procedure, "decisions, records, work status and queues unchanged")
        reference = "references/evidence-and-iteration.md"
        assert_rule((entry / "SKILL.md").read_text(), f"]({reference})", "before research", "implementation")
        evidence = (entry / reference).read_text()
        assert_rule(evidence, "working result falls short", "revisit the method", REFERENCE_FIRST)
        assert_rule(evidence, "strongest verified result", "recoverable revision", "stop condition")
        assert_rule(evidence, "complete outputs", "skipped required work", "displaced costs")
        assert_rule(evidence, "stop condition", "eligible incumbent", "tie", "inconclusive comparison")
        assert_rule(evidence, "retained version", "rerun instructions", "usage is blocked")
        assert_rule(evidence, "counterexample", "retry condition", "user edits")
    # Only the SDD component projects subagents.
    for agents in (".codex/agents", ".claude/agents", ".agents/agents"):
        directory = tmp_path / agents
        assert {path.stem for path in directory.glob("*") if path.is_file()} <= SDD_SUBAGENTS
    assert not (tmp_path / ".agents/skills/adaptive-dev/roles").exists()
    pointer = (tmp_path / "AGENTS.md").read_text()
    assert_rule(
        pointer,
        "`/adaptive-dev`",
        "`/spec`",
        '`{"mode":"new","task_id":"<id>"}` to `uv run devkit config task-approach`',
        "original evidence",
        "resume",
        "get-context development",
        "prerequisites",
    )
    guidance = (BUNDLE / "guidance/development-pointer.md").read_text()
    assert len(guidance.encode()) <= 300 and len(guidance.splitlines()) == 1
    assert "config show" not in guidance
    brief = (tmp_path / ".agents/skills/adaptive-dev/references/delegation.md").read_text().split("## Brief")[1]
    assert_rule(brief, "example", "`<project>`", "edit only", "another writer edits", "return the changed paths")
    assert not (tmp_path / ".devkit/adaptive-dev.md").exists()
    assert not (tmp_path / "docs").exists()
    assert not (tmp_path / "specs").exists()
    assert not (tmp_path / ".devkit/managed/spec").exists()


@pytest.mark.parametrize("preset", ["agents", "import", "spec", "adaptive-dev"])
def test_removed_presets_are_refused(tmp_path: Path, preset: str) -> None:
    """AC-02: the `agents` and `import` presets no longer exist."""
    update_config(tmp_path, agents=["codex"], presets={"development": [preset]})
    with pytest.raises(SelectionError):
        sync_project(tmp_path, _installed())
    assert not (tmp_path / ".devkit/managed/development").exists()


@pytest.mark.contract("CAP-DLV-adaptive-development#kernel-roles")
@pytest.mark.parametrize(("role", "base"), KERNEL_ROLES.items())
def test_kernel_role_file_names_its_generic_base_and_reads_overlays_after_itself(role: str, base: str) -> None:
    """AC-17: each kernel role names its generic base and tells the child to read the brief's overlays after it."""
    path = BUNDLE / f"adaptive/roles/{role}.md"
    assert _frontmatter(path) == {"role": role, "subagent": base, "skill": "adaptive-dev"}
    assert _frontmatter(ESSENTIAL_SUBAGENTS / f"{base}.md")["role"] == base
    text = path.read_text()
    assert_rule(text, "after this file", "extension overlays the brief lists", "in order", "none widens it")
    assert_rule(text, "narrows the assignment only", "no tool, write or Git authority")


@pytest.mark.contract("CAP-DLV-adaptive-development#host-discretion")
@pytest.mark.parametrize("role", [role for role in KERNEL_ROLES if role != "lead"])
def test_kernel_roles_leave_delegation_and_contact_to_the_brief(role: str) -> None:
    text = (BUNDLE / f"adaptive/roles/{role}.md").read_text()
    assert_rule(text, "return to the agent that started you", "delegate or contact another role only where the brief")
    assert_rule(text, "another task's output", "`needs_input`")
    assert_rule(text, "unless the brief hands it over", "leave `.devkit/adaptive-dev.md` to the host")


@pytest.mark.contract("CAP-DLV-adaptive-development#host-discretion")
def test_a_lead_chooses_its_own_orchestration_within_its_paths() -> None:
    lead = (BUNDLE / "adaptive/roles/lead.md").read_text()
    assert_rule(lead, "every write", "your subagents'", "paths the brief assigns", "stop and report")
    assert_rule(lead, "commit only when the brief allows it")
    assert_rule(lead, "choose the pattern, the subagents and their number", "whose limits bind you too")
    assert "`../../skills/adaptive-dev/references/delegation.md`" in lead
    assert (BUNDLE / "adaptive/roles/../../skills/adaptive-dev/references/delegation.md").is_file()
    assert_rule(lead, "note HEAD, `git status` and `git diff`", "HEAD moved only by commits you expected")
    assert_rule(lead, "compare the actual changes", "assigned paths", "other tasks in the worktree")
    assert_rule(lead, "checks the brief lists on the combined result")
    assert_rule(lead, "wait for every subagent you started")
    assert "start no other lead" not in lead.lower()


@pytest.mark.contract("CAP-DLV-adaptive-development#role-boundaries")
def test_kernel_roles_narrow_git_authority_to_the_brief() -> None:
    assert_rule((BUNDLE / "adaptive/roles/planner.md").read_text(), "edit, stage and commit nothing")
    assert_rule((BUNDLE / "adaptive/roles/clarifier.md").read_text(), "edit, stage and commit nothing")
    assert_rule((BUNDLE / "adaptive/roles/reviewer.md").read_text(), "modify, stage and commit nothing", "probe path")
    implementer = (BUNDLE / "adaptive/roles/implementer.md").read_text()
    assert_rule(implementer, "literal write scope", "stop and report the path")
    assert_rule(implementer, "commit only when the brief grants commit authority")
    assert_rule(implementer, "host-only")
    assert_rule(
        (BUNDLE / "adaptive/roles/documenter.md").read_text(), "commit only when the brief grants commit authority"
    )


@pytest.mark.contract("CAP-DLV-adaptive-development#kernel-roles")
def test_reviewer_checks_returns_against_governing_documents_and_overlays() -> None:
    reviewer = (BUNDLE / "adaptive/roles/reviewer.md").read_text()
    assert_rule(reviewer, "governing documents", "extension overlays")
    assert_rule(reviewer, "correctness", "regressions", "caller compatibility", "failure handling")
    assert_rule(reviewer, "unproven concern", "hypothesis")
    planner = (BUNDLE / "adaptive/roles/planner.md").read_text()
    assert_rule(planner, "governing documents", "report a partition that conflicts")
    assert_rule(planner, "suitable role", "paths it edits", "`none`", "completion evidence")


@pytest.mark.contract("CAP-DLV-adaptive-development#host-discretion")
def test_no_adaptive_text_fixes_the_orchestration() -> None:
    context = (BUNDLE / "context/adaptive-dev.md").read_text()
    assert_rule(context, "whatever orchestration you judge best", "only fixed limits", "`references/delegation.md`")
    assert_rule(context, "`.devkit/managed/essential/orchestration.md` is stricter", "follow this approach")
    assert_rule((SKILL / "SKILL.md").read_text(), "you are the host", "choose the orchestration", "only fixed limits")
    for path in _adaptive_files():
        text = path.read_text()
        for removed_clause in (
            "at most two child levels",
            "remaining depth",
            "Host-wide allowance",
            "role leads",
            "devkit adaptive assignment",
            "swarm-",
            # ADR-adaptive-host-discretion: requirements on how the Host works stay retired.
            "Hub-only",
            "never delegate",
            "Never delegate",
            "its own worktree and one",
            "serialize writers",
            "lands only green",
            "one independent `reviewer` pass",
            "Only `/steer resume`",
            "fresh checkout",
            "never fall back",
        ):
            assert removed_clause not in text, (path, removed_clause)


@pytest.mark.contract("CAP-DLV-adaptive-development#context-preservation")
def test_reselection_preserves_project_owned_context_and_settings(tmp_path: Path) -> None:
    update_config(tmp_path, agents=["codex"], presets={"development": ["core"]})
    config = tmp_path / ".devkit/config.toml"
    config.write_text(config.read_text() + '\n[presentation]\nlanguage = "ko"\n')
    context = tmp_path / ".devkit/adaptive-dev.md"
    context.write_bytes(b"# Household list\nCurrent decision: keep offline use.\nUnverified: two-user merge.\n")
    expected = context.read_bytes()
    roadmap = tmp_path / "docs/reference/materials/initial-roadmap.md"
    roadmap.parent.mkdir(parents=True)
    roadmap.write_text("# Proposed roadmap\nUnknown: shared edit frequency.\n")
    expected_roadmap = roadmap.read_bytes()
    sync_project(tmp_path, _installed())
    update_config(tmp_path, opt_out=["development"])
    sync_project(tmp_path, _installed())
    assert not (tmp_path / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert not (tmp_path / ".devkit/managed/development/adaptive/roles/implementer.md").exists()
    update_config(tmp_path, presets={"development": ["core"]})
    sync_project(tmp_path, _installed())
    assert context.read_bytes() == expected
    assert roadmap.read_bytes() == expected_roadmap
    assert tomllib.loads(config.read_text())["presentation"]["language"] == "ko"


@pytest.mark.contract("CAP-DLV-adaptive-development#useful-alternatives")
def test_no_file_names_or_suggests_the_research_entry() -> None:  # SPEC-deep-research-bundle AC-09
    for path in _adaptive_files():
        if path.is_file():
            content = path.read_text()
            assert "incubate-research" not in content, path
            assert "deep-research" not in content, path

    def recommends(markdown: str) -> bool:
        """Whether one paragraph or list item proposes a research run. Other uses of the verbs pass."""
        entry = r"\bresearch\s+(?:run|entry|skill|session|command|bundle)\b|/[a-z-]*research\b"
        return any(
            re.search(r"\b(?:suggest|recommend|offer|propos)", block, re.IGNORECASE)
            and re.search(entry, block, re.IGNORECASE)
            for block in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.)\s)", markdown)
        )

    assert recommends("Suggest one, e.g. a separate\nresearch run.")
    assert recommends("When evidence is thin, a research run is a good suggestion.")
    assert not recommends("Treat informal suggestions as notes; keep research material.")
    assert not recommends("- Offer two options.\n- Report a research run.")
    for path in (SKILL / "SKILL.md", SKILL / "references/discovery.md"):
        assert not recommends(path.read_text()), path
    assert_rule((SKILL / "references/current-context.md").read_text(), "research material", "`MAT-<slug>`")


def test_guidance_is_self_contained_and_references_are_conditional() -> None:
    skill = SKILL / "SKILL.md"
    text = skill.read_text()
    references = set(re.findall(r"`(references/[a-z-]+\.md)`", text))
    assert references == {
        path.relative_to(skill.parent).as_posix() for path in (skill.parent / "references").glob("*.md")
    }
    assert references == {
        "references/steering.md",
        "references/choice-impact.md",
        "references/extensions.md",
        "references/delegation.md",
        "references/tiers.md",
        "references/batch-sequence.md",
        "references/competing-trials.md",
        "references/documents.md",
        "references/current-context.md",
        "references/discovery.md",
        "references/evidence-and-iteration.md",
    }
    for reference in references:
        assert any(reference in line and ("before" in line or "when" in line) for line in text.splitlines())
    for path in _adaptive_files():
        content = path.read_text()
        assert not re.search(r"\b(ADR|CAP|UC|US|ARCH|SPEC|MS|PROP|FB)-[a-z]", content), path
        assert len(path.read_bytes()) <= 12288, path
    assert "uv run devkit config task-approach" in text
    assert_rule((SKILL / "references/delegation.md").read_text(), "no SDD envelope")


@pytest.mark.contract(
    "CAP-DLV-adaptive-development#approach-inspection",
    "CAP-DLV-adaptive-development#inactive-entry",
)
def test_entry_checks_task_before_product_work() -> None:
    text = (SKILL / "SKILL.md").read_text()
    assert (
        text.index("Before product actions")
        < text.index("uv run devkit config task-approach")
        < text.index("## Procedure")
    )
    assert_rule(text, "explicit intake", '"/adaptive-dev"', "ordinary intake omit `entry`", "first successful")
    assert_rule(text, "continuation", "omit `entry`", "worktree", "every attributable task object")
    assert_rule(text, "exit 2", "policy errors first", "ARGUMENT_INVALID", "TASK_APPROACH_UNRESOLVED", "never retry")
    assert_rule(
        text,
        "exit 0",
        "`task.approach`",
        "`sdd`",
        "stop adaptive work",
        "same task",
        "ordinary new work",
        "conflicting continuation",
        "report the mismatch",
    )
    assert_rule(text, "refusal", "product files", "context", "configuration", "index", "branches", "history")
    assert_rule(text, "retire the ID", "failed final check", "cannot reactivate")
    assert_rule((SKILL / "references/delegation.md").read_text(), "unchanged `task`", "task_id", "approach", "origin")


@pytest.mark.contract("CAP-DLV-adaptive-development#one-name")
def test_bundle_and_skill_have_distinct_names() -> None:  # SPEC-rename-incubation-to-adaptive-dev AC-04
    assert load_bundle(BUNDLE).name == "development"
    for path in _adaptive_files():
        if path.is_file():
            assert "incubat" not in path.read_text().lower(), path
    skill = (SKILL / "SKILL.md").read_text()
    assert "name: adaptive-dev\n" in skill
    assert_rule(skill, "`uv run devkit get-context development`", "context/adaptive-dev.md")
    assert '`[development] approach = "adaptive-dev"`' not in skill
    pointer = (BUNDLE / "guidance/development-pointer.md").read_text()
    assert_rule(pointer, "`/adaptive-dev`", "`/spec`", "original evidence", "resume")
    assert "`.devkit/adaptive-dev.md`" in skill
    assert "assignment" not in pointer
    entry_points = tomllib.loads((PACKAGE / "pyproject.toml").read_text())["project"]["entry-points"]["devkit.bundles"]
    assert entry_points == {"development": "devkit_spec.bundles.development"}
    assert "incubation" not in entry_points


@pytest.mark.contract("CAP-DLV-adaptive-development#one-name")
def test_former_incubation_selection_is_refused(tmp_path: Path) -> None:  # SPEC-rename-incubation-to-adaptive-dev AC-04
    update_config(tmp_path, agents=["codex"], presets={"incubation": ["core"]})
    with pytest.raises(SelectionError) as raised:
        sync_project(tmp_path, _installed())
    assert raised.value.code == "SELECTION_INVALID"
    assert not (tmp_path / ".devkit/managed/development").exists()


@pytest.mark.contract("CAP-DLV-adaptive-development#independent-installation")
def test_distribution_declares_runtime_and_command_entrypoint() -> None:
    metadata = tomllib.loads((PACKAGE / "pyproject.toml").read_text())
    project = metadata["project"]
    sibling = tomllib.loads((PACKAGE.parents[1] / "packages/devkit-docs/pyproject.toml").read_text())["project"][
        "version"
    ]
    core = tomllib.loads((PACKAGE.parents[1] / "libs/devkit-core/pyproject.toml").read_text())["project"]["version"]
    dist = tomllib.loads((PACKAGE.parents[1] / "packages/devkit-dist/pyproject.toml").read_text())["project"]["version"]
    advisory = tomllib.loads((PACKAGE.parents[1] / "libs/devkit-advisory/pyproject.toml").read_text())["project"][
        "version"
    ]
    harness = tomllib.loads((PACKAGE.parents[1] / "packages/devkit-agt/pyproject.toml").read_text())["project"][
        "version"
    ]
    assert project["name"] == "devkit-development"
    assert set(project["dependencies"]) == {
        f"devkit-docs=={sibling}",
        f"devkit-agt=={harness}",
        "pyyaml>=6.0.1",
        f"devkit-core=={core}",
        f"devkit-dist=={dist}",
        f"devkit-advisory=={advisory}",
        "click>=8.1.7",
    }
    assert not any("devkit-spec" in requirement for requirement in project["dependencies"])
    assert project["entry-points"]["devkit.bundles"] == {"development": "devkit_spec.bundles.development"}
    assert project["entry-points"]["devkit.commands"] == {
        "adaptive": "devkit_adaptive.cli:cli",
        "spec": "devkit_spec.cli:cli",
    }


@pytest.mark.contract(
    "CAP-HARN-agent-guidance#planned-direction-reading",
    "CAP-HARN-agent-guidance#runtime-behavior-check",
)
def test_constitution_reads_planned_direction_as_intended() -> None:
    """SPEC-living-spec-guidance-cleanup AC-01: adaptive agents never read planned direction as live behavior."""
    assert_rule(
        (BUNDLE / "context/adaptive-dev.md").read_text(),
        "`[planned]` rule of a capability or invariant document",
        "`status: planned` document",
        "intended direction",
        "never as live behavior",
        "check the code",
        "entrypoints",
        "`uv run devkit docs list --file <path>`",
        "`uv run devkit docs show <ID>`",
    )


@pytest.mark.contract("CAP-HARN-agent-guidance#knowledge-cue")
@pytest.mark.contract("CAP-HARN-agent-guidance#evidence-and-adoption")
@pytest.mark.contract("CAP-HARN-agent-guidance#curation-beyond-scope")
@pytest.mark.contract("CAP-HARN-agent-guidance#retained-research-citation")
def test_installed_knowledge_guidance_keeps_method_and_role_limits(synced_template: Path) -> None:
    common = GetContext().execute(synced_template, "development").constitution
    assert common
    assert_rule(
        common,
        "In either approach",
        "term, symptom, method or pattern",
        "question open about an internal or external finding",
        "knowledge-usage",
        "get-context docs",
        "assignment and permissions",
    )
    assert_rule(
        common,
        "in either approach",
        "keep findings read-only",
        "investigation, comparison, experiment or diagnosis",
        "knowledge-writing",
        "only on explicit user request",
        "workflow explicitly enables automatic curation",
    )
    assert_rule(common, "authorized proposal", "assigned paths", "current iteration")
    assert_rule(
        common,
        "docs available",
        "before `rg`, grep or listing files",
        "--query",
        '"<neutral English rewrite>" --query "<distinct English alternative>"',
        "--kind knowledge --limit 5 --explain",
    )
    assert_rule(common, "prior observations or experiments", "this repository alone", "search Knowledge first")
    assert_rule(common, "settled questions", "direct checks of current state", "known addresses", "metadata")
    method = (synced_template / REFERENCE_FIRST).read_text()
    assert_rule(method, "skip the search", "local evidence", "installed version", "earlier observations", "step 2")
    assert_rule(method, "knowledge-usage", "Before broad file searches", "read scope")
    assert method.index("local evidence") < method.index("knowledge-usage")
    assert_rule(method, "observation, conditions and local prediction", "separate from project adoption")
    assert_rule(method, "retained research", "passage and supporting files", "committed revision")
    assert_rule(method, "local-only", "without citing or committing")
    assert_rule(method, "verified result or correction alone never triggers", "knowledge-writing")
    assert_rule(method, "knowledge-writing", "planning", "authorized proposal", "development", "assigned paths")
    assert_rule(method, "adaptive", "current iteration", "host's discretion")
    assert_rule(method, "exceeds scope", "proposed change, destination, passage and version limits")
    scout = (synced_template / ".devkit/managed/development/roles/scout.md").read_text()
    before, assignment = scout.split("6. Use external material only when")
    assert "knowledge-usage" not in before and "For early evidence, return now" in before
    assert_rule(assignment, "task_goal", "internal or authorized external findings", "knowledge-usage", "read scope")
    assert "--kind knowledge" not in before
    assert_rule(
        assignment,
        "Knowledge query",
        "--query",
        "distinct English alternative",
        "--kind knowledge",
        "before broad file searches",
    )
    assert_rule(assignment, "prior observations and experiments", "repository-only assignment", "knowledge-usage")
