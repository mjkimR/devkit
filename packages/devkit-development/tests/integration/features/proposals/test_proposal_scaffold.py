from __future__ import annotations

import os
import re
from pathlib import Path

import pytest
from devkit.advisory import AdvisoryError
from devkit_core.base.errors import ArgumentError
from devkit_core.core.frontmatter import parse
from devkit_dist.base.errors import ConfigError
from spec_support.bundle_text import raw
from spec_support.proposals import PROPOSAL_WORKFLOW, TODAY, accept, write_workflow
from spec_support.scope import git
from spec_support.types import Write

from devkit_spec.base.errors import (
    ProposalDecisionExistsError,
    ProposalExistsError,
    ProposalInPlanningError,
    ProposalInvalidError,
    ProposalNotApprovedError,
    ProposalNotFoundError,
    ProposalSlugConflictError,
    ProposalSlugError,
)
from devkit_spec.features.proposals import CreateProposalUseCase, clean_slug, create_spec
from devkit_spec.features.proposals.usecases import scaffold
from devkit_spec.features.proposals.usecases.scaffold import CreateProposalDecisionUseCase


@pytest.mark.parametrize(
    ("raw", "slug"),
    [
        ("fast-engine", "fast-engine"),
        ("PROP-Fast Engine.md", "fast-engine"),
        ("  --a/b__c!!  ", "a-b__c"),
        ("!!!", ""),
    ],
)
def test_clean_slug(raw: str, slug: str) -> None:
    assert clean_slug(raw) == slug


def test_mixed_layout_refuses_proposal_or_spec_before_creation(workspace: Path, write: Write) -> None:
    old = write("docs/steering/background.md", "Legacy context")
    current = write("docs/behavior/ux/README.md", "Grouped context")
    with pytest.raises(ConfigError) as raised:
        CreateProposalUseCase().execute(workspace, "new")
    assert raised.value.target_files == (str(old),)
    assert "manually" in str(raised.value.fix)
    with pytest.raises(ConfigError):
        create_spec(workspace, "new")
    assert old.read_bytes() == b"Legacy context" and current.read_bytes() == b"Grouped context"
    assert not (workspace / "docs/work").exists()
    assert not (workspace / "docs/work/proposals").exists()
    assert not (workspace / "specs").exists()


