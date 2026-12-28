from __future__ import annotations

import errno
import os
import shutil
import time
from collections.abc import Callable
from pathlib import Path

import pytest
from devkit_core.core import FrontmatterError
from devkit_core.core.frontmatter import parse
from devkit_dist.base.errors import ConfigError
from spec_support.proposals import (
    MONTH,
    PROPOSAL_WORKFLOW,
    STAMP,
    TODAY,
    WORKFLOW,
    accept,
    record_acceptance,
    spec_dir,
    write_workflow,
)
from spec_support.types import Write

from devkit_spec.base.errors import (
    ProposalHandoffError,
    ProposalInvalidError,
    ProposalNeedsDecomposeError,
    ProposalNotApprovedError,
    ProposalNotFoundError,
    ProposalSlugConflictError,
    ProposalSlugError,
    ProposalTargetExistsError,
    ProposalWorkflowError,
)
from devkit_spec.features.proposals import (
    SKELETON_MARKER,
    CreateProposalUseCase,
    HandoffResult,
    handoff_proposal,
)
from devkit_spec.features.proposals.usecases import specs as specs_module
from devkit_spec.features.proposals.usecases.scaffold import CreateProposalDecisionUseCase

SPEC = f"specs/{MONTH}/{STAMP}"


def _new(
    root: Path, slug: str, *, title: str | None = None, target_area: str | None = None, with_target_docs: bool = False
) -> Path:
    """A scaffolded proposal with grouped project context."""
    background = root / "docs/reference/background"
    background.mkdir(parents=True, exist_ok=True)
    (background / "project.md").touch()
    created = CreateProposalUseCase().execute(
        root, slug, title=title, target_area=target_area, with_target_docs=with_target_docs, today=TODAY
    )
    return root / created.path


def _codes(result: HandoffResult) -> list[str]:
    return [notice.code for notice in result.notices]


@pytest.mark.contract(
    "CAP-DLV-proposal-handoff#spec-bundle",
    "CAP-DLV-proposal-handoff#blueprint",
    "CAP-DLV-proposal-planning#promoted-decisions-are-accepted",
)
def test_lifecycle(workspace: Path) -> None:
    proposal = _new(
        workspace,
        "fast-engine",
        title="Fast Rule Engine",
        target_area="capabilities/governance/",
        with_target_docs=True,
    )
    CreateProposalDecisionUseCase().execute(workspace, "fast-engine", "Use Go AST Parser")
    CreateProposalDecisionUseCase().execute(workspace, "fast-engine", "Parallel File Worker Pool")
    with pytest.raises(ProposalNotApprovedError) as raised:
        handoff_proposal(workspace, "fast-engine", today=TODAY)
    assert raised.value.advisory.mode == "INTERACTION"
    (proposal.parent / "materials").mkdir()  # the scaffold writes no empty directory; the first material creates it
    (proposal.parent / "materials/survey.md").write_text("# Survey Report\nResearch content", encoding="utf-8")
    accept(proposal)
    with proposal.open("a", encoding="utf-8") as handle:
        handle.write("\n\n## Complex Section\nHere is some `inline code` and:\n```yaml\nfoo: bar\n```\n")
    blueprint = (proposal.parent / "target-docs.md").read_text(encoding="utf-8")

    result = handoff_proposal(workspace, "PROP-fast-engine", today=TODAY)

    target = spec_dir(workspace, "fast-engine")
    assert (result.proposal, result.spec, result.dir) == ("PROP-fast-engine", "SPEC-fast-engine", f"{SPEC}-fast-engine")
    spec = (target / "spec.md").read_text(encoding="utf-8")
    assert spec.startswith("---\nid: SPEC-fast-engine\n")
    assert "# [SPEC-fast-engine] Fast Rule Engine" in spec
    assert "### [AC-01] <scenario>" in spec and "[AC-02]" not in spec
    assert "### 1. Background & Hypothesis" in spec
    assert "## 5. Carried Proposal Notes" in spec
    assert "### Complex Section\n\nHere is some `inline code` and:\n```yaml\nfoo: bar\n```" in spec
    assert f"- **Preserved Materials**: `docs/reference/materials/{MONTH}/{STAMP}-fast-engine`" in spec
    tasks = (target / "tasks.md").read_text(encoding="utf-8")
    assert "  - _Requirements: AC-01_" in tasks
    assert "  - **_Boundary**: capabilities/governance/" in tasks
    plan = (target / "plan.md").read_text(encoding="utf-8")
    assert "Target Docs Blueprint: `PROP-fast-engine-target`" in plan

    # The blueprint is kept verbatim apart from its provenance.
    assert result.target_docs == f"{SPEC}-fast-engine/target-docs.md"
    assert (target / "target-docs.md").read_text(encoding="utf-8") == blueprint.replace(
        "proposal: PROP-fast-engine", "proposal: SPEC-fast-engine", 1
    )

    assert [(d.id, d.padr) for d in result.decisions] == [
        ("ADR-parallel-file-worker-pool", "PADR-parallel-file-worker-pool"),
        ("ADR-use-go-ast-parser", "PADR-use-go-ast-parser"),
    ]
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-use-go-ast-parser.md").read_text(encoding="utf-8")
    assert "id: ADR-use-go-ast-parser\n" in adr
    assert "# [ADR-use-go-ast-parser] " in adr
    assert "\nstatus: accepted\n" in adr
    assert "- **Status**" not in adr and "- **Date**" not in adr
    assert "proposal: SPEC-fast-engine" in adr
    assert "PADR-" not in adr and "Draft" not in adr

    assert result.materials == f"docs/reference/materials/{MONTH}/{STAMP}-fast-engine"
    assert (workspace / f"docs/reference/materials/{MONTH}/{STAMP}-fast-engine/survey.md").is_file()
    assert not proposal.parent.exists()
    assert result.workflow is None
    assert _codes(result) == ["SPEC_PROPOSAL_UNBOUND", "SPEC_PROPOSAL_REFS_REWRITTEN"]


@pytest.mark.parametrize(
    ("directory", "status", "members", "remaining"),
    [
        ("docs/work/roadmap", "active", " [PROP-retire]", []),
        ("docs/packages/api/_archive/work/roadmap", "done", "\n  - PROP-keep\n  - 'PROP-retire'", ["PROP-keep"]),
    ],
)
def test_handoff_removes_membership_without_replacing_it_with_a_spec(
    workspace: Path, write: Write, directory: str, status: str, members: str, remaining: list[str]
) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "api"\npath = "services/api"\n')
    (workspace / "services/api").mkdir(parents=True)
    accept(_new(workspace, "retire"))
    _new(workspace, "keep")
    path = f"{directory}/MS-theme.md"
    milestone = write(
        path,
        f"---\nid: MS-theme\nstatus: {status}\nproposals:{members}\n---\n## Completion review\nPending.\n",
    )

    result = handoff_proposal(workspace, "retire", today=TODAY)

    assert path in result.rewritten_files
    record = parse(milestone.read_text())
    assert record.data == {"id": "MS-theme", "status": status, "proposals": remaining}
    assert record.body == "## Completion review\nPending.\n"
    assert "MS-theme" not in (workspace / result.dir / "spec.md").read_text()


@pytest.mark.parametrize(
    ("members", "expected"),
    [
        (" [PROP-retire, 'PROP-keep']", " ['PROP-keep']"),
        (" [PROP-keep, PROP-retire, PROP-next]", " [PROP-keep, PROP-next]"),
        (" [\n  PROP-keep,\n  PROP-retire\n]", " [\n  PROP-keep\n]"),
        (" [\n  PROP-keep, # keep, please\n  PROP-retire\n]", " [\n  PROP-keep, # keep, please\n]"),
        (" [PROP-retire,]", " []"),
        ("\n  - PROP-retire\n  - PROP-keep # keep", "\n  - PROP-keep # keep"),
        ("\n  - PROP-keep # keep\n  - PROP-retire\n  - PROP-next", "\n  - PROP-keep # keep\n  - PROP-next"),
        ("\n- PROP-keep # keep\n- PROP-retire", "\n- PROP-keep # keep"),
        ("\n- PROP-retire", "\n  []"),
        ("\n  - PROP-keep # keep\n  - |-\n    PROP-retire", "\n  - PROP-keep # keep"),
    ],
)
def test_handoff_preserves_the_other_members_verbatim(
    workspace: Path, write: Write, members: str, expected: str
) -> None:
    accept(_new(workspace, "retire"))
    _new(workspace, "keep")
    _new(workspace, "next")
    prefix = "---\nid: MS-theme\nstatus: active\nproposals:"
    suffix = "\ndepends_on: []\n---\n## Completion review\nPending.\n"
    milestone = write("docs/work/roadmap/MS-theme.md", prefix + members + suffix)

    handoff_proposal(workspace, "retire", today=TODAY)

    assert milestone.read_text() == prefix + expected + suffix


@pytest.mark.contract("CAP-DLV-proposal-handoff#blueprint")
def test_intent_draft_survives_without_a_padr(workspace: Path) -> None:
    proposal = _new(workspace, "exports", title="Exports", with_target_docs=True)
    draft = "\n## docs/direction/intents/files/exports.md\nBasis: The owner chose completeness over speed.\n"
    with (proposal.parent / "target-docs.md").open("a", encoding="utf-8") as handle:
        handle.write(draft)
    accept(proposal)

    result = handoff_proposal(workspace, "exports", today=TODAY)

    assert result.decisions == [] and not proposal.parent.exists()
    assert result.target_docs and (workspace / result.target_docs).read_text(encoding="utf-8").endswith(draft)


def test_without_target_docs(workspace: Path) -> None:
    accept(_new(workspace, "lean-idea", title="Lean Idea"))
    result = handoff_proposal(workspace, "lean-idea", today=TODAY)
    target = spec_dir(workspace, "lean-idea")
    assert result.target_docs is None and not (target / "target-docs.md").exists()
    assert "Target Docs Blueprint" not in (target / "plan.md").read_text(encoding="utf-8")
    assert result.materials is None and result.decisions == []
    assert not (workspace / "docs/work/proposals/PROP-lean-idea").exists()


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#approval-is-explicit-and-recorded",
    "CAP-DLV-proposal-handoff#planning-policy",
)
@pytest.mark.parametrize("status", ["draft", "reviewing", "rejected"])
def test_only_an_accepted_proposal_is_handed_off(workspace: Path, status: str) -> None:
    proposal = _new(workspace, "pending")
    proposal.write_text(proposal.read_text(encoding="utf-8").replace("status: draft", f"status: {status}"), "utf-8")
    with pytest.raises(ProposalNotApprovedError) as raised:
        handoff_proposal(workspace, "pending", today=TODAY)
    assert "plan-accept" in raised.value.message
    # The directive names the acceptance routes (accept-plan after Planning, accept --direct for an eligible draft),
    # never a hand-set status.
    assert raised.value.fix is not None and "devkit spec proposal accept-plan" in raised.value.fix
    assert "devkit spec proposal accept --direct" in raised.value.fix
    assert "set status: accepted" not in raised.value.fix
    assert proposal.is_file() and not (workspace / "specs").exists()


@pytest.mark.contract("CAP-DLV-proposal-planning#approval-is-explicit-and-recorded")
def test_a_proposal_marked_for_decomposition_is_never_handed_off(workspace: Path) -> None:
    proposal = _new(workspace, "large")
    accept(proposal, "\nneeds_decompose: true")
    with pytest.raises(ProposalNeedsDecomposeError) as raised:
        handoff_proposal(workspace, "large", today=TODAY)
    assert raised.value.code == "SPEC_PROPOSAL_NEEDS_DECOMPOSE"
    assert proposal.is_file() and not (workspace / "specs").exists()


