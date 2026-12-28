"""Document ID aliases through the proposals lifecycle: handoff carriage, translation, rewrite and clash refusal."""

from __future__ import annotations

import re
from pathlib import Path

import devkit_docs
import pytest
from devkit_agt.features.rules.services.testing import check, load_rule
from devkit_core.core.frontmatter import parse
from spec_support.proposals import TODAY, accept, spec_dir
from spec_support.types import Write

from devkit_spec.base.errors import (
    ProposalDecisionExistsError,
    ProposalExistsError,
    ProposalSlugConflictError,
    ProposalTargetExistsError,
    SpecExistsError,
)
from devkit_spec.features.proposals import CreateProposalUseCase, create_spec, handoff_proposal
from devkit_spec.features.proposals.usecases.scaffold import CreateProposalDecisionUseCase

RULE = load_rule(Path(devkit_docs.__file__).parent / "bundles/docs/bundle/rules/document_reference/rule.py")


def _proposal(root: Path, slug: str, aliases: str = "") -> Path:
    proposal = root / CreateProposalUseCase().execute(root, slug, today=TODAY).path
    accept(proposal, f"\naliases: [{aliases}]" if aliases else "")
    return proposal


def _padr(root: Path, slug: str, title: str, aliases: str, body: str = "") -> Path:
    path = root / CreateProposalDecisionUseCase().execute(root, slug, title).path
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"(?m)^(id: .*)$", rf"\1\naliases: [{aliases}]", text, count=1)
    path.write_text(text + body, encoding="utf-8")
    return path


def _meta(path: Path) -> dict[str, object]:
    data = parse(path.read_text(encoding="utf-8")).data
    assert data is not None
    return data


@pytest.mark.contract("CAP-DLV-proposal-handoff#spec-bundle", "CAP-DLV-proposal-handoff#rewriting")
def test_handoff_carries_translates_and_rewrites_aliases(workspace: Path, write: Write) -> None:
    proposal = workspace / CreateProposalUseCase().execute(workspace, "carry", today=TODAY).path
    _padr(workspace, "carry", "Choice", "PADR-choice-old")
    _padr(workspace, "carry", "Cite", "PADR-cite-old", "\nSee `PADR-choice-old` and `PROP-carry-old`.\n")
    accept(proposal, "\naliases: [PROP-carry-old]")
    adr = write(
        "docs/direction/decisions/2026-01/20260101-earlier.md",
        "---\nid: ADR-earlier\nstatus: accepted\n---\n# [ADR-earlier] Earlier\n\n`PROP-carry-old` `PADR-choice-old`\n",
    )
    other = write(
        "docs/work/proposals/PROP-other/proposal.md",
        "---\nid: PROP-other\nstatus: draft\ndepends_on: [PROP-carry-old]\n---\n# [PROP-other] Other\n",
    )
    result = handoff_proposal(workspace, "carry", today=TODAY)
    spec = spec_dir(workspace, "carry") / "spec.md"
    assert _meta(spec)["aliases"] == ["SPEC-carry-old"]
    decisions = {d.id: workspace / d.path for d in result.decisions}
    assert _meta(decisions["ADR-choice"])["aliases"] == ["ADR-choice-old"]
    cite = decisions["ADR-cite"].read_text(encoding="utf-8")
    assert _meta(decisions["ADR-cite"])["aliases"] == ["ADR-cite-old"]
    assert "See `ADR-choice` and `SPEC-carry`." in cite
    assert adr.read_text(encoding="utf-8").endswith("`SPEC-carry` `ADR-choice`\n")
    assert _meta(other)["depends_on"] == ["SPEC-carry"]
    assert check(RULE, workspace) == []


def test_handoff_refuses_a_translated_alias_that_is_taken(workspace: Path, write: Write) -> None:
    proposal = _proposal(workspace, "taken", "PROP-earlier")
    write("specs/2026-01/20260101-earlier/spec.md", "---\nid: SPEC-earlier\nstatus: completed\n---\n")
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "taken", today=TODAY)
    assert raised.value.target_files == ("specs/2026-01/20260101-earlier/spec.md",)
    assert proposal.is_file() and not spec_dir(workspace, "taken").exists()


