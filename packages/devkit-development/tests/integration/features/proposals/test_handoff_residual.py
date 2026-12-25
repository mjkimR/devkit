"""Review links outside automatic relocation at the locations a handoff actually leaves them."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli
from spec_support.proposals import MONTH, STAMP, TODAY, accept
from spec_support.types import Write

from devkit_spec.features.proposals import CreateProposalUseCase, handoff_proposal


def _accepted(root: Path) -> None:
    created = CreateProposalUseCase().execute(root, "link-probe", today=TODAY)
    accept(root / created.path)


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting")
@pytest.mark.parametrize("output", ["text", "json"])
def test_handoff_reports_reference_definitions_and_examples_without_editing(
    workspace: Path, write: Write, output: str
) -> None:
    _accepted(workspace)
    target = "work/proposals/PROP-link-probe/proposal.md#heading"
    text = (
        f'[yes]: <{target}> "Title"\n'
        "~~~md\n"
        f"[example]({target})\n"
        "[also]: work/proposals/PROP-link-probe/materials/notes.md\n"
        "~~~\n"
        "[other]: work/proposals/PROP-link-probe-more/proposal.md\n"
        f"[url]: https://example.com/{target}\n"
        f"<!-- [ignored]: {target} -->\n"
    )
    path = write("docs/refs.md", text)
    sibling = write("docs/work/proposals/PROP-other/materials/one.md", "[own]: ../proposal.md\n")

    result = CliRunner().invoke(
        devkit_cli, ["spec", "proposal", "handoff", "link-probe", "-w", str(workspace), "--format", output]
    )

    assert result.exit_code == 0, result.output
    expected = [(1, target), (3, target), (4, "work/proposals/PROP-link-probe/materials/notes.md")]
    if output == "json":
        payload = json.loads(result.stdout)
        assert payload["unresolved"] == [
            {"path": "docs/refs.md", "line": line, "kind": "link", "target": value, "reason": "review"}
            for line, value in expected
        ]
        assert "SPEC_PROPOSAL_LINK_UNRESOLVED" in {notice["code"] for notice in payload["notices"]}
    else:
        assert [line for line in result.stdout.splitlines() if line.startswith("[UNRESOLVED_LINK:")] == [
            f"[UNRESOLVED_LINK: docs/refs.md:{line} kind=link target={value} reason=review]" for line, value in expected
        ]
        assert "SPEC_PROPOSAL_LINK_UNRESOLVED" in result.stderr
        assert "example" in result.stderr
    assert path.read_text() == text
    assert sibling.read_text() == "[own]: ../proposal.md\n"


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting")
@pytest.mark.parametrize("merge", [False, True])
def test_materials_use_their_own_origins_even_in_a_merge(workspace: Path, write: Write, merge: bool) -> None:
    _accepted(workspace)
    dest = f"docs/decisions/materials/{MONTH}/{STAMP}-link-probe"
    text = "[old]: ../proposal.md#heading\n[still valid]: nested/two.md#section\n"
    write("docs/work/proposals/PROP-link-probe/materials/one.md", text)
    write("docs/work/proposals/PROP-link-probe/materials/nested/two.md", "[old]:\n  <../../proposal.md?q#frag>\n")
    if merge:
        write(f"{dest}/existing.md", text)
    write("docs/work/proposals/PROP-link-probe/notes.md", "[old]: proposal.md\n")

    result = handoff_proposal(workspace, "link-probe", today=TODAY)

    assert result.materials_merged is merge
    assert [(item.path, item.line, item.target) for item in result.unresolved] == [
        (f"{dest}/nested/two.md", 2, "../../proposal.md?q#frag"),
        (f"{dest}/notes.md", 1, "proposal.md"),
        (f"{dest}/one.md", 1, "../proposal.md#heading"),
    ]
    assert (workspace / dest / "one.md").read_text() == text
    assert not any(path.startswith(dest) for path in result.rewritten_files)


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting")
def test_feedback_stays_current_but_completed_history_is_excluded(workspace: Path, write: Write) -> None:
    _accepted(workspace)
    done = "specs/2026-09/20260901-done"
    write(f"{done}/spec.md", "---\nid: SPEC-done\nstatus: completed\n---\n")
    target = "docs/work/proposals/./PROP-link%2Dprobe/proposal.md"
    write(f"{done}/plan.md", f"[old]: ../../../{target}\n")
    write(f"{done}/feedback/open.md", f"[old]: ../../../../{target}\n")
    write(
        "docs/work/proposals/PROP-link-probe/feedback/open.md",
        "---\nid: FB-open\ntitle: Question\nstatus: open\ncreated_at: 2026-10-01\n---\n[old]: ../proposal.md\n",
    )

    result = handoff_proposal(workspace, "link-probe", today=TODAY)

    assert [(item.path, item.line) for item in result.unresolved] == [
        (f"{done}/feedback/open.md", 1),
        (f"{result.dir}/feedback/open.md", 7),
    ]


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting")
def test_reference_containers_and_multiline_labels_report_destination_lines(workspace: Path, write: Write) -> None:
    _accepted(workspace)
    target = "work/proposals/PROP-link-probe/proposal.md"
    text = (
        f"> [quoted]: {target}\n\n"
        f"- [listed]: {target}\n\n"
        f"[two\nlines]: {target}\n\n"
        f"> 1. [several\n>    words]:\n>    <{target}> 'Title'\n\n"
        f"[two \\]\nlines]: {target}\n\n"
        f"[unfinished\n\ninvalid]: {target}\n"
        f"plain [inline]: {target}\n"
    )
    path = write("docs/refs.md", text)

    result = handoff_proposal(workspace, "link-probe", today=TODAY)

    assert [(entry.path, entry.line, entry.target) for entry in result.unresolved] == [
        ("docs/refs.md", line, target) for line in (1, 3, 6, 10, 13)
    ]
    assert path.read_text() == text


@pytest.mark.contract("CAP-DLV-proposal-handoff#rewriting")
def test_continued_titles_and_fenced_links_report_destination_lines(workspace: Path, write: Write) -> None:
    _accepted(workspace)
    target = "work/proposals/PROP-link-probe/proposal.md"
    text = (
        f'[bare]: {target} "first\nsecond"\n'
        f"[angle]: <{target}> 'first\nsecond'\n"
        "~~~md\n"
        f"[split](\n  {target}\n)\n"
        f"[two\nwords](<{target}>)\n"
        f'![title]({target} "first\nsecond")\n'
        "[outside](\n"
        "~~~\n"
        f"{target})\n"
    )
    path = write("docs/refs.md", text)
    result = handoff_proposal(workspace, "link-probe", today=TODAY)
    assert [(entry.path, entry.line, entry.target) for entry in result.unresolved] == [
        ("docs/refs.md", line, target) for line in (1, 3, 7, 10, 11)
    ]
    assert path.read_text() == text