def test_unknown_proposal(workspace: Path) -> None:
    with pytest.raises(ProposalNotFoundError):
        handoff_proposal(workspace, "nothing", today=TODAY)


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting", "CAP-DLV-proposal-planning#rewriting-never-fails-a-handoff")
def test_rewrites_links_into_the_bundle(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "linked", title="Linked Proposal", with_target_docs=True)
    bundle = proposal.parent
    CreateProposalDecisionUseCase().execute(workspace, "linked", "Pick Engine")
    write("docs/behavior/capabilities/lifecycle/CAP-X.md", "# cap\n")
    write(
        "docs/work/proposals/PROP-linked/materials/survey.md",
        "# Survey\n"
        "[back](../proposal.md) [padr](../decisions/PADR-pick-engine.md#sec) [cap](../../../../behavior/capabilities/lifecycle/CAP-X.md)\n"
        "[dirlink](../) [sibling](./notes.md)\n",
    )
    write("docs/work/proposals/PROP-linked/materials/notes.md", "# notes\n")
    other = _new(workspace, "other", title="Other")
    other.write_text(
        "# Other\n"
        "See [prop](../PROP-linked/proposal.md), [blueprint](../PROP-linked/target-docs.md), "
        "[padr](../PROP-linked/decisions/PADR-pick-engine.md), [mat](../PROP-linked/materials/survey.md), "
        "[dir](../PROP-linked/).\n"
        "Ambiguous: [decisions](../PROP-linked/decisions/) and [missing](../PROP-linked/materials/absent/x.md).\n"
        "Keep: [ext](https://example.com/PROP-linked/proposal.md) [anchor](#top) [abs](/docs/work/proposals/PROP-linked/proposal.md)\n"
        "```md\n[code](../PROP-linked/proposal.md)\n```\n",
        encoding="utf-8",
    )
    write("specs/note.md", "[p](../docs/work/proposals/PROP-linked/proposal.md)\n")
    accept(proposal)

    result = handoff_proposal(workspace, "linked", today=TODAY)

    spec_rel = f"{SPEC}-linked"
    mat_rel = f"docs/reference/materials/{MONTH}/{STAMP}-linked"
    assert set(result.rewritten_files) == {
        f"{mat_rel}/survey.md",
        "docs/work/proposals/PROP-other/proposal.md",
        "specs/note.md",
        f"docs/direction/decisions/{MONTH}/{STAMP}-pick-engine.md",
        f"{spec_rel}/target-docs.md",
    }
    assert [u.to_dict() for u in result.unresolved] == [
        {
            "path": "docs/work/proposals/PROP-other/proposal.md",
            "line": 3,
            "kind": "link",
            "target": "../PROP-linked/decisions/",
            "reason": "unmapped",
        },
        {
            "path": "docs/work/proposals/PROP-other/proposal.md",
            "line": 6,
            "kind": "link",
            "target": "../PROP-linked/proposal.md",
            "reason": "review",
        },
    ]
    assert "SPEC_PROPOSAL_LINK_UNRESOLVED" in _codes(result)

    got = other.read_text(encoding="utf-8")
    assert f"[prop](../../../../{spec_rel}/spec.md)" in got
    assert f"[blueprint](../../../../{spec_rel}/target-docs.md)" in got
    assert f"[padr](../../../direction/decisions/{MONTH}/{STAMP}-pick-engine.md)" in got
    assert f"[mat](../../../reference/materials/{MONTH}/{STAMP}-linked/survey.md)" in got
    assert f"[dir](../../../../{spec_rel}/)" in got  # the trailing slash is kept
    assert "[decisions](../PROP-linked/decisions/)" in got
    # A link into the moved materials keeps pointing into them, as broken as before.
    assert f"[missing](../../../reference/materials/{MONTH}/{STAMP}-linked/absent/x.md)" in got
    assert (
        "[ext](https://example.com/PROP-linked/proposal.md) [anchor](#top) [abs](/docs/work/proposals/PROP-linked/proposal.md)"
        in got
    )
    assert "```md\n[code](../PROP-linked/proposal.md)\n```" in got

    material = (workspace / mat_rel / "survey.md").read_text(encoding="utf-8")
    assert f"[back](../../../../../{spec_rel}/spec.md)" in material
    assert f"[padr](../../../../direction/decisions/{MONTH}/{STAMP}-pick-engine.md#sec)" in material
    assert "[cap](../../../../behavior/capabilities/lifecycle/CAP-X.md)" in material
    assert f"[dirlink](../../../../../{spec_rel}/)" in material
    assert "[sibling](./notes.md)" in material
    assert (workspace / "specs/note.md").read_text(encoding="utf-8") == f"[p]({MONTH}/{STAMP}-linked/spec.md)\n"
    rewritten = {(r.path, r.line, r.old): r.new for r in result.rewritten if r.kind == "link"}
    assert (
        rewritten[("specs/note.md", 1, "../docs/work/proposals/PROP-linked/proposal.md")]
        == f"{MONTH}/{STAMP}-linked/spec.md"
    )
    assert not bundle.exists()


@pytest.mark.contract("CAP-DLV-proposal-handoff#spec-bundle")
def test_carries_the_proposal_body(workspace: Path, write: Write) -> None:
    write("docs/behavior/capabilities/lifecycle/CAP-X.md", "# cap\n")
    write(
        "docs/work/proposals/PROP-carry/proposal.md",
        """---
id: PROP-carry
title: Carry Me
status: accepted
created_at: 2026-10-06
target_area: capabilities/lifecycle/
milestone: "v0.5: First"
boundaries:
  owns:
    - src/scaffold/
    - docs/work/proposals/PROP-carry/
    - docs/work/proposals/PROP-carry
    - docs/work/proposals/PROP-carry-other/
    - capabilities/lifecycle/
  excludes:
    - docs/decisions/
---

# [PROP-carry] Carry Me

Intro paragraph before any H2 with a link to [CAP-X](../../../behavior/capabilities/lifecycle/CAP-X.md).

## Origin and Reason for Handoff

Why this exists. See also [notes](materials/notes.md).

### Detail heading

Nested detail.

---

## Remaining Scope

1. Do the thing.

## Expected Acceptance Checks

- **Given** a bundle, **When** handoff runs, **Then** the body is carried.
- **Given** nothing, **When** handoff runs, **Then** a placeholder exists.

## Non-Goals

1. **Scope Excluded**: Parsing meaning.
   - **Rationale**: Deterministic only.

## Resume Conditions and Dependencies

- Needs nothing.
""",
    )
    write("docs/work/proposals/PROP-carry/materials/notes.md", "# notes\n")
    write(
        "docs/work/proposals/PROP-carry/target-docs.md",
        "---\nid: PROP-carry-target\ntitle: t\nstatus: draft\n---\n\n# blueprint\n\n[cap](../../../behavior/capabilities/lifecycle/CAP-X.md)\n",
    )

    result = handoff_proposal(workspace, "carry", today=TODAY)

    spec = (spec_dir(workspace, "carry") / "spec.md").read_text(encoding="utf-8")
    assert "## 1. Problem Statement & Motivation\n\nHanded off from proposal PROP-carry on 2026-10-13." in spec
    assert "milestone:" not in spec
    assert (
        "Intro paragraph before any H2 with a link to [CAP-X](../../../docs/behavior/capabilities/lifecycle/CAP-X.md)."
        in spec
    )
    assert (
        "### Origin and Reason for Handoff\n\nWhy this exists. See also "
        f"[notes](../../../docs/reference/materials/{MONTH}/{STAMP}-carry/notes.md).\n\n#### Detail heading"
    ) in spec
    assert "## 3. Non-Goals\n\n1. **Scope Excluded**: Parsing meaning." in spec
    assert "### Non-Goals" not in spec
    assert (
        "## 4. Acceptance Criteria & Behavioral Contracts\n\n"
        "### Scenario 1 [AC-01]: Carried from proposal\n- **Given** a bundle"
    ) in spec
    assert "\n### Scenario 2 [AC-02]: Carried from proposal\n- **Given** nothing" in spec
    assert "### Expected Acceptance Checks" not in spec
    assert "### Remaining Scope\n\n1. Do the thing." in spec
    assert "### Resume Conditions and Dependencies\n\n- Needs nothing." in spec
    assert "\n---\n\n## Remaining Scope" not in spec

    plan = (spec_dir(workspace, "carry") / "plan.md").read_text(encoding="utf-8")
    # The handoff removes the proposal's own directory, so no boundary names it; a sibling sharing its prefix stays.
    assert (
        "### Planned Boundaries:\n- `src/scaffold/`\n- `docs/work/proposals/PROP-carry-other/`\n"
        "- `capabilities/lifecycle/`\n\n### Excluded Boundaries:\n- `docs/decisions/`\n"
    ) in plan
    tasks = (spec_dir(workspace, "carry") / "tasks.md").read_text(encoding="utf-8")
    assert (
        "  - **_Boundary**: src/scaffold/, docs/work/proposals/PROP-carry-other/, capabilities/lifecycle/\n"
        "  - _Requirements: AC-01, AC-02_"
    ) in tasks
    blueprint = (spec_dir(workspace, "carry") / "target-docs.md").read_text(encoding="utf-8")
    assert "[cap](../../../docs/behavior/capabilities/lifecycle/CAP-X.md)" in blueprint
    assert f"{SPEC}-carry/spec.md" in result.rewritten_files
    assert f"{SPEC}-carry/target-docs.md" in result.rewritten_files
    assert result.unresolved == []


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting", "CAP-DLV-proposal-planning#rewriting-never-fails-a-handoff")
def test_rewrites_id_references_and_provenance(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "ref-test", title="Test", with_target_docs=True)
    CreateProposalDecisionUseCase().execute(workspace, "ref-test", "Choose parser")
    accept(proposal)
    with proposal.open("a", encoding="utf-8") as handle:
        handle.write("\n[PADR-choose-parser]\n")
    write(
        "docs/consumer.md",
        "---\nid: UC-consumer\nspec: SPEC-other\n---\n[PROP-ref-test] [PADR-choose-parser]\n"
        "Historical PROP-ref-test and `[PROP-ref-test]`\n```\n[PADR-choose-parser]\n```\n",
    )
    write("docs/README.md", "# Docs\n[PROP-ref-test]\n")

    result = handoff_proposal(workspace, "ref-test", today=TODAY)

    assert result.unresolved == []
    consumer = (workspace / "docs/consumer.md").read_text(encoding="utf-8")
    assert "`SPEC-ref-test` `ADR-choose-parser`" in consumer
    assert "Historical PROP-ref-test and `[PROP-ref-test]`" in consumer
    assert "```\n[PADR-choose-parser]\n```" in consumer
    assert "`SPEC-ref-test`" in (workspace / "docs/README.md").read_text(encoding="utf-8")
    adr = (workspace / result.decisions[0].path).read_text(encoding="utf-8")
    assert "proposal: SPEC-ref-test" in adr
    assert "spec: SPEC-ref-test" in (spec_dir(workspace, "ref-test") / "plan.md").read_text(encoding="utf-8")
    ids = {(r.path, r.line, r.old, r.new) for r in result.rewritten if r.kind == "id"}
    assert ("docs/consumer.md", 5, "PROP-ref-test", "SPEC-ref-test") in ids
    assert ("docs/consumer.md", 5, "PADR-choose-parser", "ADR-choose-parser") in ids
    assert ("docs/README.md", 2, "PROP-ref-test", "SPEC-ref-test") in ids
    assert not any(path == "docs/consumer.md" and line in (6, 8) for path, line, _, _ in ids)
    assert "SPEC_PROPOSAL_REFS_REWRITTEN" in _codes(result)


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting", "CAP-DOCS-document-model#marker-lookalikes")
def test_handoff_changes_no_capability_file_with_a_legacy_marker(workspace: Path, write: Write) -> None:
    """``SPEC-decouple-planned-rule-markers`` AC-08: a marker yields no reference, so handoff leaves it as written."""
    proposal = _new(workspace, "marked", title="Marked")
    accept(proposal)
    text = (
        "---\nid: CAP-A-x\nstatus: active\n---\n1. **Some Rule**: [planned: PROP-marked] WHEN x\n"
        "2. **Other**: text [planned: PROP-marked]\n3. **Bare**: [planned] text\n"
    )
    write("docs/behavior/capabilities/a/CAP-A-x.md", text)

    result = handoff_proposal(workspace, "marked", today=TODAY)

    assert (workspace / "docs/behavior/capabilities/a/CAP-A-x.md").read_text(encoding="utf-8") == text
    assert not [r for r in result.rewritten if r.path == "docs/behavior/capabilities/a/CAP-A-x.md"]