def test_package_must_be_moved_manually_before_scaffolding(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "api"\npath = "services/api"\n')
    (workspace / "services/api").mkdir(parents=True)
    old = write("docs/packages/api/steering/notes.md", "Legacy package")
    with pytest.raises(ConfigError):
        CreateProposalUseCase().execute(workspace, "new", namespace="api", with_target_docs=True)
    assert old.read_bytes() == b"Legacy package" and not (workspace / "docs/work").exists()
    target_path = workspace / "docs/packages/api/reference/background/notes.md"
    target_path.parent.mkdir(parents=True)
    old.rename(target_path)
    created = CreateProposalUseCase().execute(workspace, "new", namespace="api", with_target_docs=True)
    assert created.dir == "docs/work/proposals/PROP-new"
    target = (workspace / created.dir / "target-docs.md").read_text()
    assert "docs/reference/background/ux-objects.md" in target
    assert "docs/packages/<name>/reference/background/ux-objects.md" in target


def test_create_proposal_bundle(workspace: Path) -> None:
    created = CreateProposalUseCase().execute(
        workspace,
        "Fast Engine",
        title="Fast: Rule Engine",
        target_area="capabilities/governance",
        with_target_docs=True,
        today=TODAY,
    )
    bundle = workspace / "docs/work/proposals/PROP-fast-engine"
    data = created.to_dict()
    assert {key: data[key] for key in ("id", "dir", "path", "target_docs", "workflow", "next_command")} == {
        "id": "PROP-fast-engine",
        "dir": "docs/work/proposals/PROP-fast-engine",
        "path": "docs/work/proposals/PROP-fast-engine/proposal.md",
        "target_docs": "docs/work/proposals/PROP-fast-engine/target-docs.md",
        "workflow": None,
        "next_command": None,
    }
    assert [notice.code for notice in created.notices] == ["SPEC_PROPOSAL_UNBOUND"]
    # No workflow is available at all: the fix names the exact command for the default, no <id> placeholder.
    assert created.notices[0].fix == (
        "Make sdd-proposal available (uv run devkit sync with its bundle selected), then bind it with "
        "`uv run devkit workflow bind --unit docs/work/proposals/PROP-fast-engine --workflow sdd-proposal`"
    )
    # SPEC-proposal-scaffold-and-handoff-pointers: only files are scaffolded; Git would not carry empty directories
    # into a Planning worktree, so padr creates decisions/ and the first material creates materials/.
    assert sorted(path.name for path in bundle.iterdir()) == ["proposal.md", "target-docs.md"]
    meta = parse((bundle / "proposal.md").read_text(encoding="utf-8")).data
    assert meta is not None
    assert meta["id"] == "PROP-fast-engine"
    assert meta["title"] == "Fast: Rule Engine"
    assert meta["status"] == "draft"
    assert meta["target_area"] == "capabilities/governance/"
    assert "milestone" not in meta
    assert meta["boundaries"] == {"owns": ["capabilities/governance/"], "excludes": ["docs/direction/decisions/"]}
    assert "workflow" not in meta and meta["task_kind"] == "feature"
    assert meta["planning_effort"] == "medium" and meta["dev_effort"] == "medium"
    assert "supersedes" not in meta and "needs_decompose" not in meta
    # ADR-discard-rejected-planning: the procedure never writes status: rejected, so the scaffold never offers it.
    text = (bundle / "proposal.md").read_text(encoding="utf-8")
    assert "status: draft                         # draft | reviewing | accepted\n" in text
    assert (
        "- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this"
        in text
    )
    assert "then devkit worktree finish plan-fast-engine --discard deletes the Planning branch unmerged." in text
    assert "later hygiene pass" not in text
    target = (bundle / "target-docs.md").read_text(encoding="utf-8")
    assert "id: PROP-fast-engine-target\n" in target
    assert "proposal: PROP-fast-engine\n" in target
    assert "## 5. System Before & After Comparison (Before & After)" in target
    # ADR-ux-drafts-before-code: screens are drafted in the blueprint, in the ux template's shape.
    assert "### Screens (docs/behavior/ux/)" in target and "ux template's shape" in target
    # ADR-blueprint-held-direction (SPEC-decouple-planned-rule-markers AC-07): the blueprint holds the rule drafts.
    assert "its drafts for rules of capability and invariant documents included" in target
    assert (
        "Write each rule of a capability or invariant document the proposal adds or changes as a rule draft here"
        in target
    )
    assert "capability and\ninvariant documents stay untouched until Development" in target
    assert "planned rules in the owner documents" not in target


@pytest.mark.contract("CAP-DLV-proposal-authoring#purpose-prompt")
def test_scaffold_and_template_ask_for_the_purpose_first_with_equal_prompts(workspace: Path) -> None:
    """SPEC-proposal-purpose AC-01. Section 4 holds lifecycle notes, not prompts, so the copies may differ there."""

    def prompts(text: str) -> dict[str, str]:
        parts = re.split(r"^#{1,2} (.+)\n", text.split("\n---\n", 1)[1], flags=re.MULTILINE)
        sections = {
            heading: "\n".join(map(str.rstrip, body.splitlines())).strip()
            for heading, body in zip(parts[1::2], parts[2::2], strict=True)
        }
        first = next(iter(sections))
        assert first.startswith("[PROP-")
        return {
            "purpose": sections[first],
            **{key: body for key, body in sections.items() if key[:2] in {"1.", "2.", "3."}},
        }

    created = CreateProposalUseCase().execute(workspace, "new")
    scaffolded = prompts((workspace / created.path).read_text(encoding="utf-8"))
    assert scaffolded["purpose"].startswith("**Purpose.** <!-- ")
    assert len(scaffolded) == 4
    assert scaffolded == prompts(raw("templates/proposal.md"))


def test_scaffold_and_template_show_optional_non_goals_without_adding_a_section(workspace: Path) -> None:
    created = CreateProposalUseCase().execute(workspace, "new")
    proposal = (workspace / created.path).read_text(encoding="utf-8")
    template = raw("templates/proposal.md")
    for text in (proposal, template):
        assert "optional level-two `## Non-Goals`" in text
        assert not re.search(r"^## .*Non-Goals", text, re.MULTILINE)
    headings = [
        "1. Background & Hypothesis",
        "2. Technical Spike Questions",
        "3. Proposed Design & Impact",
        "4. Lifecycle & Retirement Criteria",
    ]
    assert re.findall(r"^## (.+)$", proposal, re.MULTILINE) == headings
    headings.insert(1, "Source feedback (when this proposal receives feedback)")
    assert re.findall(r"^## (.+)$", template, re.MULTILINE) == headings


def test_create_proposal_writes_the_task_kind_effort_and_close_fields_when_given(workspace: Path) -> None:
    accept(workspace / CreateProposalUseCase().execute(workspace, "old-fix").path)
    created = CreateProposalUseCase().execute(
        workspace,
        "fix",
        task_kind="bugfix",
        planning_effort="low",
        dev_effort="high",
        supersedes="PROP-old-fix",
        needs_decompose=True,
    )
    meta = parse((workspace / created.path).read_text(encoding="utf-8")).data
    assert meta is not None and "workflow" not in meta
    assert meta["task_kind"] == "bugfix" and meta["supersedes"] == "PROP-old-fix" and meta["needs_decompose"] is True
    assert meta["planning_effort"] == "low" and meta["dev_effort"] == "high"
    assert created.planning_effort == "low" and created.dev_effort == "high"


def test_create_proposal_supersedes_an_accepted_proposal_only(workspace: Path) -> None:
    with pytest.raises(ProposalNotFoundError) as missing:
        CreateProposalUseCase().execute(workspace, "fix", supersedes="PROP-old-fix")
    assert missing.value.target_files == ("--supersedes",)
    CreateProposalUseCase().execute(workspace, "old-fix")
    with pytest.raises(ProposalNotApprovedError) as draft:
        CreateProposalUseCase().execute(workspace, "fix", supersedes="PROP-old-fix")
    assert draft.value.code == "SPEC_PROPOSAL_NOT_APPROVED" and "draft, not accepted" in str(draft.value)
    assert "a rejected one is removed with the rejection procedure" in (draft.value.fix or "")
    assert draft.value.target_files == ("docs/work/proposals/PROP-old-fix/proposal.md",)
    assert not (workspace / "docs/work/proposals/PROP-fix").exists()


@pytest.mark.parametrize(
    ("fields", "flag"),
    [
        ({"task_kind": "refactor"}, "--task-kind"),
        ({"planning_effort": "extreme"}, "--planning-effort"),
        ({"dev_effort": "tiny"}, "--dev-effort"),
        ({"supersedes": "old-fix"}, "--supersedes"),
        ({"supersedes": "PROP-fix"}, "--supersedes"),
    ],
)
def test_create_proposal_refuses_values_outside_the_contract(
    workspace: Path, fields: dict[str, str], flag: str
) -> None:
    with pytest.raises(ArgumentError) as raised:
        CreateProposalUseCase().execute(workspace, "fix", **fields)  # type: ignore[arg-type]
    assert raised.value.target_files == (flag,)
    assert not (workspace / "docs/work/proposals/PROP-fix").exists()


def test_create_proposal_binds_sdd_proposal(workspace: Path) -> None:
    write_workflow(workspace, "sdd-proposal", PROPOSAL_WORKFLOW)
    created = CreateProposalUseCase().execute(workspace, "bound")
    meta = parse((workspace / created.path).read_text(encoding="utf-8")).data
    assert meta is not None and meta["workflow"] == "sdd-proposal"
    assert "workflow_hash" not in meta
    assert created.workflow == "sdd-proposal" and created.notices == []
    assert created.next_command == "uv run devkit workflow next --unit docs/work/proposals/PROP-bound"


def test_create_proposal_without_target_docs(workspace: Path) -> None:
    created = CreateProposalUseCase().execute(workspace, "lean")
    assert created.target_docs is None
    assert not (workspace / "docs/work/proposals/PROP-lean/target-docs.md").exists()
    assert [path.name for path in (workspace / "docs/work/proposals/PROP-lean").iterdir()] == ["proposal.md"]
    meta = parse((workspace / created.path).read_text(encoding="utf-8")).data
    assert meta is not None and meta["title"] == "lean"


def test_create_proposal_refuses_an_existing_proposal(workspace: Path, write: Write) -> None:
    CreateProposalUseCase().execute(workspace, "dup")
    with pytest.raises(ProposalExistsError):
        CreateProposalUseCase().execute(workspace, "dup")
    write("docs/work/proposals/PROP-single.md", "---\nid: PROP-single\n---\n")
    with pytest.raises(ProposalExistsError):
        CreateProposalUseCase().execute(workspace, "single")


def test_create_proposal_refuses_an_empty_slug(workspace: Path) -> None:
    with pytest.raises(ProposalSlugError) as raised:
        CreateProposalUseCase().execute(workspace, "--!")
    assert raised.value.code == "SPEC_PROPOSAL_SLUG_INVALID"


def test_new_documents_get_slugs_the_id_convention_accepts(workspace: Path) -> None:
    assert CreateProposalUseCase().execute(workspace, "fast_engine", today=TODAY).id == "PROP-fast-engine"
    for call in (
        lambda: CreateProposalUseCase().execute(workspace, "2024-budget", today=TODAY),
        lambda: CreateProposalDecisionUseCase().execute(workspace, "fast-engine", "2024 Budget"),
        lambda: create_spec(workspace, "SPEC-20261006-foo", day=TODAY),
    ):
        with pytest.raises(AdvisoryError) as raised:
            call()
        assert raised.value.code in ("SPEC_PROPOSAL_SLUG_INVALID", "SPEC_SLUG_INVALID")
        assert "first segment has no letter" in raised.value.message
    assert not (workspace / "docs/work/proposals/PROP-2024-budget").exists()


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#a-proposal-and-a-spec-never-share-a-slug",
    "CAP-DLV-proposal-authoring#planning-policy",
)
def test_slug_conflicts_with_an_existing_spec(workspace: Path, write: Write) -> None:
    write("specs/2026-09/20260901-demo/spec.md", "---\nid: SPEC-demo\nstatus: completed\n---\n")
    write("docs/behavior/capabilities/broken.md", "---\nid: [unterminated\n")  # an unrelated broken document
    with pytest.raises(ProposalSlugConflictError) as raised:
        CreateProposalUseCase().execute(workspace, "demo")
    assert raised.value.target_files == ("specs/2026-09/20260901-demo/spec.md",)
    assert raised.value.advisory.mode == "INTERACTION"
    assert not (workspace / "docs/work/proposals/PROP-demo").exists()


