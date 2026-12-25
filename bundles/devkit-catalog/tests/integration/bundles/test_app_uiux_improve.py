"""Opt-in app-uiux-improve deployment and its instruction boundaries (SPEC-uiux-improve-ooux-impeccable)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
BUNDLE = PACKAGE / "src/devkit_catalog/app_uiux_improve/bundle"
SKILL = BUNDLE / "skills/app-uiux-improve"
GUIDE = PACKAGE.parents[1] / "guides/bundles/app-uiux-improve.md"
ROLES = {"designer", "unconventional-designer", "reference-researcher", "critic"}
HOSTS = ["codex", "claude-code", "antigravity"]


def _installed() -> list[InstalledBundle]:
    bundle = load_bundle(BUNDLE)
    return [InstalledBundle("devkit-catalog", bundle.version, bundle)]


@pytest.mark.contract("CAP-DLV-uiux-improvement#opt-in-distribution", "CAP-DLV-uiux-improvement#explicit-invocation")
def test_explicit_selection_projects_local_roles_and_user_only_entry(tmp_path: Path) -> None:  # AC-07, AC-08
    update_config(tmp_path, agents=HOSTS)
    sync_project(tmp_path, _installed())
    assert not (tmp_path / ".devkit/managed/app-uiux-improve").exists()
    update_config(tmp_path, presets={"app-uiux-improve": ["core"]})
    sync_project(tmp_path, _installed())
    managed = tmp_path / ".devkit/managed/app-uiux-improve"
    assert {p.relative_to(managed).as_posix() for p in managed.rglob("*") if p.is_file()} == {
        "bundle.toml",
        "skills/app-uiux-improve/SKILL.md",
        "skills/app-uiux-improve/scripts/link-impeccable-context.sh",
        "skills/app-uiux-improve/references/orchestration.md",
        "skills/app-uiux-improve/references/impeccable-session.md",
        "skills/app-uiux-improve/references/context-links.md",
        "skills/app-uiux-improve/references/design-guidance.md",
        "skills/app-uiux-improve/references/impeccable-limits.md",
        *(f"skills/app-uiux-improve/roles/{role}.md" for role in ROLES),
    }
    shared = tmp_path / ".agents/skills/app-uiux-improve"
    claude = tmp_path / ".claude/skills/app-uiux-improve"
    assert (shared / "SKILL.md").read_bytes() == (SKILL / "SKILL.md").read_bytes()
    for projected in (shared, claude):
        assert (projected / "references/impeccable-limits.md").read_bytes() == (
            SKILL / "references/impeccable-limits.md"
        ).read_bytes()
    for projected in (managed / "skills/app-uiux-improve", shared, claude):
        assert (projected / "scripts/link-impeccable-context.sh").read_bytes() == (
            SKILL / "scripts/link-impeccable-context.sh"
        ).read_bytes()
    assert yaml.safe_load((shared / "agents/openai.yaml").read_text())["policy"]["allow_implicit_invocation"] is False
    assert yaml.safe_load((claude / "SKILL.md").read_text().split("---", 2)[1])["disable-model-invocation"] is True
    for role in ROLES:
        assert (shared / f"roles/{role}.md").is_file()
        assert (claude / f"roles/{role}.md").is_file()
        for directory, suffix in ((".codex/agents", "toml"), (".claude/agents", "md"), (".agents/agents", "md")):
            assert not (tmp_path / directory / f"{role}.{suffix}").exists()
    for absent in (
        "docs",
        "specs",
        ".devkit/managed/development",
        ".devkit/managed/deep-research",
        ".devkit/managed/adaptive-dev",
    ):
        assert not (tmp_path / absent).exists()
    # The distribution-owned bundle inventory may name the selection; no design guidance is added.
    guidance = (tmp_path / "AGENTS.md").read_text()
    assert all("app-uiux-improve" not in line or "Installed:" in line for line in guidance.splitlines())
    assert all(role not in guidance for role in ROLES)


@pytest.mark.contract("CAP-DLV-uiux-improvement#artifact-preservation")
def test_removal_preserves_user_artifacts_and_other_selected_assets(tmp_path: Path) -> None:  # AC-08
    other = load_bundle(PACKAGE / "src/devkit_catalog/command_design/bundle")
    installed = [*_installed(), InstalledBundle("devkit-catalog", other.version, other)]
    update_config(tmp_path, agents=HOSTS, presets={"app-uiux-improve": ["core"], "command-design": ["core"]})
    sync_project(tmp_path, installed)
    artifact = tmp_path / "design/flow.md"
    artifact.parent.mkdir()
    artifact.write_text("A user-owned flow sketch.\n")
    update_config(tmp_path, opt_out=["app-uiux-improve"])
    sync_project(tmp_path, installed)
    assert not (tmp_path / ".agents/skills/app-uiux-improve").exists()
    assert (tmp_path / ".devkit/managed/command-design").is_dir()
    assert artifact.read_text() == "A user-owned flow sketch.\n"
    update_config(tmp_path, presets={"app-uiux-improve": ["core"]})
    sync_project(tmp_path, installed)
    assert (tmp_path / ".agents/skills/app-uiux-improve/SKILL.md").is_file()
    assert artifact.read_text() == "A user-owned flow sketch.\n"


def test_installed_text_is_self_contained_and_links_only_conditional_references() -> None:  # AC-08
    text = (SKILL / "SKILL.md").read_text()
    linked = set(re.findall(r"`(references/[a-z-]+\.md)`", text))
    assert linked == {p.relative_to(SKILL).as_posix() for p in (SKILL / "references").glob("*.md")}
    for name in linked:
        assert any(name in line and ("when" in line.lower() or "before" in line.lower()) for line in text.splitlines())
    orchestration = (SKILL / "references/orchestration.md").read_text()
    assert set(re.findall(r"`roles/([a-z-]+)\.md`", orchestration)) == ROLES
    # The entry selects the Impeccable reference directly, even when no local role runs.
    assert_rule(text, "read `references/impeccable-session.md` before delegating to Impeccable")
    assert "impeccable-session.md" not in orchestration
    assert "## Impeccable session" not in orchestration
    for path in SKILL.rglob("*.md"):
        content = path.read_text()
        assert not re.search(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MAT|FB)-[A-Za-z0-9]", content), path
        assert len(path.read_bytes()) <= 12288, path
    for role in ROLES:
        assert not (SKILL / f"roles/{role}.md").read_text().startswith("---")


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#narrower-request",
    "CAP-DLV-uiux-improvement#optional-perspectives",
    "CAP-DLV-uiux-improvement#role-packet",
    "CAP-DLV-uiux-improvement#independent-context",
    "CAP-DLV-uiux-improvement#role-authority",
    "CAP-DLV-uiux-improvement#qualified-completion",
)
def test_entry_preserves_improvement_scope_and_consumer_authority() -> None:  # AC-01, AC-09
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(skill, "review-only", "findings", "no product edits")
    assert_rule(skill, "consumer workflow", "steps that precede implementation", "before product edits")
    assert_rule(
        skill, "normal improvement request", "changed interface or flow", "verification status", "selected route"
    )
    assert_rule(skill, "actually checked", "material limits")
    assert_rule(skill, "no commit", "integration", "publication permission")
    assert_rule(skill, "do not require", "fixed cast", "alternative count", "comparative-effectiveness experiment")
    orchestration = (SKILL / "references/orchestration.md").read_text()
    assert_rule(orchestration, "directory containing the invoked `SKILL.md`", "not the working")
    assert_rule(orchestration, "fresh context without parent conversation inheritance")
    assert_rule(orchestration, "fresh children are unavailable", "inline", "not independent contexts")
    assert_rule(orchestration, "keep peer conclusions out", "first-pass payloads")
    # AC-05 of SPEC-lightweight-general-subagent: subagent type per assignment, no runtime fallback.
    assert_rule(orchestration, "interacts with a running UI", "`general-purpose`", "outside `role-worker`")
    assert_rule(orchestration, "`role-worker` subagent for every other assignment")
    assert_rule(
        orchestration, "`role-worker` is unavailable", "stop that delegation", "its cause", "never spawn another"
    )
    assert "general subagent with" not in orchestration
    assert_rule(orchestration, "failed or missing role", "no findings")
    assert_rule(orchestration, "role file in allowed reads", "absolute path, URL or attachment ID", "baseline build")
    example = orchestration.split("Example assignment:", 1)[1]
    assert_rule(example, "attachments calendar-empty and calendar-conflict", "build a1b2c3d", "only the role")
    critic = (SKILL / "roles/critic.md").read_text()
    assert_rule(critic, "zero findings", "none are supported")
    assert_rule(critic, "requested improvement", "unwanted work or prerequisites")
    for role in ROLES:
        text = (SKILL / f"roles/{role}.md").read_text()
        assert_rule(text, "index", "HEAD unchanged")
        assert "retained files" in text


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#consumer-authority",
    "CAP-DLV-uiux-improvement#task-route-choice",
    "CAP-DLV-uiux-improvement#scope-growth",
    "CAP-DLV-uiux-improvement#git-effects",
)
def test_task_route_approval_is_explicit_reused_and_bounded() -> None:  # SPEC-uiux-improve-run-model AC-01..08
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(
        skill, "runs outside", "development workflow", "process guidelines", "explicit approval", "before product edits"
    )
    assert_rule(skill, "reuse an exact route", "do not ask twice", "without an answer", "wait before dependent edits")
    assert_rule(skill, "silence selects no route", "review-only", "no route approval")
    assert_rule(skill, "configured development approach unchanged", "selection or invocation", "no workflow policy")
    assert_rule(skill, "outside-workflow route", "without creating workflow-specific records")
    assert_rule(skill, "both routes", "product constraints", "host permissions", "without another access route")
    assert_rule(skill, "beyond the approved goal", "user constraint", "new user decision", "in-goal file addition")
    assert_rule(
        skill, "no mandatory independent", "review required by the selected consumer workflow", "whether it ran"
    )
    assert_rule(
        skill, "selected route", "before/after interface verification", "applicable project checks", "material limits"
    )
    assert_rule(
        skill, "stale consumer", "affected statement", "separate documentation task", "edit none", "separate request"
    )
    assert_rule(
        skill,
        "reuse current authority",
        "ask once",
        "named remaining commit, integration or publication",
        "before acting",
    )
    assert_rule(skill, "route approval alone grants none")
    session = (SKILL / "references/impeccable-session.md").read_text()
    assert_rule(session, "outside-workflow route already explicitly approved", "same brief and acceptance boundaries")
    assert_rule(session, "listed product files", "selected route")
    assert_rule(session, "user-requested change", "selected route", "exact Git authority")
    guide = GUIDE.read_text()
    assert_rule(
        guide, "explicit task approval", "choice to follow that workflow", "without an answer", "dependent edits wait"
    )
    assert_rule(guide, "required reviews", "outside route", "applicable project checks", "before/after verification")


@pytest.mark.contract("CAP-DLV-uiux-improvement#goal-driven-improvement")
def test_framing_is_proportionate_and_reads_ooux_documents_only_where_present() -> None:  # AC-01, AC-10
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(skill, "local change", "without an ORCA pass")
    assert_rule(skill, "adds, merges or reorders views or flows", "objects", "relationships", "CTAs", "attributes")
    assert_rule(skill, "review-only", "lens", "no product edits")
    assert_rule(skill, "OOUX documents", "only where they exist", "edit none", "stale")
    guidance = (SKILL / "references/design-guidance.md").read_text()
    assert_rule(guidance, "skip it for a local change")
    assert_rule(guidance, "domain nouns", "not widgets")
    assert_rule(guidance, "`docs/reference/background/glossary.md`")
    assert_rule(guidance, "`docs/reference/background/ux-objects.md`")
    assert_rule(guidance, "`docs/behavior/ux/<area>/`")
    assert_rule(guidance, "optional project convention", "if none exist, frame in conversation")
    assert_rule(guidance, "never write these files", "report each one the change made stale")
    assert_rule(guidance, "example", "customer", "invoice", "relationship", "ctas", "attributes", "states")
    assert_rule(guidance, "readable contrast")
    assert_rule(guidance, "consistent scale")
    assert_rule(guidance, "decorative gradient", "nested container", "purpose")
    assert_rule(guidance, "empty, loading, error and success states")
    assert_rule(guidance, "copies none of its text")
    assert_rule(guidance, "license", "retain required attribution")
    # The source list lives in the human guide; the agent-read guidance keeps only the originality statement.
    guide = GUIDE.read_text()
    assert_rule(guide, "written originally", "not copied instructions or evidence of effectiveness")
    for source in ("agency-agents", "github.com/pbakaus/impeccable", "object-oriented ux", "claude-cookbooks"):
        assert source in guide.lower()
    for path in SKILL.rglob("*.md"):
        text = path.read_text().lower()
        assert "namespace" not in text, path
        assert not re.search(r"spec-sync|living spec|sdd\b", text), path


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#user-selected-delegation",
    "CAP-DLV-uiux-improvement#session-brief-and-routing",
    "CAP-DLV-uiux-improvement#coordinator-acceptance",
    "CAP-DLV-uiux-improvement#host-limits",
)
def test_impeccable_delegation_is_selected_briefed_routed_and_accepted() -> None:  # AC-02, AC-03, AC-04, AC-06, AC-09
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(skill, "impeccable only after the user selects it", "without that selection, work inline")
    assert_rule(skill, "asking whether to use it selects nothing")
    assert_rule(
        skill,
        "does not say whether to use impeccable",
        "first question round",
        "appears installed",
        "review-only and small requests",
        "already decides",
    )
    assert_rule(skill, "silence selects no route and no impeccable track")
    assert_rule(skill, "user chose the consumer workflow", "before product edits", "steps that precede implementation")
    assert_rule(skill, "make no product edits until the session returns", "recorded base")
    assert_rule(skill, "delegated impeccable session", "no commit, integration or publication permission")
    session = (SKILL / "references/impeccable-session.md").read_text()
    # Selection and availability (AC-04).
    assert_rule(session, "not selected impeccable", "neither start a session nor load or invoke", "work inline")
    # The upfront question lives only in SKILL.md step 1 (asserted above); the session reference does not repeat it.
    assert "first question round" not in session
    assert_rule(session, "hook", "consumer check evidence")
    assert_rule(
        session,
        "`npx impeccable install`",
        "`/plugin marketplace add pbakaus/impeccable`",
        "manual copy",
        "`skills/impeccable`",
        "install only on the user's request",
        "needs no prompt answers",
        "hand the user the exact command",
        "continue inline",
    )
    # Workflow first and the brief (AC-02).
    assert_rule(session, "selected the consumer workflow", "steps that precede implementation before delegating")
    assert_rule(session, "framing result", "ooux documents by path", "read-only", "conversation framing")
    assert_rule(session, "drafts or specifications", "by path, read-only")
    assert_rule(session, "absolute working directory", "recorded base", "head", "content hashes")
    assert_rule(session, "edit list", "product files the session may edit")
    assert_rule(session, "data schema", "business logic", "dependencies", "the ooux documents", "uncommitted")
    assert_rule(session, "`product.md` or `design.md` only on the user's explicit direction")
    assert_rule(session, "stop condition", "expected return", "detector", "degraded coverage", "blockers")
    # Original routing restriction is partially superseded by the confirmed relay contract.
    assert_rule(session, "fresh child", "refine existing surfaces without user answers", "`polish`", "`audit`")
    assert_rule(session, "never answers an upstream question on the user's behalf")
    assert_rule(session, "move the command to a session the user operates")
    assert_rule(session, "exclude `live`", "sandbox or approvals")
    assert_rule(session, "make no product edits until the session returns")
    # Acceptance (AC-06, AC-10).
    assert_rule(session, "compare the working directory with the recorded base")
    assert_rule(session, "outside the edit list", "without reverting or deleting", "accepted work")
    assert_rule(session, "head moved", "base is missing", "unverifiable", "limited")
    # Stale-document reporting lives in SKILL.md step 9; the session's acceptance does not repeat it.
    assert_rule(skill, "stale consumer", "affected statement", "documentation process", "edit none", "separate request")
    assert_rule(skill, "impeccable track", '`references/impeccable-session.md` "accept the return"')
    assert "made stale" not in session


@pytest.mark.contract("CAP-DLV-uiux-improvement#session-brief-and-routing")
def test_interactive_relay_requires_native_capabilities_and_every_user_answer() -> None:  # AC-01..06
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(skill, "interactive work", "every user-confirmed answer", "same child", "user-operated session")
    session = (SKILL / "references/impeccable-session.md").read_text()
    assert_rule(session, "native loading and same-child continuation", "actual host/project")
    assert_rule(session, "documentation", "inherited skill names", "cache reads prove neither")
    assert_rule(session, "unavailable or unverified", "their own impeccable session")
    assert_rule(session, "phase 1", "only inspects and drafts", "no retained-file, product, index or head writes")
    assert_rule(session, "complete", "question packet", "identifiers", "source path/passage", "pre-fill")
    assert_rule(session, "confirm every answer", "every pre-fill", "explicit whole-packet")
    assert_rule(session, "silence, omitted answers and gaps-only confirmation are not")
    assert_rule(session, "preserve confirmed answers")
    assert_rule(session, "resume the same child", "confirmed packet", "same brief/base")
    assert_rule(session, "recheck relevant source facts", "refresh the packet", "confirm affected answers")
    assert_rule(session, "additional questions before dependent writes", "lost continuation", "never reconstruct")
    assert_rule(session, "`shape` and `critique`", "nested-role capabilities", "inline work cannot claim")
    # Existing context-file and writer permissions remain authoritative after answer confirmation.
    assert_rule(session, "`product.md` or `design.md` only on the user's explicit direction")
    assert_rule(session, "index, head and commits unchanged")
    assert_rule(session, "make no product edits until the session returns")


@pytest.mark.contract("CAP-DLV-uiux-improvement#host-limits", "CAP-DLV-uiux-improvement#session-brief-and-routing")
def test_relay_failure_reporting_preserves_authority_and_honest_coverage() -> None:  # AC-03, AC-07..08
    session = (SKILL / "references/impeccable-session.md").read_text()
    assert_rule(session, "observed current-project plugin enablement", "native availability", "blocker")
    assert_rule(session, "plugin cache reads are not a loading route", "enablement only on the user's setup request")
    assert_rule(session, "answer-free child meeting a question stops dependent writes")
    assert_rule(session, "partial execution", "recorded base", "without blindly replaying", "reverting consumer files")
    guide = GUIDE.read_text()
    assert_rule(guide, "every answer", "whole visible packet")
    assert_rule(guide, "omitted answers", "lost continuation")
    assert_rule(
        guide, "current-project plugin enablement", "native skill availability", "do not load plugin-cache files"
    )
    assert_rule(guide, "native plugin loading", "claude code and codex remain unverified", "per-run observations")


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#consumer-context-files", "CAP-DLV-uiux-improvement#user-requested-setup-and-cleanup"
)
def test_project_files_setup_and_cleanup_follow_the_users_request() -> None:  # AC-05
    session = (SKILL / "references/impeccable-session.md").read_text()
    assert_rule(session, "`product.md`, `design.md`", "consumer-owned", "report", "project files and git")
    assert_rule(session, "ooux reference section", "by path", "copy none of their content")
    assert_rule(session, "on the user's request", "not on your own initiative")
    assert_rule(session, "ignore entries", "confined to `.impeccable/` paths", "after showing the user the exact")
    assert_rule(session, "remove impeccable runtime or session output the user names")
    assert_rule(session, "out of any cleanup", "only on the user's explicit direction")
    assert_rule(session, "user-requested change", "selected route", "host's approvals")
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(skill, "install impeccable", "ignore entries", "`product.md` or `design.md`", "user's request")
    assert_rule(
        skill,
        "user asks you to install impeccable",
        "ignore entries",
        "remove impeccable output",
        "`product.md` reference section",
        "read `references/impeccable-session.md` before acting",
    )


GUIDE_SECTIONS = (
    "What it is for",
    "One-time setup",
    "Per-task flow",
    "Launch routes",
    "What the coordinator does and does not do",
    "OOUX document linkage",
    "Opt-in setup and cleanup",
    "Troubleshooting",
)


@pytest.mark.contract("CAP-DLV-uiux-improvement#opt-in-distribution")
def test_usage_guide_stays_a_human_document_outside_agent_assets(tmp_path: Path) -> None:  # AC-11
    assert not (BUNDLE / "README.md").exists()
    text = GUIDE.read_text()
    headings = re.findall(r"^## \d+\. (.+)$", text, flags=re.MULTILINE)
    assert headings == list(GUIDE_SECTIONS)
    assert not re.search(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]", text)
    for route in ("`npx impeccable install`", "`/plugin marketplace add pbakaus/impeccable`", "`skills/impeccable`"):
        assert route in text
    catalog = (PACKAGE / "README.md").read_text()
    assert "(../../guides/bundles/app-uiux-improve.md)" in catalog
    # No agent-read bundle file points at the human guide; a pointer to Impeccable's README stays allowed.
    own_guide = re.compile(
        r"guides/bundles|app-uiux-improve\.md|\.\./README\.md|bundle/README\.md|\(README\.md\)|`README\.md`"
    )
    for path in [BUNDLE / "bundle.toml", *SKILL.rglob("*")]:
        if path.is_file():
            assert not own_guide.search(path.read_text()), path
    update_config(tmp_path, agents=HOSTS, presets={"app-uiux-improve": ["core"]})
    sync_project(tmp_path, _installed())
    managed = tmp_path / ".devkit/managed/app-uiux-improve"
    assert not list(managed.rglob("README.md"))
    for projected in (".agents/skills/app-uiux-improve", ".claude/skills/app-uiux-improve"):
        assert (tmp_path / projected / "SKILL.md").is_file()
        assert not list((tmp_path / projected).rglob("README.md"))


@pytest.mark.contract("CAP-DLV-uiux-improvement#verification")
def test_verification_targets_the_changed_branch_and_qualifies_mocks() -> None:  # hygiene AC-01
    text = (SKILL / "SKILL.md").read_text()
    assert_rule(text, "local branch build", "before and after", "same representative task", "data")
    assert_rule(text, "deployed", "baseline", "repeatable mocked backend")
    assert_rule(text, "re-runnable", "capture", "before and after")
    assert_rule(text, "mocked coverage as mocked", "not an end-to-end check", "live coverage")
    # The design guidance defers verification to the entry's steps instead of restating it.
    guidance = (SKILL / "references/design-guidance.md").read_text()
    assert_rule(
        guidance, "verify as `skill.md` steps 2 and 8 direct", "screenshot review does not establish interaction"
    )
    guide = GUIDE.read_text()
    assert_rule(guide, "changed local branch build", "before and after", "same representative task and data")
    assert_rule(guide, "repeatable mocks", "not an end-to-end check")


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#goal-driven-improvement", "CAP-DLV-uiux-improvement#coordinator-acceptance"
)
def test_brief_focus_precedence_and_acceptance_preserve_the_approved_goal() -> None:  # hygiene AC-02..04
    skill = (SKILL / "SKILL.md").read_text()
    assert_rule(skill, "focus such as color first orders work", "only user-stated constraints or explicit deferrals")
    session = (SKILL / "references/impeccable-session.md").read_text()
    assert_rule(session, "non-goals", "only user-stated constraints or explicit deferrals", "without prohibiting")
    assert_rule(session, "authorized brief and consumer specification control craft defaults")
    assert_rule(session, "conflicts between authorized sources", "decision")
    assert_rule(session, "both the edit list and approved goal scope", "in-list but out-of-scope")
    assert_rule(session, "unrelated dependency bump", "exclude it from accepted work", "without reverting or deleting")


@pytest.mark.contract("CAP-DLV-uiux-improvement#verification")
def test_color_work_requires_computed_effective_color_contrast() -> None:  # hygiene AC-05
    for path in (
        SKILL / "references/design-guidance.md",
        *(SKILL / f"roles/{role}.md" for role in ("designer", "unconventional-designer")),
    ):
        text = path.read_text()
        assert_rule(text, "color work", "compute contrast", "color-space conversion", "effective colors")
        assert_rule(text, "opacity/compositing", "numeric ratios", "consumer", "missing measurement coverage")
        assert_rule(text, "estimate", "measurement" if path.parent.name == "roles" else "measured contrast")


@pytest.mark.contract("CAP-DLV-uiux-improvement#consumer-context-files")
def test_local_context_and_plugin_diagnosis_stay_workflow_neutral() -> None:  # hygiene AC-06..07
    session = (SKILL / "references/impeccable-session.md").read_text()
    assert_rule(session, "`product.md` or `design.md`", "untracked or excluded", "session runs elsewhere")
    assert_rule(
        session,
        "absolute read-only",
        "consumer ownership and retention choices",
        "no copy, commit, ignore or removal",
    )
    guide = GUIDE.read_text()
    assert_rule(
        guide, "plugin skills are visible only where their plugin is enabled", "current-project plugin enablement"
    )
    assert_rule(guide, "absolute read-only paths", "upstream retention guidance", "consumer ownership")
    policy_dependency = re.compile(
        r"devkit-development|(?:worktree|pull_request)\s*=|(?:plan-accept|proposal-handoff|dev-integration)|"
        r"devkit (?:spec|workflow)\b|\.devkit/config"
    )
    for path in SKILL.rglob("*.md"):
        assert not policy_dependency.search(path.read_text()), path
    # Generic checkout vocabulary remains valid; the policy syntax is the forbidden dependency.
    assert "branch" in (SKILL / "SKILL.md").read_text()
    assert "worktree" in (SKILL / "SKILL.md").read_text()


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#detector-evidence",
    "CAP-DLV-uiux-improvement#capability-brief",
    "CAP-DLV-uiux-improvement#unavailable-autonomy-probe",
    "CAP-DLV-uiux-improvement#supported-audit-persistence",
)
def test_impeccable_limits_require_evidence_and_authorized_continuation() -> None:  # AC-01..04
    entry = (SKILL / "SKILL.md").read_text()
    assert_rule(entry, "read `references/impeccable-limits.md`", "when preparing", "or handling")
    limits = (SKILL / "references/impeccable-limits.md").read_text()
    assert_rule(
        limits,
        "user-selected impeccable",
        "selected task route",
        "native skill loading",
        "every-answer confirmation",
        "host permissions",
        "context-file ownership",
        "recorded-base acceptance",
        "fix no upstream runtime",
    )
    assert_rule(limits, "actual observed capabilities", "unavailable or unverified")
    assert_rule(limits, "stop conditions", "unavailable required capability or probe", "denied operation")
    assert_rule(limits, "hasvisualimplementation=false", "advisory", "does not establish", "has no ui")
    assert_rule(limits, "actual target path and ui code", "local branch build", "not as proof")
    assert_rule(
        limits, "detector result separately", "unavailable coverage", "do not promise", "`--target`", "guarantees"
    )
    assert_rule(limits, "autonomy_directive_check", "live probe", "cannot run", "stop dependent impeccable work")
    assert_rule(limits, "do not claim", "check passed", "substitute brief stop conditions", "upstream requirement")
    assert_rule(limits, "session the user operates", "inline only when already authorized", "coordinator work")
    assert_rule(limits, "native loading", "every-answer confirmation", "change no sandbox", "tool permission")
    assert_rule(
        limits, "before attempting audit persistence", "installed version", "supported help or exposed interface"
    )
    assert_rule(limits, "audit-storage write", "unsupported", "do not invent or retry", "guessed replacement")
    assert_rule(limits, "audit findings and coverage in the session report", "persistence was unavailable")
    assert_rule(limits, "no fallback files or installation changes", "user's request", "required permissions")
    guide = GUIDE.read_text()
    assert_rule(guide, "hasvisualimplementation=false", "advisory")
    assert_rule(guide, "autonomy_directive_check", "does not satisfy")
    assert_rule(guide, "audit-storage write", "session report", "local mitigations", "not upstream runtime fixes")


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#source-retention-ownership", "CAP-DLV-uiux-improvement#user-requested-setup-and-cleanup"
)
def test_context_link_setup_and_check_keep_consumer_authority() -> None:
    entry = (SKILL / "SKILL.md").read_text()
    assert_rule(entry, "read `references/context-links.md`", "before requested", "when inspecting")
    context_links = (SKILL / "references/context-links.md").read_text()
    assert_rule(context_links, "mutating link setup", "only on the user's request", "selected task route")
    assert_rule(context_links, "read-only inspection", "needs no setup request")
    assert_rule(context_links, "default source", "docs/decisions/materials/impeccable", "neither creates content nor")
    assert_rule(context_links, "stop other writers", "noncooperating concurrent writers")
    assert_rule(context_links, "preserve both versions", "never overwrite or repair automatically")
    assert_rule(context_links.split("Completion:", 1)[1], "LINK_ABSENT", "both source and root entry are missing")
    for line in ("/PRODUCT.md", "/DESIGN.md", "/.impeccable"):
        assert line in context_links
    guide = GUIDE.read_text()
    assert_rule(guide, "per worktree and clone", "share Git's exclude file", "relative links")
    assert_rule(guide, "check mode changes no files", "locks or temporary files")
    assert_rule(guide, "mutating setup requires quiescent entries", "noncooperating concurrent writers")
    assert_rule(guide, "preserve both versions", "only on your request")


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#task-route-choice",
    "CAP-DLV-uiux-improvement#user-requested-setup-and-cleanup",
    "CAP-DLV-uiux-improvement#narrower-request",
)
def test_setup_and_read_only_audit_do_not_require_product_implementation() -> None:
    entry = (SKILL / "SKILL.md").read_text()
    intake, rest = entry.split("2. Inspect the current interface")
    assert_rule(intake, "before product edits", "any delegation, including read-only roles")
    assert_rule(intake, "skip the track question for setup or cleanup alone")
    assert_rule(intake, "setup or cleanup alone never selects", "selected route and host approvals")
    assert_rule(intake, "before dependent work", "verify and report", "stop")
    assert_rule(intake, "cleanup at the requested point", "after the last use and before reporting")
    before_review, review = rest.split("For review-only work")
    assert_rule(before_review, "before delegating to Impeccable")
    assert_rule(before_review, "when preparing an Impeccable brief")
    assert "return findings" not in before_review.lower()
    audit = review.split("For design-only work", 1)[0]
    assert_rule(audit, "user selected Impeccable", "prevent all writes", "including audit persistence")
    assert_rule(audit, "unavailable or unverified", "review inline", "report the coverage gap", "no product edits")
    assert_rule(audit, "separately authorized cleanup before reporting", "stop before implementation")
    design = review.split("6. If the selected workflow", 1)[0]
    assert_rule(design, "design-only work", "keep delegation read-only")
    assert_rule(
        design,
        "design-only work",
        "separately authorized cleanup",
        "deliver the requested design artifact",
        "stop before implementation or product edits",
    )
    session = (SKILL / "references/impeccable-session.md").read_text()
    assert_rule(session, "for requested setup or cleanup", "only the applicable installation and project-file steps")
    assert_rule(session, "review-only audit", "skip implementation approval", "no-write execution path")


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#session-brief-and-routing",
    "CAP-DLV-uiux-improvement#capability-brief",
    "CAP-DLV-uiux-improvement#coordinator-acceptance",
)
def test_child_receives_phase_permissions_and_dirty_files_are_compared() -> None:
    session = (SKILL / "references/impeccable-session.md").read_text()
    brief = session.split("## Brief", 1)[1].split("## Route the command", 1)[0]
    assert_rule(brief, "current phase", "every dispatch")
    assert_rule(brief, "empty edit and context-write lists", "forbid all writes", "audit persistence")
    assert_rule(brief, "interactive phase 1", "no writes, even to listed paths", "complete question packet")
    assert_rule(brief, "confirmation of every user answer", "same child", "affected questions before dependent writes")
    assert_rule(brief, "unavailable required probe", "partial effects", "missing coverage")
    assert_rule(
        brief, "audit in a writing phase", "explicit write scope", "support verified in the installed interface"
    )
    assert_rule(brief, "return findings and coverage in the response", "guessed replacements", "fallback files")
    assert_rule(brief, "content hashes of existing modified and untracked files", "authorized read scope")
    acceptance = session.split("## Accept the return", 1)[1]
    assert_rule(
        acceptance, "hashes of pre-existing changes", "outside the edit list", "even when Git status is unchanged"
    )