@pytest.mark.contract("CAP-DLV-proposal-planning#removal-last")
def test_carries_the_files_nothing_else_carries(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "relative")
    write("docs/work/proposals/PROP-relative/decisions/unpromoted.md", "---\nid: PADR-unpromoted\n---\n")
    write("docs/work/proposals/PROP-relative/notes.md", "# Notes\n[back](proposal.md) [mat](materials/a.md)\n")
    write("docs/work/proposals/PROP-relative/diagram.png", "png")
    write("docs/work/proposals/PROP-relative/materials/a.md", "# a\n")
    write("docs/README.md", "[PROP-relative] [PADR-unpromoted] [notes](work/proposals/PROP-relative/notes.md)\n")
    accept(proposal)

    result = handoff_proposal(workspace, "relative", today=TODAY)

    mat_rel = f"docs/reference/materials/{MONTH}/{STAMP}-relative"
    assert result.materials == mat_rel
    assert (workspace / mat_rel / "decisions/unpromoted.md").is_file()
    assert (workspace / mat_rel / "diagram.png").read_text() == "png"
    assert (workspace / mat_rel / "a.md").is_file()
    notes = (workspace / mat_rel / "notes.md").read_text(encoding="utf-8")
    assert f"[back](../../../../../{SPEC}-relative/spec.md) [mat](a.md)" in notes
    readme = (workspace / "docs/README.md").read_text(encoding="utf-8")
    assert "`SPEC-relative`" in readme and "[PADR-unpromoted]" in readme
    assert f"[notes](reference/materials/{MONTH}/{STAMP}-relative/notes.md)" in readme
    assert result.unresolved == []
    assert not proposal.parent.exists()


def test_carried_files_only_need_a_materials_target(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "loose")
    write("docs/work/proposals/PROP-loose/notes.md", "# Notes\n")
    accept(proposal)
    result = handoff_proposal(workspace, "loose", today=TODAY)
    mat_rel = f"docs/reference/materials/{MONTH}/{STAMP}-loose"
    assert result.materials == mat_rel
    assert (workspace / mat_rel / "notes.md").is_file()


def test_refuses_a_carried_file_that_clashes_with_materials(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "dup")
    write("docs/work/proposals/PROP-dup/notes.md", "# root\n")
    write("docs/work/proposals/PROP-dup/materials/notes.md", "# material\n")
    accept(proposal)
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "dup", today=TODAY)
    assert raised.value.target_files == ("docs/work/proposals/PROP-dup/notes.md",)
    assert raised.value.to_dict()["advisory"]["mode"] == "BLOCKED"  # a clash inside the proposal, not a merge
    assert proposal.is_file() and not (workspace / "specs").exists()


@pytest.mark.contract("CAP-DLV-proposal-planning#promoted-decisions-are-accepted")
def test_promotes_a_draft_status_with_a_comment(workspace: Path) -> None:
    proposal = _new(workspace, "commented")
    CreateProposalDecisionUseCase().execute(workspace, "commented", "Pick One")
    padr = proposal.parent / "decisions/PADR-pick-one.md"
    text = padr.read_text(encoding="utf-8")
    assert "\nstatus: draft\n" in text
    padr.write_text(text.replace("\nstatus: draft\n", "\nstatus: draft  # draft | accepted\n", 1), encoding="utf-8")
    accept(proposal)
    handoff_proposal(workspace, "commented", today=TODAY)
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-pick-one.md").read_text(encoding="utf-8")
    assert "\nstatus: accepted  # draft | accepted\n" in adr


LEGACY_BLOCK = "- **Status**: Draft\n- **Date**: 2026-01-01\n\n---\n\n"


def _with_legacy_block(padr: Path, block: str = LEGACY_BLOCK, before: str = "") -> str:
    """Write the body block a pre-upgrade scaffold put below the H1 into ``padr``; return the H1 line."""
    text = padr.read_text(encoding="utf-8")
    heading = text.index("\n# [") + 1
    h1_end = text.index("\n\n", heading) + 2
    padr.write_text(text[:h1_end] + before + block + text[h1_end:], encoding="utf-8")
    return text[heading : h1_end - 2]


@pytest.mark.contract("CAP-DLV-proposal-handoff#padr-promotion")
def test_promotion_deletes_the_legacy_scaffold_block(workspace: Path) -> None:
    # ADR-frontmatter-only-decision-status: a PADR scaffolded before the change reaches the ledger without its block.
    proposal = _new(workspace, "legacy")
    CreateProposalDecisionUseCase().execute(workspace, "legacy", "Store format")
    padr = proposal.parent / "decisions/PADR-store-format.md"
    _with_legacy_block(padr, LEGACY_BLOCK.replace("Draft", "Proposed"))
    accept(proposal)
    handoff_proposal(workspace, "legacy", today=TODAY)
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-store-format.md").read_text(encoding="utf-8")
    assert "\nstatus: accepted\n" in adr
    assert "- **Status**" not in adr and "- **Date**" not in adr
    assert "# [ADR-store-format] Store format\n\n## 1. Context & Problem Statement\n" in adr
    assert "\n---\n" not in adr[adr.index("# [ADR-store-format]") :]


def test_promotion_keeps_the_list_and_separator_when_other_items_remain(workspace: Path) -> None:
    proposal = _new(workspace, "kept")
    CreateProposalDecisionUseCase().execute(workspace, "kept", "Store format")
    padr = proposal.parent / "decisions/PADR-store-format.md"
    _with_legacy_block(padr, LEGACY_BLOCK.replace("\n\n---", "\n- **Follow-up**: revisit\n\n---"))
    accept(proposal)
    handoff_proposal(workspace, "kept", today=TODAY)
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-store-format.md").read_text(encoding="utf-8")
    assert "# [ADR-store-format] Store format\n\n- **Follow-up**: revisit\n\n---\n\n## 1. Context" in adr


def test_promotion_leaves_fenced_and_commented_status_lines_unchanged(workspace: Path) -> None:
    # A fenced example and an HTML comment are never the scaffold block; the PADR's own block is still deleted.
    proposal = _new(workspace, "examples")
    CreateProposalDecisionUseCase().execute(workspace, "examples", "Store format")
    padr = proposal.parent / "decisions/PADR-store-format.md"
    comment = "<!--\n- **Status**: Draft\n-->\n\n"
    _with_legacy_block(padr, before=comment)
    example = "```yaml\n---\nstatus: draft\n---\n- **Status**: Draft\n```\n"
    padr.write_text(padr.read_text(encoding="utf-8") + "\n## Example\n\n" + example, encoding="utf-8")
    accept(proposal)
    handoff_proposal(workspace, "examples", today=TODAY)
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-store-format.md").read_text(encoding="utf-8")
    assert "\nstatus: accepted" in adr and "- **Date**" not in adr
    assert "# [ADR-store-format] Store format\n\n" + comment + "## 1. Context" in adr
    assert adr.endswith(example)
    assert "Accepted" not in adr


def test_a_status_line_with_a_trailing_comment_is_deleted_with_its_block(workspace: Path) -> None:
    proposal = _new(workspace, "noted")
    CreateProposalDecisionUseCase().execute(workspace, "noted", "Store format")
    padr = proposal.parent / "decisions/PADR-store-format.md"
    _with_legacy_block(padr, LEGACY_BLOCK.replace("Draft\n", "Draft <!-- todo -->\n", 1))
    accept(proposal)
    handoff_proposal(workspace, "noted", today=TODAY)
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-store-format.md").read_text(encoding="utf-8")
    assert "todo" not in adr and "- **Status**" not in adr
    assert "# [ADR-store-format] Store format\n\n## 1. Context" in adr


def test_a_padr_without_the_block_keeps_its_body(workspace: Path) -> None:
    proposal = _new(workspace, "plain")
    CreateProposalDecisionUseCase().execute(workspace, "plain", "Store format")
    padr = proposal.parent / "decisions/PADR-store-format.md"
    body = "\n## Notes\n\n- **Status**: Draft is a word here, not the block.\n"
    padr.write_text(padr.read_text(encoding="utf-8") + body, encoding="utf-8")
    text = padr.read_text(encoding="utf-8")
    accept(proposal)
    handoff_proposal(workspace, "plain", today=TODAY)
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-store-format.md").read_text(encoding="utf-8")
    heading = text.index("\n# [")
    assert adr[adr.index("\n# [") :] == text[heading:].replace("PADR-store-format", "ADR-store-format")


def test_promotes_a_padr_id_with_uppercase_and_underscore(workspace: Path) -> None:
    proposal = _new(workspace, "grammar")
    (proposal.parent / "decisions").mkdir(exist_ok=True)
    (proposal.parent / "decisions/PADR-Store_format.md").write_text(
        "---\nid: PADR-Store_format\ntitle: X\nstatus: draft\n---\n\n# [PADR-Store_format] X\n", encoding="utf-8"
    )
    accept(proposal)
    result = handoff_proposal(workspace, "grammar", today=TODAY)
    assert [(d.id, d.padr) for d in result.decisions] == [("ADR-Store_format", "PADR-Store_format")]
    adr = (workspace / result.decisions[0].path).read_text(encoding="utf-8")
    assert "id: ADR-Store_format" in adr and "# [ADR-Store_format] X" in adr and "PADR-" not in adr


def test_a_proposal_without_its_id_names_the_missing_id(write: Write, workspace: Path) -> None:
    write("docs/work/proposals/PROP-beta.md", "---\ntitle: Beta\nstatus: accepted\n---\n\n# Beta\n")
    with pytest.raises(ProposalInvalidError) as raised:
        handoff_proposal(workspace, "beta", today=TODAY)
    assert "id: PROP-beta" in raised.value.message and "depends_on" not in raised.value.message
    assert raised.value.target_files == ("docs/work/proposals/PROP-beta.md",)


def test_promoted_adrs_keep_working_links(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "adr-links")
    CreateProposalDecisionUseCase().execute(workspace, "adr-links", "Pick A")
    CreateProposalDecisionUseCase().execute(workspace, "adr-links", "Pick B")
    write("docs/behavior/capabilities/x/CAP-X.md", "# cap\n")
    padr = proposal.parent / "decisions/PADR-pick-a.md"
    padr.write_text(
        padr.read_text(encoding="utf-8")
        + "\n[cap](../../../../behavior/capabilities/x/CAP-X.md) [b](PADR-pick-b.md) [p](../proposal.md)\n"
        "Supersedes `PADR-pick-b`; unrelated to `PADR-elsewhere`.\n",
        encoding="utf-8",
    )
    accept(proposal)

    result = handoff_proposal(workspace, "adr-links", today=TODAY)

    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-pick-a.md").read_text(encoding="utf-8")
    assert (
        f"[cap](../../../behavior/capabilities/x/CAP-X.md) [b]({STAMP}-pick-b.md) [p](../../../../{SPEC}-adr-links/spec.md)"
        in adr
    )
    assert "Supersedes `ADR-pick-b`; unrelated to `PADR-elsewhere`." in adr
    assert result.unresolved == []


OLD_ADR = "docs/direction/decisions/2026-09/20260901-old.md"
OLD_TEXT = "---\nid: ADR-old\nstatus: accepted\ncreated_at: 2026-09-01\n---\n\n# [ADR-old] Old\n\nThe old decision.\n"
Y = "For parsers, we pick A, to parse faster, accepting a rewrite."