def test_handoff_refuses_a_graduating_adr_that_is_an_existing_alias(workspace: Path, write: Write) -> None:
    proposal = workspace / CreateProposalUseCase().execute(workspace, "shadow", today=TODAY).path
    CreateProposalDecisionUseCase().execute(workspace, "shadow", "Same")
    accept(proposal)
    write(
        "docs/direction/decisions/2026-01/20260101-kept.md",
        "---\nid: ADR-kept\nstatus: accepted\naliases: [ADR-same]\n---\n",
    )
    with pytest.raises(ProposalTargetExistsError):
        handoff_proposal(workspace, "shadow", today=TODAY)
    assert proposal.is_file()


def test_handoff_refuses_two_padrs_declaring_one_alias(workspace: Path) -> None:
    proposal = workspace / CreateProposalUseCase().execute(workspace, "pair", today=TODAY).path
    _padr(workspace, "pair", "One", "PADR-shared")
    _padr(workspace, "pair", "Two", "PADR-shared")
    accept(proposal)
    with pytest.raises(ProposalTargetExistsError) as raised:
        handoff_proposal(workspace, "pair", today=TODAY)
    assert raised.value.target_files == ("ADR-shared",)
    assert proposal.is_file() and not spec_dir(workspace, "pair").exists()


@pytest.mark.contract("CAP-DLV-proposal-planning#a-proposal-and-a-spec-never-share-a-slug")
def test_handoff_refuses_a_spec_id_that_is_an_existing_alias(workspace: Path, write: Write) -> None:
    proposal = _proposal(workspace, "renamed")
    write(
        "specs/2026-01/20260101-current/spec.md",
        "---\nid: SPEC-current\nstatus: completed\naliases: [SPEC-renamed]\n---\n",
    )
    with pytest.raises(ProposalSlugConflictError):
        handoff_proposal(workspace, "renamed", today=TODAY)
    assert proposal.is_file()


@pytest.mark.contract("CAP-DLV-spec-bundles#one-slug-one-unit")
def test_scaffolding_treats_a_spec_alias_like_a_declared_spec(workspace: Path, write: Write) -> None:
    write(
        "specs/2026-01/20260101-current/spec.md", "---\nid: SPEC-current\nstatus: completed\naliases: [SPEC-old]\n---\n"
    )
    with pytest.raises(ProposalSlugConflictError):
        CreateProposalUseCase().execute(workspace, "old", today=TODAY)
    with pytest.raises(SpecExistsError):
        create_spec(workspace, "old", day=TODAY)
    CreateProposalUseCase().execute(workspace, "fresh", today=TODAY)
    write("docs/direction/decisions/2026-01/20260101-kept.md", "---\nid: ADR-kept\nstatus: accepted\n---\n")
    write(
        "docs/work/proposals/PROP-fresh/decisions/PADR-first.md",
        "---\nid: PADR-first\nstatus: draft\naliases: [PADR-taken]\n---\n",
    )
    with pytest.raises(ProposalDecisionExistsError):
        CreateProposalDecisionUseCase().execute(workspace, "fresh", "Taken")


def test_handoff_refuses_an_alias_that_would_become_a_dated_spec_id(workspace: Path) -> None:
    from devkit_spec.base.errors import ProposalInvalidError

    proposal = _proposal(workspace, "dated", "PROP-20260101-dated")
    with pytest.raises(ProposalInvalidError, match="SPEC-20260101-dated"):
        handoff_proposal(workspace, "dated", today=TODAY)
    assert proposal.is_file() and not spec_dir(workspace, "dated").exists()


def test_new_proposal_refuses_a_slug_declared_as_an_alias(workspace: Path, write: Write) -> None:
    write(
        "docs/work/proposals/PROP-current/proposal.md",
        "---\nid: PROP-current\nstatus: draft\naliases: [PROP-old]\n---\n",
    )
    with pytest.raises(ProposalExistsError, match="already declared as an alias"):
        CreateProposalUseCase().execute(workspace, "old", today=TODAY)
    assert not (workspace / "docs/work/proposals/PROP-old").exists()


def _handed_off_sibling(write: Write) -> None:
    """A sibling proposal already handed off: SPEC-sibling exists and no document declares PROP-sibling."""
    write("specs/2026-10/20261001-sibling/spec.md", "---\nid: SPEC-sibling\nstatus: planned\n---\n# [SPEC-sibling] S\n")


def _cite(proposal: Path, text: str) -> None:
    proposal.write_text(proposal.read_text(encoding="utf-8") + f"\n## Notes\n\n{text}\n", encoding="utf-8")