def test_a_broken_spec_does_not_block_a_proposal(workspace: Path, write: Write) -> None:
    broken = write("specs/2026-09/20260901-draft/spec.md", "---\nid: [unterminated\n")
    created = CreateProposalUseCase().execute(workspace, "fresh")
    assert created.id == "PROP-fresh"
    assert created.path == "docs/work/proposals/PROP-fresh/proposal.md"
    meta = parse((workspace / created.path).read_text(encoding="utf-8")).data
    assert meta is not None and meta["id"] == "PROP-fresh"
    assert broken.read_bytes() == b"---\nid: [unterminated\n"


def test_create_padr(workspace: Path) -> None:
    CreateProposalUseCase().execute(workspace, "fast-engine")
    created = CreateProposalDecisionUseCase().execute(workspace, "fast-engine", "Use Go AST Parser", today=TODAY)
    assert created.to_dict() == {
        "id": "PADR-use-go-ast-parser",
        "path": "docs/work/proposals/PROP-fast-engine/decisions/PADR-use-go-ast-parser.md",
        "proposal": "PROP-fast-engine",
    }
    text = (workspace / created.path).read_text(encoding="utf-8")
    meta = parse(text).data
    assert meta == {
        "id": "PADR-use-go-ast-parser",
        "title": "Use Go AST Parser",
        "proposal": "PROP-fast-engine",
        "status": "draft",
        "created_at": TODAY,
    }
    assert "# [PADR-use-go-ast-parser] Use Go AST Parser\n" in text
    assert (
        "\n# supersedes: [ADR-<slug>]   # write Supersedes in part `ADR-<slug>`: <the replaced clauses>. in Decision Outcome"
        in text
    )
    # ADR-frontmatter-only-decision-status: the frontmatter alone carries status and date; no body block or separator.
    assert "- **Status**" not in text and "- **Date**" not in text
    assert "\n---\n" not in text[text.index("# [PADR-use-go-ast-parser]") :]
    assert "# [PADR-use-go-ast-parser] Use Go AST Parser\n\n## 1. Context & Problem Statement\n" in text
    assert text.endswith("## 5. Consequences\n\n## 6. Confirmation\n")
    # padr created decisions/ itself: the scaffold leaves no empty directory behind.
    assert sorted(path.name for path in (workspace / "docs/work/proposals/PROP-fast-engine").iterdir()) == [
        "decisions",
        "proposal.md",
    ]
    with pytest.raises(ProposalDecisionExistsError):
        CreateProposalDecisionUseCase().execute(workspace, "fast-engine", "use go ast parser")