def _superseding(workspace: Path, slug: str, title: str, supersedes: str, *, summary: str | None = Y) -> Path:
    """A PADR of the proposal ``slug`` whose ``supersedes`` is ``supersedes`` (the frontmatter value, as written);
    returns the proposal.md."""
    proposal = workspace / f"docs/work/proposals/PROP-{slug}/proposal.md"
    if not proposal.exists():
        proposal = _new(workspace, slug)
    created = CreateProposalDecisionUseCase().execute(workspace, slug, title, summary=summary)
    padr = workspace / created.path
    scaffolded = padr.read_text(encoding="utf-8")
    placeholder = next(line for line in scaffolded.splitlines() if line.startswith("# supersedes:"))
    text = scaffolded.replace(placeholder, f"supersedes: {supersedes}")
    import re

    for target in re.findall(r"ADR-[a-z-]+", supersedes):
        text += f"\nSupersedes in part `{target}`: the `parser` choice for {title}.\n"
    padr.write_text(text, encoding="utf-8")
    return proposal


@pytest.mark.contract("CAP-DLV-proposal-handoff#padr-promotion")
def test_a_padr_supersedes_reaches_the_adr_and_the_named_adr_gets_the_pointer(workspace: Path, write: Write) -> None:
    # SPEC-proposal-scaffold-and-handoff-pointers: the partly replaced ADR keeps its status and text and gains the one
    # line RULE-decision-supersession needs, below its heading, so the handoff commit passes the gate.
    write(OLD_ADR, OLD_TEXT)
    accept(_superseding(workspace, "partial", "Pick A", "[ADR-old]"))

    result = handoff_proposal(workspace, "partial", today=TODAY)

    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-pick-a.md").read_text(encoding="utf-8")
    meta = parse(adr).data
    assert meta is not None and meta["supersedes"] == ["ADR-old"]
    assert (workspace / OLD_ADR).read_text(encoding="utf-8") == OLD_TEXT.replace(
        "# [ADR-old] Old\n",
        "# [ADR-old] Old\n\nSuperseded in part by `ADR-pick-a`: the `parser` choice for Pick A.\n",
        1,
    )
    assert [p.to_dict() for p in result.pointers] == [
        {"adr": "ADR-old", "path": OLD_ADR, "line": 9, "by": "ADR-pick-a"}
    ]


def test_a_commented_heading_line_before_the_h1_is_not_the_heading(workspace: Path, write: Write) -> None:
    # review-01 P3: a "# " line inside an HTML comment must not receive the pointer, where no rule would see it.
    commented = OLD_TEXT.replace("# [ADR-old] Old\n", "<!--\n# draft title, superseded\n-->\n\n# [ADR-old] Old\n", 1)
    write(OLD_ADR, commented)
    accept(_superseding(workspace, "commented", "Pick A", "[ADR-old]"))
    result = handoff_proposal(workspace, "commented", today=TODAY)
    text = (workspace / OLD_ADR).read_text(encoding="utf-8")
    assert text == commented.replace(
        "# [ADR-old] Old\n",
        "# [ADR-old] Old\n\nSuperseded in part by `ADR-pick-a`: the `parser` choice for Pick A.\n",
        1,
    )
    assert [(p.line, p.by) for p in result.pointers] == [(13, "ADR-pick-a")]


def test_a_pointer_already_present_is_not_written_twice(workspace: Path, write: Write) -> None:
    present = OLD_TEXT.replace("The old decision.", "Superseded in part by `ADR-pick-a`: the parser choice.", 1)
    write(OLD_ADR, present)
    accept(_superseding(workspace, "rerun", "Pick A", "[ADR-old]"))
    result = handoff_proposal(workspace, "rerun", today=TODAY)
    assert (workspace / OLD_ADR).read_text(encoding="utf-8") == present and result.pointers == []


def test_a_pointer_naming_an_alias_of_the_promoted_adr_counts(workspace: Path, write: Write) -> None:
    present = OLD_TEXT.replace("The old decision.", "Superseded in part by `ADR-pick-first`: the parser choice.", 1)
    write(OLD_ADR, present)
    proposal = _superseding(workspace, "aliased", "Pick A", "[ADR-old]")
    padr = proposal.parent / "decisions/PADR-pick-a.md"
    padr.write_text(
        padr.read_text(encoding="utf-8").replace("status: draft\n", "status: draft\naliases: [PADR-pick-first]\n", 1)
    )
    accept(proposal)
    result = handoff_proposal(workspace, "aliased", today=TODAY)
    assert (workspace / OLD_ADR).read_text(encoding="utf-8") == present and result.pointers == []


def test_targets_the_pointer_rule_does_not_need_are_left_alone(workspace: Path, write: Write) -> None:
    done = "---\nid: ADR-done\nstatus: superseded\nsuperseded_by: ADR-other\n---\n\n# [ADR-done] Done\n"
    write("docs/direction/decisions/2026-09/20260901-done.md", done)
    cap = "---\nid: CAP-X-thing\nstatus: active\n---\n\n# [CAP-X-thing] Thing\n"
    write("docs/behavior/capabilities/x/CAP-X-thing.md", cap)
    accept(_superseding(workspace, "skips", "Pick A", "[ADR-done, ADR-gone, CAP-X-thing]"))

    result = handoff_proposal(workspace, "skips", today=TODAY)

    assert result.pointers == []
    assert (workspace / "docs/direction/decisions/2026-09/20260901-done.md").read_text(encoding="utf-8") == done
    assert (workspace / "docs/behavior/capabilities/x/CAP-X-thing.md").read_text(encoding="utf-8") == cap
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-pick-a.md").read_text(encoding="utf-8")
    meta = parse(adr).data
    assert meta is not None and meta["supersedes"] == ["ADR-done", "ADR-gone", "CAP-X-thing"]


def test_a_pointer_without_a_summary_still_copies_the_statement(workspace: Path, write: Write) -> None:
    write(OLD_ADR, OLD_TEXT)
    accept(_superseding(workspace, "titled", "Pick A", "ADR-old", summary=None))
    handoff_proposal(workspace, "titled", today=TODAY)
    assert "\nSuperseded in part by `ADR-pick-a`: the `parser` choice for Pick A.\n" in (workspace / OLD_ADR).read_text(
        encoding="utf-8"
    )


def test_two_superseders_of_one_adr_write_two_pointers_in_decision_order(workspace: Path, write: Write) -> None:
    write(OLD_ADR, OLD_TEXT)
    proposal = _superseding(workspace, "twice", "Pick A", "[ADR-old]")
    _superseding(workspace, "twice", "Pick B", "[ADR-old]", summary="For B, we pick B, to be B, accepting B.")
    accept(proposal)
    result = handoff_proposal(workspace, "twice", today=TODAY)
    text = (workspace / OLD_ADR).read_text(encoding="utf-8")
    assert text == OLD_TEXT.replace(
        "# [ADR-old] Old\n",
        "# [ADR-old] Old\n\nSuperseded in part by `ADR-pick-a`: the `parser` choice for Pick A.\n\n"
        "Superseded in part by `ADR-pick-b`: the `parser` choice for Pick B.\n",
        1,
    )
    assert [(p.by, p.line) for p in result.pointers] == [("ADR-pick-a", 9), ("ADR-pick-b", 11)]


def test_adjacent_statements_each_reach_only_their_own_adr(workspace: Path, write: Write) -> None:
    # FB-handoff-misplaces-adjacent-partial-statements: two statement lines without a blank line between them stay
    # two statements, so neither pointer copies the other's line.
    other_adr = "docs/direction/decisions/2026-09/20260902-older.md"
    older = OLD_TEXT.replace("ADR-old", "ADR-older").replace("2026-09-01", "2026-09-02")
    write(OLD_ADR, OLD_TEXT)
    write(other_adr, older)
    proposal = _superseding(workspace, "adjacent", "Pick A", "[ADR-old, ADR-older]")
    padr = proposal.parent / "decisions/PADR-pick-a.md"
    text = padr.read_text(encoding="utf-8")
    joined = "for Pick A.\nSupersedes in part `ADR-older`"
    padr.write_text(text.replace("for Pick A.\n\nSupersedes in part `ADR-older`", joined, 1), encoding="utf-8")
    assert joined in padr.read_text(encoding="utf-8")
    accept(proposal)

    handoff_proposal(workspace, "adjacent", today=TODAY)

    for path, target, original in ((OLD_ADR, "ADR-old", OLD_TEXT), (other_adr, "ADR-older", older)):
        assert (workspace / path).read_text(encoding="utf-8") == original.replace(
            f"# [{target}] Old\n",
            f"# [{target}] Old\n\nSuperseded in part by `ADR-pick-a`: the `parser` choice for Pick A.\n",
            1,
        )


@pytest.mark.contract("CAP-DLV-proposal-planning#roll-back-a-failed-write")
def test_a_failed_write_restores_the_pointed_adr(workspace: Path, write: Write) -> None:
    write(OLD_ADR, OLD_TEXT)
    proposal = _superseding(workspace, "undo", "Pick A", "[ADR-old]")
    write("docs/work/proposals/PROP-undo/materials/a.md", "# a\n")
    original = "---\nid: MS-retain\nstatus: active\nproposals: [PROP-undo]\n---\n"
    milestone = write("docs/work/roadmap/MS-retain.md", original)
    accept(proposal)
    write(
        f"docs/reference/materials/{MONTH}", "not a directory\n"
    )  # the materials move, after the pointer write, fails
    with pytest.raises(ProposalHandoffError):
        handoff_proposal(workspace, "undo", today=TODAY)
    assert (workspace / OLD_ADR).read_text(encoding="utf-8") == OLD_TEXT
    assert milestone.read_text() == original
    assert proposal.is_file() and not (workspace / "specs" / MONTH).exists()


@pytest.mark.contract("CAP-DLV-proposal-planning#roll-back-a-failed-write")
@pytest.mark.parametrize("step", ["pointer", "before-rename", "after-rename"])
def test_an_interrupted_handoff_is_rolled_back(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, step: str
) -> None:
    write(OLD_ADR, OLD_TEXT)
    accept(_superseding(workspace, "stop", "Pick A", "[ADR-old]"))
    write("docs/work/proposals/PROP-stop/materials/a.md", "# a\n")

    def files() -> dict[Path, bytes]:
        roots = (workspace / "docs", workspace / "specs")
        return {path: path.read_bytes() for root in roots for path in root.rglob("*") if path.is_file()}

    before = files()
    rename, write_text = os.rename, Path.write_text
    pending = [step]  # The roll-back uses the same functions, so interrupt once.

    def interrupted_rename(source: Path, destination: Path) -> None:
        if pending == ["before-rename"] and pending.pop():
            raise KeyboardInterrupt
        rename(source, destination)
        if pending == ["after-rename"] and pending.pop():
            raise KeyboardInterrupt

    def interrupted_write(path: Path, text: str, encoding: str | None = None) -> int:
        count = write_text(path, text, encoding=encoding)
        if path == workspace / OLD_ADR and pending == ["pointer"] and pending.pop():
            raise KeyboardInterrupt
        return count

    with monkeypatch.context() as patch:
        patch.setattr("devkit_spec.features.proposals.usecases.specs.os.rename", interrupted_rename)
        patch.setattr(Path, "write_text", interrupted_write)
        with pytest.raises(KeyboardInterrupt):
            handoff_proposal(workspace, "stop", today=TODAY)
    assert not pending
    assert files() == before
    assert not (workspace / "specs" / MONTH).exists()
    assert handoff_proposal(workspace, "stop", today=TODAY).pointers