def test_handoff_rewrites_carried_references_to_a_handed_off_sibling(workspace: Path, write: Write) -> None:
    _handed_off_sibling(write)
    proposal = workspace / CreateProposalUseCase().execute(workspace, "later", today=TODAY).path
    _cite(proposal, "Builds on `PROP-sibling`, see also [PROP-sibling].")
    _padr(workspace, "later", "Pick", "", "\nAs `PROP-sibling` decided.\n")
    accept(proposal)
    result = handoff_proposal(workspace, "later", today=TODAY)
    spec = (spec_dir(workspace, "later") / "spec.md").read_text(encoding="utf-8")
    adr = (workspace / result.decisions[0].path).read_text(encoding="utf-8")
    assert "Builds on `SPEC-sibling`, see also `SPEC-sibling`." in spec
    assert "As `SPEC-sibling` decided." in adr and "PROP-sibling" not in spec + adr
    moved = [(r.path, r.old, r.new) for r in result.rewritten if r.kind == "id" and r.old == "PROP-sibling"]
    assert sorted(moved) == sorted(
        [(f"{spec_dir(workspace, 'later').relative_to(workspace).as_posix()}/spec.md", "PROP-sibling", "SPEC-sibling")]
        * 2
        + [(result.decisions[0].path, "PROP-sibling", "SPEC-sibling")]
    )
    assert check(RULE, workspace) == []


def test_handoff_rewrites_carried_aliases_of_other_documents(workspace: Path, write: Write) -> None:
    write(
        "docs/direction/decisions/2026-01/20260101-new.md",
        "---\nid: ADR-new\nstatus: accepted\naliases: [ADR-old]\n---\n",
    )
    _cite(_proposal(workspace, "uses"), "Follows `ADR-old`.")
    result = handoff_proposal(workspace, "uses", today=TODAY)
    spec = (spec_dir(workspace, "uses") / "spec.md").read_text(encoding="utf-8")
    assert "Follows `ADR-new`." in spec
    assert any(r.kind == "id" and (r.old, r.new) == ("ADR-old", "ADR-new") for r in result.rewritten)
    assert check(RULE, workspace) == []


def test_handoff_leaves_outside_files_and_non_alias_references(workspace: Path, write: Write) -> None:
    _handed_off_sibling(write)
    outside_text = "---\nid: ADR-outside\nstatus: accepted\n---\n# [ADR-outside] O\n\nSee `PROP-sibling`.\n"
    outside = write("docs/direction/decisions/2026-01/20260101-outside.md", outside_text)
    write("docs/work/proposals/PROP-draft/proposal.md", "---\nid: PROP-draft\nstatus: draft\n---\n# [PROP-draft] D\n")
    _cite(_proposal(workspace, "keeps", "PROP-keeps-old"), "Beside `PROP-draft`; once `SPEC-keeps-old`.")
    result = handoff_proposal(workspace, "keeps", today=TODAY)
    spec = (spec_dir(workspace, "keeps") / "spec.md").read_text(encoding="utf-8")
    assert "Beside `PROP-draft`; once `SPEC-keeps-old`." in spec
    assert outside.read_text(encoding="utf-8") == outside_text
    assert not any(r.path == "docs/direction/decisions/2026-01/20260101-outside.md" for r in result.rewritten)
    assert {v.file for v in check(RULE, workspace)} == {"docs/direction/decisions/2026-01/20260101-outside.md"}


def test_handoff_rewrites_an_aliased_dependency_and_moved_feedback(workspace: Path, write: Write) -> None:
    write(
        "specs/2026-10/20261001-sibling/spec.md",
        "---\nid: SPEC-sibling\nstatus: planned\naliases: [SPEC-sibling-old]\n---\n# [SPEC-sibling] S\n",
    )
    proposal = workspace / CreateProposalUseCase().execute(workspace, "after", today=TODAY).path
    accept(proposal, "\ndepends_on: [SPEC-sibling-old]")
    feedback = "---\nid: FB-seen\ntitle: Seen\nstatus: open\ncreated_at: 2026-10-01\n---\n# [FB-seen] Seen\n\n`SPEC-sibling-old`\n"
    write(f"{proposal.parent.relative_to(workspace).as_posix()}/feedback/seen.md", feedback)
    handoff_proposal(workspace, "after", today=TODAY)
    target = spec_dir(workspace, "after")
    assert _meta(target / "spec.md")["depends_on"] == ["SPEC-sibling"]
    assert (target / "feedback/seen.md").read_text(encoding="utf-8").endswith("`SPEC-sibling`\n")
    assert check(RULE, workspace) == []