def test_create_padr_with_an_explicit_slug(workspace: Path) -> None:
    CreateProposalUseCase().execute(workspace, "plans")
    with pytest.raises(ProposalSlugError) as raised:
        CreateProposalDecisionUseCase().execute(workspace, "plans", "2024 roadmap")
    assert raised.value.advisory.fix is not None and "--slug" in raised.value.advisory.fix
    created = CreateProposalDecisionUseCase().execute(
        workspace, "plans", "2024 roadmap", padr_slug="PADR-Roadmap 2024", today=TODAY
    )
    assert created.id == "PADR-roadmap-2024"
    assert created.path == "docs/work/proposals/PROP-plans/decisions/PADR-roadmap-2024.md"
    text = (workspace / created.path).read_text(encoding="utf-8")
    assert "title: 2024 roadmap\n" in text and "# [PADR-roadmap-2024] 2024 roadmap\n" in text
    with pytest.raises(ProposalSlugError):
        CreateProposalDecisionUseCase().execute(workspace, "plans", "Any", padr_slug="2024-roadmap")


def test_padr_ids_are_unique_across_proposals(workspace: Path) -> None:
    CreateProposalUseCase().execute(workspace, "first")
    CreateProposalUseCase().execute(workspace, "second")
    CreateProposalDecisionUseCase().execute(workspace, "first", "Same decision")
    with pytest.raises(ProposalDecisionExistsError) as raised:
        CreateProposalDecisionUseCase().execute(workspace, "second", "Same decision")
    assert raised.value.target_files == ("docs/work/proposals/PROP-first/decisions/PADR-same-decision.md",)