@pytest.mark.contract("CAP-DLV-proposal-planning#roll-back-a-failed-write")
def test_an_interrupt_reports_a_decision_it_could_not_restore(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    write(OLD_ADR, OLD_TEXT)
    accept(_superseding(workspace, "stop", "Pick A", "[ADR-old]"))
    write_text = Path.write_text
    writes: list[str] = []

    def interrupted_write(path: Path, text: str, encoding: str | None = None) -> int:
        if path != workspace / OLD_ADR:
            return write_text(path, text, encoding=encoding)
        writes.append(text)
        if len(writes) == 2:
            raise PermissionError("read-only")
        write_text(path, text, encoding=encoding)
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(Path, "write_text", interrupted_write)
        with pytest.raises(KeyboardInterrupt):
            handoff_proposal(workspace, "stop", today=TODAY)
    (warning,) = [record for record in caplog.records if record.levelname == "WARNING"]
    assert OLD_ADR in warning.getMessage() and "read-only" in warning.getMessage()


def test_a_bundle_without_the_scaffold_directories_hands_off(workspace: Path) -> None:
    # SPEC-proposal-scaffold-and-handoff-pointers: new writes no decisions/ or materials/; handoff needs neither.
    proposal = _new(workspace, "bare-bundle")
    assert [path.name for path in proposal.parent.iterdir()] == ["proposal.md"]
    accept(proposal)
    result = handoff_proposal(workspace, "bare-bundle", today=TODAY)
    assert result.decisions == [] and result.materials is None and result.pointers == []
    assert (spec_dir(workspace, "bare-bundle") / "spec.md").is_file() and not proposal.parent.exists()


def test_an_unused_supersedes_placeholder_does_not_reach_the_adr(workspace: Path) -> None:
    proposal = _new(workspace, "plain")
    CreateProposalDecisionUseCase().execute(workspace, "plain", "Pick A")
    assert "# supersedes:" in (proposal.parent / "decisions/PADR-pick-a.md").read_text(encoding="utf-8")
    accept(proposal)

    handoff_proposal(workspace, "plain", today=TODAY)

    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-pick-a.md").read_text(encoding="utf-8")
    assert "supersedes" not in adr and "proposal: SPEC-plain\nstatus: accepted\n" in adr


def test_rewrites_code_span_paths_into_the_bundle(workspace: Path) -> None:
    proposal = _new(workspace, "span-paths")
    CreateProposalDecisionUseCase().execute(workspace, "span-paths", "Pick A")
    (proposal.parent / "materials").mkdir()
    (proposal.parent / "materials/notes.md").write_text("# Notes\n", encoding="utf-8")
    proposal.write_text(
        proposal.read_text(encoding="utf-8").replace(
            "## 3. Proposed Design & Impact",
            "## 3. Proposed Design & Impact\n\n- **Decisions**: `decisions/PADR-pick-a.md`, evidence in "
            "`materials/notes.md` and `materials/`; `src/app.py` stays.\n\n```text\n`materials/notes.md`\n```",
        ),
        encoding="utf-8",
    )
    padr = proposal.parent / "decisions/PADR-pick-a.md"
    padr.write_text(
        padr.read_text(encoding="utf-8") + "\nSee `materials/notes.md`; every draft has `materials/`.\n",
        encoding="utf-8",
    )
    accept(proposal)

    result = handoff_proposal(workspace, "span-paths", today=TODAY)

    materials = f"docs/reference/materials/{MONTH}/{STAMP}-span-paths"
    spec = (workspace / f"{SPEC}-span-paths/spec.md").read_text(encoding="utf-8")
    assert f"`ADR-pick-a`, evidence in `{materials}/notes.md` and `materials/`; `src/app.py` stays." in spec
    assert "```text\n`materials/notes.md`\n```" in spec
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-pick-a.md").read_text(encoding="utf-8")
    assert f"See `{materials}/notes.md`; every draft has `materials/`." in adr
    assert not any(item.old == "materials/" for item in result.rewritten)
    paths = [(item.old, item.new) for item in result.rewritten if item.kind == "path"]
    assert ("decisions/PADR-pick-a.md", "ADR-pick-a") in paths


def test_code_span_path_matching_stays_linear() -> None:
    from devkit_spec.features.proposals.services.rewrite import _CODE_SPAN_PATH

    long = "packages/devkit-development/src/devkit_spec/features/proposals/services/rewrite.py"
    started = time.monotonic()
    # A nested-quantifier pattern needed seconds for the 26-character case and doubled per character.
    assert _CODE_SPAN_PATH.search(f"`docs/{'a' * 26} x`") is None
    assert _CODE_SPAN_PATH.search(f"`{long}:256`") is None
    assert time.monotonic() - started < 0.5
    assert [m.group(1) for m in _CODE_SPAN_PATH.finditer(f"`{long}` `materials/`")] == [long, "materials/"]


def test_leaves_completed_bundles_alone(workspace: Path, write: Write) -> None:
    accept(_new(workspace, "history"))
    refs = "See [PROP-history] and [the proposal](../../../docs/work/proposals/PROP-history/proposal.md).\n"
    write("specs/2026-09/20260901-done/spec.md", "---\nid: SPEC-done\nstatus: completed\n---\n")
    write("specs/2026-09/20260901-done/reconcile.md", "---\nreconcile_id: REC-done\n---\n" + refs)
    write("specs/2026-09/20260902-active/spec.md", "---\nid: SPEC-active\nstatus: in-progress\n---\n")
    write("specs/2026-09/20260902-active/plan.md", "---\nid: PLAN-active\n---\n" + refs)
    # Feedback stays current after its bundle completes, so its references move with the handoff.
    write("specs/2026-09/20260901-done/feedback/x.md", "---\nid: FB-x\nstatus: open\n---\nSee [PROP-history].\n")

    result = handoff_proposal(workspace, "history", today=TODAY)

    assert refs in (workspace / "specs/2026-09/20260901-done/reconcile.md").read_text(encoding="utf-8")
    feedback = (workspace / "specs/2026-09/20260901-done/feedback/x.md").read_text(encoding="utf-8")
    assert "SPEC-history" in feedback and "PROP-history" not in feedback
    plan = (workspace / "specs/2026-09/20260902-active/plan.md").read_text(encoding="utf-8")
    assert "`SPEC-history`" in plan and "PROP-history" not in plan
    assert [path for path in result.rewritten_files if "20260901-done" in path] == [
        "specs/2026-09/20260901-done/feedback/x.md"
    ]


@pytest.mark.contract("CAP-DOCS-volatile-remarks#authored-resolution", "CAP-DLV-proposal-handoff#rewriting")
def test_leaves_remark_files_byte_identical(workspace: Path, write: Write) -> None:
    """``SPEC-handoff-skips-remark-files`` AC-01, AC-02: only authored edits and ``devkit docs remarks`` change a
    remark, so the handoff rewrites neither its IDs nor its links; other documents are rewritten as before."""
    accept(_new(workspace, "noted"))
    body = "---\nkind: caveat\ntargets: [PROP-noted]\n---\nSee [PROP-noted] and [it]({link}).\n"
    remarks = {
        "docs/remarks/alpha/noted-caveat.md": body.format(link="../../proposals/PROP-noted/proposal.md"),
        "docs/packages/pkg/remarks/beta/noted-hint.md": body.format(
            link="../../../../proposals/PROP-noted/proposal.md"
        ),
    }
    for path, text in remarks.items():
        write(path, text)
    write("docs/consumer.md", "# Consumer\n[PROP-noted]\n")

    result = handoff_proposal(workspace, "noted", today=TODAY)

    for path, text in remarks.items():
        assert (workspace / path).read_bytes() == text.encode("utf-8")
    assert not [r.path for r in result.rewritten if "/remarks/" in r.path]
    assert not [u.path for u in result.unresolved if "/remarks/" in u.path]
    assert "`SPEC-noted`" in (workspace / "docs/consumer.md").read_text(encoding="utf-8")


def _frontmatter_keys(text: str) -> list[str]:
    data = parse(text).data
    assert data is not None
    return list(data)


def test_marks_skeletons(workspace: Path) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    accept(_new(workspace, "marked"))
    result = handoff_proposal(workspace, "marked", today=TODAY)
    target = spec_dir(workspace, "marked")
    for name in ("spec.md", "plan.md", "tasks.md"):
        text = (target / name).read_text(encoding="utf-8")
        lines = text.split("\n")
        closing = lines.index("---", 1)
        assert lines[closing + 1] == SKELETON_MARKER, name
        assert text.count(SKELETON_MARKER) == 1, name
    spec = (target / "spec.md").read_text(encoding="utf-8")
    assert "\nworkflow: sdd-spec-feature\n" in spec
    assert "## 3. Non-Goals\n\n1. **Scope Excluded**: <what this change will not do>\n" in spec
    assert "### [AC-01] <scenario>\n- **Given** <precondition>\n" in spec
    assert _frontmatter_keys((target / "tasks.md").read_text(encoding="utf-8")) == ["id", "spec", "plan"]
    assert _frontmatter_keys((target / "plan.md").read_text(encoding="utf-8")) == ["id", "spec"]
    assert result.workflow == "sdd-spec-feature"
    assert result.next_command == f"uv run devkit workflow next --unit {SPEC}-marked"


@pytest.mark.contract(
    "CAP-DLV-proposal-handoff#workflow-binding",
    "CAP-DLV-proposal-planning#the-follow-up-workflow-comes-from-task-kind-effort-hints-stay-on-the-proposal",
)
def test_binds_the_proposal_workflow(workspace: Path) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    write_workflow(workspace, "sdd-spec-bugfix")
    accept(_new(workspace, "defect"), "\ntask_kind: bugfix")
    result = handoff_proposal(workspace, "defect", today=TODAY)
    spec = (spec_dir(workspace, "defect") / "spec.md").read_text(encoding="utf-8")
    assert "\nworkflow: sdd-spec-bugfix\n" in spec
    assert spec.startswith("---\nid: SPEC-defect\n")
    assert "kind" not in parse(spec).data  # type: ignore[operator]  # the bound workflow is the task-kind
    # sdd-spec-bugfix writes plan.md and tasks.md later; the scope they would carry lands in spec.md's notes.
    assert sorted(path.name for path in spec_dir(workspace, "defect").iterdir()) == ["spec.md"]
    assert (
        "## 5. Carried Proposal Notes" in spec
        and "### Target Area & Boundaries\n\n- Target Area: behavior/capabilities/<area>/\n"
        "- Planned Boundaries: `behavior/capabilities/<area>/`\n- Excluded Boundaries: `docs/direction/decisions/`\n"
        in spec
    )
    assert "### [AC-01] <scenario>" in spec
    assert result.workflow == "sdd-spec-bugfix" and "SPEC_PROPOSAL_UNBOUND" not in _codes(result)


@pytest.mark.contract("CAP-DLV-proposal-handoff#workflow-binding")
@pytest.mark.parametrize("definition", [None, WORKFLOW.format(id="sdd-spec-bugfix").replace("schema_version: 1", "")])
def test_an_unbindable_proposal_workflow_writes_nothing(workspace: Path, definition: str | None) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    if definition is not None:
        write_workflow(workspace, "sdd-spec-bugfix", definition)
    proposal = _new(workspace, "defect")
    accept(proposal, "\ntask_kind: bugfix")
    with pytest.raises(ProposalWorkflowError) as raised:
        handoff_proposal(workspace, "defect", today=TODAY)
    assert "bugfix" in raised.value.message
    assert proposal.is_file()
    assert not (workspace / "specs").exists()


def test_the_proposal_units_own_binding_is_not_carried(workspace: Path) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    write_workflow(workspace, "sdd-proposal", PROPOSAL_WORKFLOW)
    proposal = _new(workspace, "unit")
    assert "workflow: sdd-proposal" in proposal.read_text(encoding="utf-8")
    accept(proposal)
    record_acceptance(proposal)
    result = handoff_proposal(workspace, "unit", today=TODAY)
    assert result.workflow == "sdd-spec-feature"
    spec = parse((spec_dir(workspace, "unit") / "spec.md").read_text(encoding="utf-8")).data
    assert spec is not None and spec["workflow"] == "sdd-spec-feature" and "kind" not in spec


@pytest.mark.contract("CAP-DLV-proposal-handoff#workflow-binding")
def test_without_the_default_workflow_the_spec_stays_unbound(workspace: Path) -> None:
    accept(_new(workspace, "unbound"))
    result = handoff_proposal(workspace, "unbound", today=TODAY)
    assert "workflow_hash" not in (spec_dir(workspace, "unbound") / "spec.md").read_text(encoding="utf-8")
    assert result.workflow is None and result.next_command is None
    assert "SPEC_PROPOSAL_UNBOUND" in _codes(result)


@pytest.mark.contract("CAP-DLV-proposal-planning#a-proposal-and-a-spec-never-share-a-slug")
def test_refuses_a_slug_a_spec_already_uses(workspace: Path, write: Write) -> None:
    write("specs/2026-09/20260901-demo/spec.md", "---\nid: SPEC-demo\nstatus: completed\n---\n")
    proposal = write(
        "docs/work/proposals/PROP-demo/proposal.md",
        "---\nid: PROP-demo\ntitle: Demo\nstatus: accepted\n---\n# [PROP-demo] Demo\n",
    )
    with pytest.raises(ProposalSlugConflictError):
        handoff_proposal(workspace, "demo", today=TODAY)
    assert proposal.is_file()
    assert [p.name for p in (workspace / "specs").iterdir()] == ["2026-09"]


@pytest.mark.contract("CAP-DLV-proposal-planning#validate-everything-before-writing")
def test_refuses_to_overwrite_and_writes_nothing(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "clash")
    CreateProposalDecisionUseCase().execute(workspace, "clash", "Taken")
    write("docs/work/proposals/PROP-clash/materials/a.md", "# a\n")
    accept(proposal)
    existing = write(f"docs/direction/decisions/{MONTH}/{STAMP}-taken.md", "keep\n")
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "clash", today=TODAY)
    assert raised.value.target_files == (f"docs/direction/decisions/{MONTH}/{STAMP}-taken.md",)
    assert raised.value.to_dict()["advisory"]["mode"] == "BLOCKED"  # an existing target stays a guardrail
    assert existing.read_text(encoding="utf-8") == "keep\n"
    assert proposal.is_file() and (proposal.parent / "materials/a.md").is_file()
    assert not (workspace / "specs").exists()


