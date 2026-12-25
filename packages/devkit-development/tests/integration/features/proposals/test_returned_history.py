"""A returned Adaptive attempt remains history throughout a different proposal's handoff."""

from pathlib import Path

import pytest
from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.services.handoff import handed_off
from spec_support.proposals import TODAY
from spec_support.types import Write

from devkit_spec.base.errors import (
    ProposalInvalidError,
    ProposalSlugConflictError,
    ProposalTargetExistsError,
    SpecExistsError,
)
from devkit_spec.features.proposals import CreateProposalUseCase, create_spec, handoff_proposal

BUNDLE = "specs/2026-09/20260901-first"
RETURNED = "---\nid: SPEC-first\ntitle: First attempt\napproach: adaptive-dev\nstatus: returned\naliases: [SPEC-old]\n"
PROPOSAL = "docs/work/proposals/PROP-next/proposal.md"
ACCEPTED = "---\nid: PROP-next\ntitle: Next\nstatus: accepted\n"


def _files(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting")
def test_returned_history_and_live_feedback(workspace: Path, write: Write) -> None:
    write(PROPOSAL, ACCEPTED + "aliases: [PROP-later]\n---\n\n## Notes\n\nSee `PROP-old`.\n")
    refs = f"See [PROP-next], `PROP-later` and [source](../../../{PROPOSAL}).\n"
    anchor = write(f"{BUNDLE}/spec.md", RETURNED + "depends_on: [PROP-next, PROP-retired]\n---\n" + refs)
    notes = write(f"{BUNDLE}/notes.md", refs)
    extra = write(f"{BUNDLE}/experiments/run.md", refs)
    feedback = write(
        f"{BUNDLE}/feedback/FB-open.md",
        "---\nid: FB-open\nstatus: open\n---\n" + refs.replace("../../../", "../../../../"),
    )
    live = write(
        "specs/2026-09/20260902-live/spec.md",
        "---\nid: SPEC-live\ntitle: Live\napproach: adaptive-dev\nstatus: paused\ndepends_on: [PROP-later]\n---\n",
    )
    before = {p: p.read_bytes() for p in (anchor, notes, extra)}

    result = handoff_proposal(workspace, "next", today=TODAY)

    assert before == {p: p.read_bytes() for p in before}
    assert [p for p in result.rewritten_files if p.startswith(BUNDLE)] == [f"{BUNDLE}/feedback/FB-open.md"]
    assert "depends_on: [SPEC-next]" in live.read_text()
    text = feedback.read_text()
    assert text.count("`SPEC-next`") == 2 and "PROP-" not in text
    assert (feedback.parent / text.split("](")[1].split(")")[0]).resolve() == workspace / result.dir / "spec.md"
    # Retained origin lookup cannot turn an Adaptive attempt into a formal handoff.
    assert "See `PROP-old`." in (workspace / result.dir / "spec.md").read_text()
    index = DocumentIndex.load(workspace)
    assert handed_off(index, "PROP-old") is None and handed_off(index, "PROP-first") is None


@pytest.mark.parametrize("alias", ["first", "old"])
def test_translated_alias_collisions_leave_the_source_intact(workspace: Path, write: Write, alias: str) -> None:
    write(f"{BUNDLE}/spec.md", RETURNED + "---\n")
    write(PROPOSAL, ACCEPTED + f"aliases: [PROP-{alias}]\n---\n")
    write("docs/work/proposals/PROP-next/materials/pickup.yaml", "proposal: PROP-next\n")
    before = _files(workspace)
    with pytest.raises(ProposalTargetExistsError) as error:
        handoff_proposal(workspace, "next", today=TODAY)
    assert error.value.target_files == (f"{BUNDLE}/spec.md",)
    assert _files(workspace) == before


@pytest.mark.parametrize("slug", ["first", "old"])
def test_creation_keeps_returned_ids_and_aliases_reserved(workspace: Path, write: Write, slug: str) -> None:
    write(f"{BUNDLE}/spec.md", RETURNED + "---\n")
    before = _files(workspace)
    with pytest.raises(SpecExistsError):
        create_spec(workspace, slug, day=TODAY)
    with pytest.raises(ProposalSlugConflictError):
        CreateProposalUseCase().execute(workspace, slug, today=TODAY)
    assert _files(workspace) == before


@pytest.mark.parametrize("marker", ["unassigned", "adaptive-dev", "null"])
def test_accepted_status_cannot_override_conflicting_ownership(workspace: Path, write: Write, marker: str) -> None:
    write(PROPOSAL, ACCEPTED + f"approach: {marker}\n---\n")
    before = _files(workspace)
    with pytest.raises(ProposalInvalidError, match="formal proposal"):
        handoff_proposal(workspace, "next", today=TODAY)
    assert _files(workspace) == before


def test_a_required_pointer_cannot_be_inserted_in_returned_history(workspace: Path, write: Write) -> None:
    write(PROPOSAL, ACCEPTED + "---\n")
    write(
        "docs/work/proposals/PROP-next/decisions/PADR-new.md",
        "---\nid: PADR-new\nstatus: draft\nsupersedes: [ADR-old]\n---\nSupersedes in part `ADR-old`: parser.\n",
    )
    write(f"{BUNDLE}/spec.md", RETURNED + "---\n")
    write(f"{BUNDLE}/notes.md", "---\nid: ADR-old\nstatus: accepted\n---\n# [ADR-old] Parser\n")
    before = _files(workspace)
    with pytest.raises(ProposalInvalidError, match="historical spec bundle"):
        handoff_proposal(workspace, "next", today=TODAY)
    assert _files(workspace) == before


def test_invalid_return_does_not_hide_a_missing_edge(workspace: Path, write: Write) -> None:
    write(PROPOSAL, ACCEPTED + "---\n")
    write(f"{BUNDLE}/spec.md", RETURNED + "depends_on: [PROP-retired]\n---\n")
    write(f"{BUNDLE}/decisions/gate.yaml", "decision: accept\n")
    before = _files(workspace)
    with pytest.raises(ProposalInvalidError, match="projected dependency graph"):
        handoff_proposal(workspace, "next", today=TODAY)
    assert _files(workspace) == before