def test_padr_needs_a_bundle_and_a_title(workspace: Path) -> None:
    with pytest.raises(ProposalNotFoundError):
        CreateProposalDecisionUseCase().execute(workspace, "absent", "Title")
    CreateProposalUseCase().execute(workspace, "there")
    with pytest.raises(ProposalSlugError):
        CreateProposalDecisionUseCase().execute(workspace, "there", "?!")


def test_create_padr_title_longer_than_proposal_slug_limit(workspace: Path) -> None:
    CreateProposalUseCase().execute(workspace, "long-titles")
    long_title = "Planning steps split between a spec reference and the worker contract"
    assert len(long_title) == 69
    created = CreateProposalDecisionUseCase().execute(workspace, "long-titles", long_title, today=TODAY)
    assert created.id == "PADR-planning-steps-split-between-a-spec-reference-and-the-worker-contract"
    assert (workspace / created.path).exists()


def test_create_proposal_rolls_back_a_failed_write(workspace: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from devkit_spec.features.proposals.usecases import scaffold

    def broken(*_: object) -> str:
        raise OSError("disk full")

    before = sorted(workspace.rglob("*"))
    with monkeypatch.context() as patch:
        patch.setattr(scaffold, "_target_docs", broken)
        with pytest.raises(OSError, match="disk full"):
            CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True, today=TODAY)
    assert sorted(workspace.rglob("*")) == before
    assert CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True, today=TODAY).target_docs