def test_an_existing_spec_bundle_stays_a_guardrail(workspace: Path) -> None:
    proposal = _new(workspace, "taken")
    accept(proposal)
    existing = workspace / "specs" / MONTH / f"{STAMP}-taken"
    existing.mkdir(parents=True)
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "taken", today=TODAY)
    advisory = raised.value.to_dict()["advisory"]
    assert (advisory["code"], advisory["mode"], advisory["guardrail"]) == (
        "SPEC_PROPOSAL_TARGET_EXISTS",
        "BLOCKED",
        True,
    )
    assert raised.value.target_files == (existing.relative_to(workspace).as_posix(),)
    assert proposal.is_file() and list(existing.iterdir()) == []


def test_refuses_an_adr_id_another_document_declares(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "twice")
    CreateProposalDecisionUseCase().execute(workspace, "twice", "Same")
    accept(proposal)
    write("docs/direction/decisions/2026-01/20260101-same.md", "---\nid: ADR-same\n---\n")
    with pytest.raises(ProposalTargetExistsError):
        handoff_proposal(workspace, "twice", today=TODAY)
    assert proposal.is_file()


def test_a_failed_write_is_rolled_back(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "fails")
    CreateProposalDecisionUseCase().execute(workspace, "fails", "Decision")
    write("docs/work/proposals/PROP-fails/materials/a.md", "# a\n")
    accept(proposal)
    write(f"docs/direction/decisions/{MONTH}", "not a directory\n")  # the ADR cannot be written
    with pytest.raises(ProposalHandoffError):
        handoff_proposal(workspace, "fails", today=TODAY)
    assert not (workspace / "specs" / MONTH).exists()
    assert proposal.is_file() and (proposal.parent / "materials/a.md").is_file()
    assert (proposal.parent / "decisions/PADR-decision.md").is_file()


def _fail_binding(error: Exception) -> Callable[..., None]:
    def write_binding(*_: object) -> None:
        raise error

    return write_binding


@pytest.mark.contract("CAP-DLV-proposal-planning#roll-back-a-failed-write")
@pytest.mark.parametrize(
    ("error", "raised_type"), [(FrontmatterError("bad"), FrontmatterError), (RuntimeError("bug"), ProposalHandoffError)]
)
def test_any_failure_while_writing_is_rolled_back(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, error: Exception, raised_type: type[Exception]
) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    proposal = _new(workspace, "bind")
    write("docs/work/proposals/PROP-bind/materials/a.md", "# a\n")
    accept(proposal)
    with monkeypatch.context() as patch:
        patch.setattr("devkit_spec.features.proposals.usecases.specs.write_binding", _fail_binding(error))
        with pytest.raises(raised_type) as raised:
            handoff_proposal(workspace, "bind", today=TODAY)
    # An advisory error keeps its own code; anything else is a handoff failure.
    assert raised.value is error or isinstance(raised.value, ProposalHandoffError)
    assert not (workspace / "specs" / MONTH).exists()
    assert proposal.is_file() and (proposal.parent / "materials/a.md").is_file()
    # Nothing is left behind, so the handoff can be rerun.
    assert handoff_proposal(workspace, "bind", today=TODAY).workflow == "sdd-spec-feature"


def _cross_device(bundle: Path) -> Callable[[object, object], None]:
    """``os.rename`` that fails with ``EXDEV`` for every path in ``bundle``, as across file systems."""
    rename = os.rename

    def fake(source: object, destination: object) -> None:
        if Path(str(source)).is_relative_to(bundle):
            raise OSError(errno.EXDEV, "Invalid cross-device link")
        rename(source, destination)  # type: ignore[arg-type]

    return fake


def test_moves_across_file_systems(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> None:
    proposal = _new(workspace, "far")
    write("docs/work/proposals/PROP-far/materials/a.md", "# a\n")
    write("docs/work/proposals/PROP-far/notes.md", "# notes\n")
    accept(proposal)
    monkeypatch.setattr("devkit_spec.features.proposals.usecases.specs.os.rename", _cross_device(proposal.parent))
    result = handoff_proposal(workspace, "far", today=TODAY)
    preserved = workspace / f"docs/reference/materials/{MONTH}/{STAMP}-far"
    assert result.materials == preserved.relative_to(workspace).as_posix()
    assert (preserved / "a.md").read_text(encoding="utf-8") == "# a\n"
    assert (preserved / "notes.md").is_file()
    assert not proposal.parent.exists()


def test_a_partial_copy_across_file_systems_is_removed(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    proposal = _new(workspace, "partial")
    write("docs/work/proposals/PROP-partial/materials/a.md", "# a\n")
    write(f"docs/reference/materials/{MONTH}/kept.md", "# kept\n")  # the month directory exists already
    accept(proposal)

    def copytree(source: Path, destination: Path, **_: object) -> None:
        destination.mkdir()
        (destination / "a.md").write_text("# a", encoding="utf-8")
        raise OSError("No space left on device")

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.specs.os.rename", _cross_device(proposal.parent))
    monkeypatch.setattr("devkit_spec.features.proposals.usecases.specs.shutil.copytree", copytree)
    with pytest.raises(ProposalHandoffError):
        handoff_proposal(workspace, "partial", today=TODAY)
    assert sorted(p.name for p in (workspace / f"docs/reference/materials/{MONTH}").iterdir()) == ["kept.md"]
    assert not (workspace / "specs" / MONTH).exists()
    assert (proposal.parent / "materials/a.md").read_text(encoding="utf-8") == "# a\n"


def test_single_file_proposal(workspace: Path, write: Write) -> None:
    write(
        "docs/work/proposals/PROP-single.md",
        "---\nid: PROP-single\ntitle: Single\nstatus: accepted\ntarget_area: capabilities/x/\n---\n\n"
        "# [PROP-single] Single\n\n## Background\n\nNot carried.\n",
    )
    write(
        "docs/behavior/usecases/UC-a.md", "---\nid: UC-a\n---\n[PROP-single] [s](../../work/proposals/PROP-single.md)\n"
    )
    result = handoff_proposal(workspace, "single", today=TODAY)
    spec = (spec_dir(workspace, "single") / "spec.md").read_text(encoding="utf-8")
    assert "Not carried." not in spec and "## 5. Carried Proposal Notes" not in spec
    usecase = (workspace / "docs/behavior/usecases/UC-a.md").read_text(encoding="utf-8")
    assert f"`SPEC-single` [s](../../../{SPEC}-single/spec.md)" in usecase
    assert not (workspace / "docs/work/proposals/PROP-single.md").exists()
    assert result.decisions == [] and result.materials is None


def test_a_single_file_proposal_drops_its_own_file_from_the_boundaries(workspace: Path, write: Write) -> None:
    write(
        "docs/work/proposals/PROP-lone.md",
        "---\nid: PROP-lone\ntitle: Lone\nstatus: accepted\ntarget_area: capabilities/x/\n"
        "boundaries:\n  owns:\n    - docs/work/proposals/PROP-lone.md\n---\n\n# [PROP-lone] Lone\n",
    )
    handoff_proposal(workspace, "lone", today=TODAY)
    plan = (spec_dir(workspace, "lone") / "plan.md").read_text(encoding="utf-8")
    tasks = (spec_dir(workspace, "lone") / "tasks.md").read_text(encoding="utf-8")
    assert "PROP-lone.md" not in plan and "PROP-lone.md" not in tasks
    # An owns emptied by the removal falls back to the target area.
    assert "  - **_Boundary**: capabilities/x/\n" in tasks


def test_a_bugfix_handoff_drops_the_proposal_directory_from_its_notes(workspace: Path, write: Write) -> None:
    write_workflow(workspace, "sdd-spec-bugfix")
    write(
        "docs/work/proposals/PROP-fixit/proposal.md",
        "---\nid: PROP-fixit\ntitle: Fix It\nstatus: accepted\ntask_kind: bugfix\ntarget_area: capabilities/x/\n"
        "boundaries:\n  owns:\n    - docs/work/proposals/PROP-fixit/\n    - src/fix/\n---\n\n# [PROP-fixit] Fix It\n",
    )
    handoff_proposal(workspace, "fixit", today=TODAY)
    spec = (spec_dir(workspace, "fixit") / "spec.md").read_text(encoding="utf-8")
    assert "- Planned Boundaries: `src/fix/`\n" in spec
    assert "PROP-fixit/" not in spec


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#the-follow-up-workflow-comes-from-task-kind-effort-hints-stay-on-the-proposal",
)
@pytest.mark.parametrize("value", ["refactor", "elsewhere/x.md", "[feature]"])
def test_a_task_kind_outside_the_axis_writes_nothing(workspace: Path, value: str) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    proposal = _new(workspace, "odd")
    accept(proposal, f"\ntask_kind: {value}")
    with pytest.raises(ProposalInvalidError) as raised:
        handoff_proposal(workspace, "odd", today=TODAY)
    assert "task_kind" in raised.value.message
    assert proposal.is_file() and not (workspace / "specs").exists()


@pytest.mark.contract("CAP-DLV-proposal-planning#validate-everything-before-writing")
@pytest.mark.parametrize("field", ["planning_effort", "dev_effort"])
@pytest.mark.parametrize("value", ["extreme", "123", "[low]", "''"])
def test_an_effort_hint_outside_the_axis_writes_nothing(workspace: Path, field: str, value: str) -> None:
    write_workflow(workspace, "sdd-spec-feature")
    proposal = _new(workspace, "bad-effort")
    accept(proposal, f"\n{field}: {value}")
    with pytest.raises(ProposalInvalidError) as raised:
        handoff_proposal(workspace, "bad-effort", today=TODAY)
    assert raised.value.code == "SPEC_PROPOSAL_INVALID"
    assert field in raised.value.message and "low | medium | high" in raised.value.message
    assert proposal.is_file() and not (workspace / "specs").exists()


@pytest.mark.contract(
    "CAP-DLV-proposal-planning#the-follow-up-workflow-comes-from-task-kind-effort-hints-stay-on-the-proposal",
)
def test_handoff_returns_dev_effort_and_never_copies_effort_hints_to_spec(workspace: Path, write: Write) -> None:
    proposal = CreateProposalUseCase().execute(
        workspace, "with-effort", planning_effort="low", dev_effort="high", today=TODAY
    )
    accept(workspace / proposal.path)
    result = handoff_proposal(workspace, "with-effort", today=TODAY)
    assert result.dev_effort == "high"
    assert result.to_dict()["dev_effort"] == "high"
    spec_meta = parse((spec_dir(workspace, "with-effort") / "spec.md").read_text(encoding="utf-8")).data
    assert spec_meta is not None
    assert "planning_effort" not in spec_meta and "dev_effort" not in spec_meta

    write(
        "docs/work/proposals/PROP-legacy/proposal.md",
        "---\nid: PROP-legacy\ntitle: Legacy\nstatus: accepted\n---\n# [PROP-legacy] Legacy\n",
    )
    legacy = handoff_proposal(workspace, "legacy", today=TODAY)
    assert legacy.dev_effort is None and legacy.to_dict()["dev_effort"] is None


def test_refuses_a_legacy_slug_that_starts_with_a_number(workspace: Path, write: Write) -> None:
    write(
        "docs/work/proposals/PROP-2024-budget.md",
        "---\nid: PROP-2024-budget\ntitle: Budget\nstatus: accepted\n---\n\n# [PROP-2024-budget] Budget\n",
    )
    with pytest.raises(ProposalSlugError) as raised:
        handoff_proposal(workspace, "2024-budget", today=TODAY)
    assert raised.value.code == "SPEC_PROPOSAL_SLUG_INVALID"
    assert raised.value.target_files == ("docs/work/proposals/PROP-2024-budget.md",)
    assert "Rename PROP-2024-budget" in str(raised.value.advisory.fix)

    proposal = _new(workspace, "cache")
    write(
        "docs/work/proposals/PROP-cache/decisions/PADR-2024-cache.md", "---\nid: PADR-2024-cache\nstatus: draft\n---\n"
    )
    accept(proposal)
    with pytest.raises(ProposalSlugError) as raised:
        handoff_proposal(workspace, "cache", today=TODAY)
    assert raised.value.target_files == ("docs/work/proposals/PROP-cache/decisions/PADR-2024-cache.md",)
    assert proposal.is_file() and not (workspace / "specs").exists()


def test_leaves_operating_system_junk_behind(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "junk")
    for path in ("materials/.DS_Store", "materials/sub/Thumbs.db", ".DS_Store", "decisions/desktop.ini"):
        write(f"docs/work/proposals/PROP-junk/{path}", "junk")
    accept(proposal)
    result = handoff_proposal(workspace, "junk", today=TODAY)
    assert result.materials is None
    assert "Preserved Materials" not in (spec_dir(workspace, "junk") / "spec.md").read_text(encoding="utf-8")
    assert not (workspace / "docs/reference/materials").exists() and not proposal.parent.exists()


def test_carries_other_hidden_files(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "hidden")
    write("docs/work/proposals/PROP-hidden/.DS_Store", "junk")
    write("docs/work/proposals/PROP-hidden/.notes", "keep")
    accept(proposal)
    result = handoff_proposal(workspace, "hidden", today=TODAY)
    preserved = workspace / f"docs/reference/materials/{MONTH}/{STAMP}-hidden"
    assert result.materials == preserved.relative_to(workspace).as_posix()
    assert sorted(path.name for path in preserved.iterdir()) == [".notes"]


def test_never_moves_a_file_through_a_symlink_in_materials(
    workspace: Path, write: Write, tmp_path_factory: pytest.TempPathFactory
) -> None:
    outside = tmp_path_factory.mktemp("outside")
    proposal = _new(workspace, "linked")
    (proposal.parent / "materials").mkdir()
    (proposal.parent / "materials/sub").symlink_to(outside, target_is_directory=True)
    write("docs/work/proposals/PROP-linked/sub/x.md", "# x\n")
    accept(proposal)
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "linked", today=TODAY)
    assert raised.value.target_files == ("docs/work/proposals/PROP-linked/sub/x.md",)
    assert list(outside.iterdir()) == [] and not (workspace / "specs").exists()


def test_refuses_a_destination_that_resolves_outside_the_workspace(
    workspace: Path, write: Write, tmp_path_factory: pytest.TempPathFactory
) -> None:
    outside = tmp_path_factory.mktemp("outside")
    (workspace / "docs/reference/materials").mkdir(parents=True)
    (workspace / f"docs/reference/materials/{MONTH}").symlink_to(outside, target_is_directory=True)
    proposal = _new(workspace, "away")
    write("docs/work/proposals/PROP-away/notes.md", "# notes\n")
    accept(proposal)
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "away", today=TODAY)
    assert "outside the workspace" in raised.value.message
    assert list(outside.iterdir()) == [] and not (workspace / "specs").exists()
    assert (proposal.parent / "notes.md").is_file()


def test_refuses_materials_whose_destination_resolves_outside_the_workspace(
    workspace: Path, write: Write, tmp_path_factory: pytest.TempPathFactory
) -> None:
    outside = tmp_path_factory.mktemp("outside")
    (workspace / "docs/reference/materials").mkdir(parents=True)
    (workspace / f"docs/reference/materials/{MONTH}").symlink_to(outside, target_is_directory=True)
    proposal = _new(workspace, "away")
    write("docs/work/proposals/PROP-away/materials/survey.md", "# survey\n")  # materials/ only, no other file
    accept(proposal)
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "away", today=TODAY)
    assert "outside the workspace" in raised.value.message
    assert raised.value.target_files == (f"docs/reference/materials/{MONTH}/{STAMP}-away",)
    assert list(outside.iterdir()) == [] and not (workspace / "specs").exists()
    assert (proposal.parent / "materials/survey.md").is_file() and proposal.is_file()


@pytest.mark.parametrize("decision", [False, True], ids=["spec", "decision"])
def test_refuses_a_spec_or_decision_whose_directory_resolves_outside_the_workspace(
    workspace: Path, tmp_path_factory: pytest.TempPathFactory, decision: bool
) -> None:
    outside = tmp_path_factory.mktemp("outside")
    proposal = _new(workspace, "away")
    if decision:
        CreateProposalDecisionUseCase().execute(workspace, "away", "Pick One")
    linked = workspace / (f"docs/direction/decisions/{MONTH}" if decision else f"specs/{MONTH}")
    linked.parent.mkdir(parents=True, exist_ok=True)
    linked.symlink_to(outside, target_is_directory=True)
    accept(proposal)
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "away", today=TODAY)
    assert "outside the workspace" in raised.value.message
    assert list(outside.iterdir()) == [] and proposal.is_file()


@pytest.mark.parametrize("inside", [True, False], ids=["inside", "outside"])
def test_never_writes_extras_through_a_symlinked_materials_directory(
    workspace: Path, write: Write, tmp_path_factory: pytest.TempPathFactory, inside: bool
) -> None:
    linked = workspace / "docs/research" if inside else tmp_path_factory.mktemp("outside")
    write("docs/research/keep.md", "# keep\n")
    if not inside:
        (linked / "keep.md").write_text("# keep\n", encoding="utf-8")
    proposal = _new(workspace, "linky")
    (proposal.parent / "materials").symlink_to(linked, target_is_directory=True)
    write("docs/work/proposals/PROP-linky/notes.md", "# notes\n")
    accept(proposal)
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "linky", today=TODAY)
    assert raised.value.target_files == ("docs/work/proposals/PROP-linky/notes.md",)
    assert sorted(path.name for path in linked.iterdir()) == ["keep.md"]
    assert not (workspace / "specs").exists() and not (workspace / f"docs/reference/materials/{MONTH}").exists()
    assert (proposal.parent / "materials").is_symlink() and (proposal.parent / "notes.md").is_file()


def _failing_move(fail: Callable[[Path], bool]) -> Callable[..., None]:
    """``move_path`` that raises for the sources ``fail`` selects."""
    move = specs_module.move_path

    def move_path(source: Path, *args: object) -> None:
        if fail(source):
            raise OSError("simulated failure")
        move(source, *args)  # type: ignore[arg-type]

    return move_path