@pytest.mark.contract("CAP-DLV-proposal-planning#formal-responsibility-impact")
def test_generated_blueprint_records_change_specific_formal_impact(workspace: Path) -> None:
    created = CreateProposalUseCase().execute(workspace, "formal-impact", with_target_docs=True, today=TODAY)
    target = created.to_dict()["target_docs"]
    assert isinstance(target, str)
    path = workspace / target
    text = path.read_text()
    meta = parse(text).data
    assert meta is not None and meta["targets"] == [] and meta["proposal"] == "PROP-formal-impact"
    for term in (
        "Domain",
        "Design",
        "Operations",
        "source identity",
        "statement owner",
        "bounded source-based reason",
        "whole DESIGN bundle directory",
        "`<ID>/artifacts/` directory",
        "cross-prefix aliases",
        "source-deleting change",
        "modified/deleted",
    ):
        assert term in text
    assert "System Capabilities Plan" in text and "Use Cases Plan" in text and "Architecture & Decision Impact" in text


def _bundle_bytes(bundle: Path) -> dict[str, bytes]:
    return {path.relative_to(bundle).as_posix(): path.read_bytes() for path in bundle.rglob("*") if path.is_file()}


@pytest.mark.contract("CAP-DLV-proposal-authoring#planning-policy")
def test_with_target_docs_adds_the_blueprint_to_an_existing_bundle(workspace: Path) -> None:
    write_workflow(workspace, "sdd-proposal", PROPOSAL_WORKFLOW)
    CreateProposalUseCase().execute(
        workspace, "fast-engine", title="Fast: Engine", planning_effort="low", dev_effort="high", today=TODAY
    )
    CreateProposalDecisionUseCase().execute(workspace, "fast-engine", "Use AST parser", today=TODAY)
    bundle = workspace / "docs/work/proposals/PROP-fast-engine"
    before = _bundle_bytes(bundle)

    added = CreateProposalUseCase().execute(workspace, "PROP-fast-engine", with_target_docs=True, today=TODAY)

    assert added.to_dict() == {
        "id": "PROP-fast-engine",
        "dir": "docs/work/proposals/PROP-fast-engine",
        "path": "docs/work/proposals/PROP-fast-engine/proposal.md",
        "target_docs": "docs/work/proposals/PROP-fast-engine/target-docs.md",
        "workflow": "sdd-proposal",
        "namespace": None,
        "planning_effort": "low",
        "dev_effort": "high",
        "next_command": "uv run devkit workflow next --unit docs/work/proposals/PROP-fast-engine",
        "notices": [],
    }
    after = _bundle_bytes(bundle)
    target = after.pop("target-docs.md").decode("utf-8")
    assert after == before
    # The creation template, titled from proposal.md.
    assert target == scaffold._target_docs("fast-engine", "Fast: Engine", TODAY.isoformat())


def test_with_target_docs_reports_the_namespace_of_the_existing_bundle(workspace: Path, write: Write) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "api"\npath = "services/api"\n')
    (workspace / "services/api").mkdir(parents=True)
    CreateProposalUseCase().execute(workspace, "scoped", namespace="api")
    CreateProposalUseCase().execute(workspace, "plain")
    assert CreateProposalUseCase().execute(workspace, "scoped", with_target_docs=True).namespace == "api"
    plain = CreateProposalUseCase().execute(workspace, "plain", with_target_docs=True)
    assert plain.namespace == "global" and plain.workflow is None
    assert (
        (workspace / "docs/work/proposals/PROP-plain/target-docs.md")
        .read_text(encoding="utf-8")
        .startswith("---\nid: PROP-plain-target\n")
    )


def test_with_target_docs_refuses_an_existing_blueprint(workspace: Path) -> None:
    CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True)
    bundle = workspace / "docs/work/proposals/PROP-fast-engine"
    before = _bundle_bytes(bundle)
    with pytest.raises(ProposalExistsError) as raised:
        CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True)
    assert raised.value.code == "SPEC_PROPOSAL_EXISTS"
    assert raised.value.target_files == ("docs/work/proposals/PROP-fast-engine/target-docs.md",)
    assert _bundle_bytes(bundle) == before


@pytest.mark.parametrize(
    ("fields", "flags"),
    [
        ({"title": "Other"}, ("--title",)),
        ({"target_area": "capabilities/x"}, ("--target-area",)),
        ({"task_kind": "bugfix"}, ("--task-kind",)),
        ({"planning_effort": "low"}, ("--planning-effort",)),
        ({"dev_effort": "high"}, ("--dev-effort",)),
        ({"namespace": "global"}, ("--namespace",)),
        ({"summary": "Adds a blueprint."}, ("--summary",)),
        ({"supersedes": "PROP-old"}, ("--supersedes",)),
        ({"decomposed_from": "PROP-wide"}, ("--decomposed-from",)),
        ({"needs_decompose": True}, ("--needs-decompose",)),
        ({"title": "Other", "task_kind": "bugfix"}, ("--title", "--task-kind")),
    ],
)
def test_with_target_docs_refuses_creation_options_for_an_existing_bundle(
    workspace: Path, fields: dict[str, object], flags: tuple[str, ...]
) -> None:
    CreateProposalUseCase().execute(workspace, "fast-engine")
    bundle = workspace / "docs/work/proposals/PROP-fast-engine"
    before = _bundle_bytes(bundle)
    with pytest.raises(ArgumentError) as raised:
        CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True, **fields)  # type: ignore[arg-type]
    assert raised.value.code == "ARGUMENT_INVALID" and raised.value.target_files == flags
    assert _bundle_bytes(bundle) == before


def test_only_an_existing_bundle_anchor_takes_the_target_docs_branch(workspace: Path, write: Write) -> None:
    CreateProposalUseCase().execute(workspace, "dup")
    with pytest.raises(ProposalExistsError) as plain:
        CreateProposalUseCase().execute(workspace, "dup")  # without --with-target-docs: unchanged refusal
    assert plain.value.target_files == ("docs/work/proposals/PROP-dup",)
    (workspace / "docs/work/proposals/PROP-empty").mkdir()
    write("docs/work/proposals/PROP-single.md", "---\nid: PROP-single\n---\n")
    for slug, rel in (("empty", "docs/work/proposals/PROP-empty"), ("single", "docs/work/proposals/PROP-single.md")):
        with pytest.raises(ProposalExistsError) as raised:
            CreateProposalUseCase().execute(workspace, slug, with_target_docs=True)
        assert raised.value.target_files == (rel,)
    assert not (workspace / "docs/work/proposals/PROP-empty/target-docs.md").exists()
    assert not (workspace / "docs/work/proposals/PROP-dup/target-docs.md").exists()