def test_a_roll_back_leaves_no_directory_inside_the_materials(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    proposal = _new(workspace, "prune")
    write("docs/work/proposals/PROP-prune/materials/a.md", "# a\n")
    write("docs/work/proposals/PROP-prune/extra/deep/notes.md", "# notes\n")
    write("docs/work/proposals/PROP-prune/z.md", "# z\n")
    accept(proposal)
    monkeypatch.setattr(
        "devkit_spec.features.proposals.usecases.handoff.move_path", _failing_move(lambda path: path.name == "z.md")
    )
    with pytest.raises(ProposalHandoffError):
        handoff_proposal(workspace, "prune", today=TODAY)
    bundle = proposal.parent
    assert sorted(p.relative_to(bundle).as_posix() for p in (bundle / "materials").rglob("*")) == ["materials/a.md"]
    assert (bundle / "extra/deep/notes.md").is_file() and (bundle / "z.md").is_file()
    assert not (workspace / "docs/reference/materials").exists() and not (workspace / "specs").exists()


@pytest.mark.contract("CAP-DLV-proposal-planning#roll-back-a-failed-write")
def test_a_roll_back_never_removes_what_it_could_not_move_back(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    proposal = _new(workspace, "stuck")
    write("docs/work/proposals/PROP-stuck/materials/a.md", "# a\n")
    write("docs/work/proposals/PROP-stuck/z.md", "# z\n")
    accept(proposal)
    preserved = workspace / f"docs/reference/materials/{MONTH}/{STAMP}-stuck"
    monkeypatch.setattr(
        "devkit_spec.features.proposals.usecases.handoff.move_path", _failing_move(lambda path: path.name == "z.md")
    )
    move = shutil.move

    def refuse(source: object, destination: object) -> object:
        if Path(str(source)) == preserved:
            raise OSError("simulated failure")
        return move(source, destination)  # type: ignore[arg-type]

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.specs.shutil.move", refuse)
    with pytest.raises(ProposalHandoffError) as raised:
        handoff_proposal(workspace, "stuck", today=TODAY)
    assert "roll-back was incomplete" in raised.value.message
    assert any("could not be moved back" in detail for detail in raised.value.details)
    assert any("was kept" in detail for detail in raised.value.details)
    assert (preserved / "a.md").read_text(encoding="utf-8") == "# a\n"
    assert not (workspace / "specs" / MONTH).exists()


def test_a_roll_back_reports_a_stuck_file_where_a_later_move_back_carried_it(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    proposal = _new(workspace, "carried")
    write("docs/work/proposals/PROP-carried/materials/a.md", "# a\n")
    write("docs/work/proposals/PROP-carried/notes.md", "# notes\n")
    write("docs/work/proposals/PROP-carried/z.md", "# z\n")
    accept(proposal)
    bundle = proposal.parent.resolve()
    preserved = workspace.resolve() / f"docs/reference/materials/{MONTH}/{STAMP}-carried"
    monkeypatch.setattr(
        "devkit_spec.features.proposals.usecases.handoff.move_path", _failing_move(lambda path: path.name == "z.md")
    )
    move = shutil.move

    def refuse(source: object, destination: object) -> object:
        if Path(str(source)) == preserved / "notes.md":
            raise OSError("simulated failure")
        return move(source, destination)  # type: ignore[arg-type]

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.specs.shutil.move", refuse)
    with pytest.raises(ProposalHandoffError) as raised:
        handoff_proposal(workspace, "carried", today=TODAY)
    assert "roll-back was incomplete" in raised.value.message
    stuck = [detail for detail in raised.value.details if "could not be moved back" in detail]
    assert stuck == [
        f"{bundle / 'materials/notes.md'} could not be moved back to {bundle / 'notes.md'}: simulated failure"
    ]
    assert (bundle / "materials/notes.md").read_text(encoding="utf-8") == "# notes\n", "moving materials/ back took it"
    assert not preserved.exists()


def test_links_into_an_unmoved_materials_directory_stay_unmapped(workspace: Path, write: Write) -> None:
    proposal = _new(workspace, "empty")
    write("docs/work/proposals/PROP-empty/notes.md", "# notes\n")
    write("docs/README.md", "[foo](work/proposals/PROP-empty/materials/foo.md)\n")
    accept(proposal)
    result = handoff_proposal(workspace, "empty", today=TODAY)
    assert result.materials == f"docs/reference/materials/{MONTH}/{STAMP}-empty"
    assert (workspace / "docs/README.md").read_text(
        encoding="utf-8"
    ) == "[foo](work/proposals/PROP-empty/materials/foo.md)\n"
    assert [(u.path, u.target, u.reason) for u in result.unresolved] == [
        ("docs/README.md", "work/proposals/PROP-empty/materials/foo.md", "unmapped")
    ]


@pytest.mark.parametrize(
    ("status", "promoted"),
    [('"draft"', "accepted"), ("'proposed' # x", "accepted # x"), ('"draft #2"', '"draft #2"'), ("draft#2", "draft#2")],
)
def test_promotes_only_a_draft_status_value(workspace: Path, status: str, promoted: str) -> None:
    proposal = _new(workspace, "quoted")
    CreateProposalDecisionUseCase().execute(workspace, "quoted", "Pick One")
    padr = proposal.parent / "decisions/PADR-pick-one.md"
    padr.write_text(padr.read_text(encoding="utf-8").replace("\nstatus: draft\n", f"\nstatus: {status}\n", 1))
    accept(proposal)
    handoff_proposal(workspace, "quoted", today=TODAY)
    adr = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-pick-one.md").read_text(encoding="utf-8")
    assert f"\nstatus: {promoted}\n" in adr


def test_non_goals_nested_under_design_stay_in_carried_notes(workspace: Path) -> None:
    proposal = _new(workspace, "nested")
    lifecycle = "## 4. Lifecycle & Retirement Criteria"
    body = proposal.read_text(encoding="utf-8")
    nested = "### Non-Goals\n\n1. **Scope Excluded**: Remote storage."
    proposal.write_text(body.replace(lifecycle, f"{nested}\n\n{lifecycle}"), encoding="utf-8")
    accept(proposal)

    handoff_proposal(workspace, "nested", today=TODAY)

    spec = (spec_dir(workspace, "nested") / "spec.md").read_text(encoding="utf-8")
    scope, notes = spec.split("## 5. Carried Proposal Notes")
    assert "Remote storage." not in scope
    assert "#### Non-Goals\n\n1. **Scope Excluded**: Remote storage." in notes


def test_mixed_acceptance_and_non_goals_carry_as_contract(workspace: Path) -> None:
    # SPEC-feedback-guidance-fixes AC-09
    proposal = _new(workspace, "mixed-contract")
    accept(proposal)
    with proposal.open("a", encoding="utf-8") as handle:
        handle.write(
            "\n\n## 4. Acceptance Evidence and Non-Goals\n\n- AC1: Publish a briefing.\n- AC2: Refuse a stale one.\n"
            "\nNon-goals: remote storage.\n"
        )
    handoff_proposal(workspace, "mixed-contract", today=TODAY)
    spec = (spec_dir(workspace, "mixed-contract") / "spec.md").read_text(encoding="utf-8")
    non_goals = spec[spec.index("## 3. Non-Goals") : spec.index("## 4. Acceptance Criteria")]
    assert non_goals == "## 3. Non-Goals\n\n1. **Scope Excluded**: <what this change will not do>\n\n"
    contract = spec[spec.index("## 5. Carried Proposal Contract") :]
    assert (
        "### 4. Acceptance Evidence and Non-Goals\n\n- AC1: Publish a briefing.\n- AC2: Refuse a stale one." in contract
    )
    assert contract.index("- AC1") < contract.index("## 6. Carried Proposal Notes")


@pytest.mark.contract("CAP-DLV-proposal-handoff#padr-promotion")
def test_missing_statement_refuses_before_any_write(workspace: Path, write: Write) -> None:
    from devkit_spec.base.errors import ProposalInvalidError

    write(OLD_ADR, OLD_TEXT)
    proposal = _superseding(workspace, "missing-statement", "Pick A", "[ADR-old]")
    padr = proposal.parent / "decisions/PADR-pick-a.md"
    padr.write_text(padr.read_text().split("\nSupersedes in part", 1)[0])
    accept(proposal)
    before = {p.relative_to(workspace): p.read_bytes() for p in workspace.rglob("*") if p.is_file()}
    with pytest.raises(ProposalInvalidError) as error:
        handoff_proposal(workspace, "missing-statement", today=TODAY)
    assert error.value.code == "SPEC_PROPOSAL_INVALID"
    assert "ADR-old" in str(error.value) and "PADR-pick-a" in str(error.value.target_files)
    assert before == {p.relative_to(workspace): p.read_bytes() for p in workspace.rglob("*") if p.is_file()}


def test_pointer_and_statement_rewrite_proposal_reference_equally(workspace: Path, write: Write) -> None:
    write(OLD_ADR, OLD_TEXT)
    proposal = _superseding(workspace, "references", "Pick A", "[ADR-old]")
    padr = proposal.parent / "decisions/PADR-pick-a.md"
    padr.write_text(
        padr.read_text().replace("the `parser` choice for Pick A.", "the `parser` choice of `PROP-references`.")
    )
    accept(proposal)
    handoff_proposal(workspace, "references", today=TODAY)
    pointer = (workspace / OLD_ADR).read_text()
    statement = (workspace / f"docs/direction/decisions/{MONTH}/{STAMP}-pick-a.md").read_text()
    payload = "the `parser` choice of `SPEC-references`."
    assert f"Superseded in part by `ADR-pick-a`: {payload}" in pointer
    assert f"Supersedes in part `ADR-old`: {payload}" in statement


def test_wrapped_first_statement_keeps_later_pointer_locations(workspace: Path, write: Write) -> None:
    from devkit_docs.features.documents.models.supersession import replacement_texts

    write(OLD_ADR, OLD_TEXT)
    proposal = _superseding(workspace, "wrapped", "Pick A", "[ADR-old]")
    _superseding(workspace, "wrapped", "Pick B", "[ADR-old]")
    padr = proposal.parent / "decisions/PADR-pick-a.md"
    padr.write_text(padr.read_text().replace("the `parser` choice for Pick A.", "the `parser` choice\n  for Pick A."))
    accept(proposal)
    result = handoff_proposal(workspace, "wrapped", today=TODAY)
    actual = replacement_texts((workspace / OLD_ADR).read_text())
    assert [(p.by, p.line) for p in result.pointers] == [(p.id, p.line) for p in actual]
    assert result.pointers[1].line == result.pointers[0].line + 3


def test_frontmatter_statement_refuses_handoff(workspace: Path, write: Write) -> None:
    from devkit_spec.base.errors import ProposalInvalidError

    write(OLD_ADR, OLD_TEXT)
    proposal = _superseding(workspace, "header-only", "Pick A", "[ADR-old]")
    padr = proposal.parent / "decisions/PADR-pick-a.md"
    text = padr.read_text().split("\nSupersedes in part", 1)[0]
    text = text.replace(f"summary: '{Y}'", "summary: |\n  Supersedes in part `ADR-old`: fake.")
    # The scaffold's YAML scalar style is implementation-independent for this regression.
    import re

    text = (
        re.sub(r"(?m)^summary:.*$", "summary: |\n  Supersedes in part `ADR-old`: fake.", text)
        if "summary: |" not in text
        else text
    )
    padr.write_text(text)
    accept(proposal)
    with pytest.raises(ProposalInvalidError):
        handoff_proposal(workspace, "header-only", today=TODAY)
    assert (workspace / OLD_ADR).read_text() == OLD_TEXT and proposal.exists()


@pytest.mark.parametrize("mixed", [False, True])
def test_handoff_checks_package_rewrite_roots_before_mutation(workspace: Path, write: Write, mixed: bool) -> None:
    proposal = _new(workspace, "move")
    accept(proposal)
    old = write("docs/packages/app/steering/project.md", "Keep [PROP-move].")
    current = workspace / "docs/packages/app/reference/background/project.md"
    if mixed:
        write(current.relative_to(workspace).as_posix(), "See [PROP-move].")
    before = {p: p.read_bytes() for p in workspace.rglob("*") if p.is_file()}
    with pytest.raises(ConfigError, match="Old document path"):
        handoff_proposal(workspace, "move", today=TODAY)
    assert {p: p.read_bytes() for p in workspace.rglob("*") if p.is_file()} == before
    current.parent.mkdir(parents=True, exist_ok=True)
    old.rename(workspace / "saved" if mixed else current)
    handoff_proposal(workspace, "move", today=TODAY)
    assert "SPEC-move" in current.read_text()


@pytest.mark.parametrize("name", ["proposal.md", "late.md"])
def test_handoff_keeps_a_changed_source_before_cleanup(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    proposal = _new(workspace, "changing")
    accept(proposal)
    target = proposal.parent / name

    def change(*args: object) -> None:
        target.write_bytes(b"newer work")

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.handoff.report_residual_links", change)
    with pytest.raises(ProposalHandoffError, match="changed during handoff"):
        handoff_proposal(workspace, "changing", today=TODAY)
    assert target.read_bytes() == b"newer work"
    assert proposal.exists()


def test_rollback_preserves_newer_pointer_edits(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> None:
    target = write(OLD_ADR, OLD_TEXT)
    proposal = _superseding(workspace, "stop", "Pick A", "[ADR-old]")
    accept(proposal)
    write("docs/work/proposals/PROP-stop/materials/a.md", "# a\n")

    def change(*args: object) -> None:
        target.write_bytes(b"newer work")
        raise OSError("move failed")

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.handoff.move_path", change)
    with pytest.raises(ProposalHandoffError, match="incomplete"):
        handoff_proposal(workspace, "stop", today=TODAY)
    assert target.read_bytes() == b"newer work"
    assert proposal.exists()


def test_a_changed_pointer_target_stops_handoff_before_replacement(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = write(OLD_ADR, OLD_TEXT)
    proposal = _superseding(workspace, "stop", "Pick A", "[ADR-old]")
    accept(proposal)

    def change(*args: object) -> None:
        write_bundle: Callable[..., None] = specs_module.write_spec_bundle
        write_bundle(*args)
        target.write_bytes(b"newer work")

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.handoff.write_spec_bundle", change)
    with pytest.raises(ProposalHandoffError, match="changed during handoff"):
        handoff_proposal(workspace, "stop", today=TODAY)
    assert target.read_bytes() == b"newer work"
    assert proposal.exists()
    assert not spec_dir(workspace, "stop").exists()


@pytest.mark.parametrize("conflict", ["recreated", "unrelated", "edited"])
def test_rollback_keeps_other_work(
    workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch, conflict: str
) -> None:
    proposal = _new(workspace, "race")
    source = write("docs/work/proposals/PROP-race/a.md", "original")
    write("docs/work/proposals/PROP-race/z.md", "last")
    accept(proposal)
    spec = spec_dir(workspace, "race")
    target = {"recreated": source, "unrelated": spec.parent / "other.md", "edited": spec / "plan.md"}[conflict]

    def fail(path: Path) -> bool:
        if path.name != "z.md":
            return False
        target.write_text("newer work")
        return True

    monkeypatch.setattr("devkit_spec.features.proposals.usecases.handoff.move_path", _failing_move(fail))
    with pytest.raises(ProposalHandoffError, match="incomplete") as raised:
        handoff_proposal(workspace, "race", today=TODAY)
    assert target.read_text() == "newer work"
    assert not (spec / "spec.md").exists()
    if conflict == "recreated":
        assert any("source path was recreated" in detail for detail in raised.value.details)
        assert (workspace / f"docs/reference/materials/{MONTH}/{STAMP}-race/a.md").read_text() == "original"
    else:
        assert source.read_text() == "original"