def test_with_target_docs_refuses_an_unreadable_proposal(workspace: Path, write: Write) -> None:
    write("docs/work/proposals/PROP-broken/proposal.md", "---\nid: [unterminated\n")
    with pytest.raises(ProposalInvalidError) as raised:
        CreateProposalUseCase().execute(workspace, "broken", with_target_docs=True)
    assert raised.value.target_files == ("docs/work/proposals/PROP-broken/proposal.md",)
    assert not (workspace / "docs/work/proposals/PROP-broken/target-docs.md").exists()


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning",
    "CAP-DLV-proposal-authoring#planning-policy",
)
@pytest.mark.parametrize(
    "status, on_plan, allowed",
    [
        ("draft", False, True),
        ("draft", True, True),
        ("reviewing", False, False),
        ("reviewing", True, True),
        ("accepted", False, False),
        ("accepted", True, False),
    ],
)
def test_additions_follow_status(workspace: Path, status: str, on_plan: bool, allowed: bool) -> None:
    proposal = workspace / CreateProposalUseCase().execute(workspace, "fast-engine").path
    proposal.write_text(proposal.read_text().replace("status: draft", f"status: {status}"))
    git(workspace, "init", "-q", "-b", "main")
    git(workspace, "add", "-A")
    git(workspace, "commit", "-q", "-m", "init")
    git(workspace, "branch", "plan-fast-engine")
    if on_plan:
        git(workspace, "switch", "-q", "plan-fast-engine")
    if allowed:
        assert CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True).target_docs
        assert CreateProposalDecisionUseCase().execute(workspace, "fast-engine", "Pick").path
    else:
        with pytest.raises(ProposalInPlanningError):
            CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True)
        with pytest.raises(ProposalInPlanningError):
            CreateProposalDecisionUseCase().execute(workspace, "fast-engine", "Pick")
        assert not (proposal.parent / "target-docs.md").exists()
        assert not (proposal.parent / "decisions").exists()


@pytest.mark.parametrize("file", ["proposal.md", "target-docs.md"])
def test_extension_preserves_concurrent_edit(workspace: Path, monkeypatch: pytest.MonkeyPatch, file: str) -> None:
    proposal = workspace / CreateProposalUseCase().execute(workspace, "fast-engine").path
    other = proposal.parent / file
    render = scaffold._target_docs

    def edit(slug: str, title: str, created: str) -> str:
        other.write_text("concurrent")
        return render(slug, title, created)

    monkeypatch.setattr(scaffold, "_target_docs", edit)
    with pytest.raises((ProposalExistsError, ProposalInvalidError)):
        CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True)
    assert other.read_text() == "concurrent"
    if file == "proposal.md":
        assert not (proposal.parent / "target-docs.md").exists()


@pytest.mark.parametrize("edited", [False, True])
def test_with_target_docs_removes_only_its_own_partial_blueprint(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, edited: bool
) -> None:
    CreateProposalUseCase().execute(workspace, "fast-engine")
    bundle = workspace / "docs/work/proposals/PROP-fast-engine"
    target = bundle / "target-docs.md"
    before = _bundle_bytes(bundle)
    real = os.write

    def partial(fd: int, data: bytes) -> int:
        if not target.exists():
            return real(fd, data)
        written = real(fd, data[:10])
        if edited:
            target.write_text("another session")
        return written

    with monkeypatch.context() as patch:
        patch.setattr(os, "write", partial)
        with pytest.raises(OSError, match="Incomplete write"):
            CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True)
    if edited:
        assert target.read_text() == "another session"
    else:
        assert _bundle_bytes(bundle) == before
        assert CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True).target_docs


def test_creation_preserves_another_session_bundle(workspace: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    proposal = workspace / "docs/work/proposals/PROP-fast-engine/proposal.md"
    render = scaffold._target_docs

    def edit(slug: str, title: str, created: str) -> str:
        proposal.parent.mkdir(parents=True)
        proposal.write_text("other draft")
        return render(slug, title, created)

    monkeypatch.setattr(scaffold, "_target_docs", edit)
    with pytest.raises(ProposalExistsError):
        CreateProposalUseCase().execute(workspace, "fast-engine", with_target_docs=True)
    assert proposal.read_text() == "other draft"
    assert not (proposal.parent / "target-docs.md").exists()
