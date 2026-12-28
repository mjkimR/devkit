"""Milestones remain discoverable history and provenance survives source deletion."""

from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli

from devkit_docs.features.documents import DocumentIndex, parse_document
from devkit_docs.features.documents.models.ids import Kind


@pytest.mark.contract("CAP-DOCS-document-model#historical-documents")
def test_milestone_history_and_current_outgoing_members(workspace: Path, write) -> None:
    write("docs/work/roadmap/MS-old.md", "---\nid: MS-old\nstatus: done\nproposals: [PROP-x]\n---\n")
    write("docs/work/roadmap/MS-next.md", "---\nid: MS-next\nstatus: planned\ndepends_on: [MS-old]\n---\n")
    write("docs/work/proposals/PROP-x/proposal.md", "---\nid: PROP-x\nstatus: draft\n---\n")
    index = DocumentIndex.load(workspace)
    old = index.resolve("MS-old")
    assert old.kind is Kind.MILESTONE and index.is_historical(old)
    assert not index.is_historical(index.resolve("MS-next"))
    assert set(index.incoming("MS-old")) == {"MS-next"}
    assert old.proposals == ("PROP-x",)
    assert set(index.incoming("PROP-x")) == {"MS-old"}
    runner = CliRunner()
    listed = runner.invoke(cli, ["docs", "list", "milestone", "-w", str(workspace)])
    assert listed.exit_code == 0 and "[DOCUMENT: MS-next" in listed.stdout and "[DOCUMENT: MS-old" not in listed.stdout
    history = runner.invoke(cli, ["docs", "list", "milestone", "--history", "-w", str(workspace)])
    assert history.exit_code == 0 and "[DOCUMENT: MS-old" in history.stdout


@pytest.mark.contract("CAP-DOCS-document-model#provenance")
def test_kind_scoped_fields_and_unresolved_provenance() -> None:
    document = parse_document("docs/a.md", "---\nid: CAP-A-a\nmilestone: MS-a\ndepends_on: []\n---\n")
    assert document is not None and len(document.issues) == 2 and document.references == []
    spec = parse_document(
        "specs/2026-10/20261018-a/spec.md", "---\nid: SPEC-a\ndecomposed_from: PROP-gone\nsupersedes: PROP-old\n---\n"
    )
    assert spec is not None and spec.references == []
    assert [(ref.field, ref.target) for ref in spec.provenance] == [
        ("decomposed_from", "PROP-gone"),
        ("supersedes", "PROP-old"),
    ]


@pytest.mark.parametrize("archive", ["docs/_archive/work/roadmap", "docs/work/roadmap/_archive"])
@pytest.mark.parametrize("status", ["done", "dropped"])
@pytest.mark.contract("CAP-DOCS-document-model#historical-documents")
def test_archived_identity_refs_and_cli_history(workspace: Path, write, status: str, archive: str) -> None:
    path = f"{archive}/MS-old-{status}.md"
    identifier = f"MS-old-{status}"
    write(
        path,
        f"---\nid: {identifier}\naliases: [MS-alias]\ntitle: Archived history\nsummary: Archived history searchable marker.\nstatus: {status}\n---\n# [{identifier}] History\n",
    )
    write("docs/work/roadmap/MS-live.md", f"---\nid: MS-live\nstatus: active\ndepends_on: [{identifier}]\n---\n")
    write(f"{archive}/MS-invalid.md", "---\nid: MS-invalid\nstatus: active\n---\n")
    index = DocumentIndex.load(workspace)
    if archive.endswith("/_archive"):
        assert not index.declares("MS-alias")
        assert not index.declares(identifier)
        assert not index.declares("MS-invalid")
        return
    assert index.resolve("MS-alias").path == path
    assert set(index.incoming(identifier)) == {"MS-live"}
    assert index.resolve("MS-invalid").path == f"{archive}/MS-invalid.md"
    assert not index.is_historical(index.resolve("MS-invalid"))
    runner = CliRunner()

    def invoke(*args: str):
        result = runner.invoke(cli, ["docs", *args, "-w", str(workspace)])
        assert result.exit_code == 0, result.output
        return result.stdout

    assert path in invoke("resolve", "MS-alias")
    assert "MS-live" in invoke("refs", identifier, "--direction", "in")
    assert identifier not in invoke("list", "milestone")
    assert identifier in invoke("list", "milestone", "--status", status)
    assert identifier in invoke("list", "milestone", "--history")
    assert f"[HIT: {identifier} " not in invoke("search", identifier, "--mode", "lexical")
    assert f"[HIT: {identifier} " in invoke("search", identifier, "--mode", "lexical", "--history")


_SIX = {
    "docs/work/roadmap/MS-root-live.md": "active",
    "docs/_archive/work/roadmap/MS-root-done.md": "done",
    "docs/work/roadmap/_archive/MS-root-legacy.md": "dropped",
    "docs/packages/pkg/work/roadmap/MS-pkg-live.md": "planned",
    "docs/packages/pkg/_archive/work/roadmap/MS-pkg-done.md": "done",
    "docs/packages/pkg/work/roadmap/_archive/MS-pkg-legacy.md": "done",
}


def _six(write) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n')
    for path, status in _SIX.items():
        identifier = path.rsplit("/", 1)[1].removesuffix(".md")
        depends = "" if status != "active" else "depends_on: [MS-pkg-done, MS-root-legacy]\n"
        write(path, f"---\nid: {identifier}\ntitle: {identifier}\nstatus: {status}\n{depends}---\n# [{identifier}] X\n")


@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_only_milestones_in_grouped_roots_are_indexed_and_listed(workspace: Path, write) -> None:
    _six(write)
    index = DocumentIndex.load(workspace)
    for path, status in _SIX.items():
        if "/roadmap/_archive/" in path:
            assert not index.declares(Path(path).stem)
            continue
        document = index.resolve(path.rsplit("/", 1)[1].removesuffix(".md"))
        assert document.path == path and document.kind is Kind.MILESTONE
        assert index.is_historical(document) is (status in {"done", "dropped"})
    assert set(index.incoming("MS-pkg-done")) == {"MS-root-live"}
    assert set(index.incoming("MS-root-legacy")) == {"MS-root-live"}
    runner = CliRunner()

    def ids(*args: str) -> set[str]:
        result = runner.invoke(cli, ["docs", "list", "milestone", "--all-namespaces", *args, "-w", str(workspace)])
        assert result.exit_code == 0, result.output
        return {line.split()[1] for line in result.stdout.splitlines() if line.startswith("[DOCUMENT: ")}

    assert ids() == {"MS-root-live", "MS-pkg-live"}
    assert ids("--history") == {
        path.rsplit("/", 1)[1].removesuffix(".md") for path in _SIX if "/roadmap/_archive/" not in path
    }


@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_a_done_milestone_marks_only_its_own_file_as_history(workspace: Path, write) -> None:
    _six(write)
    neighbours = [
        "docs/_archive/work/roadmap/MS-root-stray.md",
        "docs/work/roadmap/_archive/MS-root-other.md",
        "docs/packages/pkg/_archive/work/roadmap/MS-pkg-stray.md",
        "docs/packages/pkg/work/roadmap/_archive/MS-pkg-other.md",
    ]
    for path in neighbours:
        identifier = path.rsplit("/", 1)[1].removesuffix(".md")
        write(path, f"---\nid: {identifier}\nstatus: active\n---\n")
    write("docs/packages/pkg/behavior/capabilities/a/CAP-A-x.md", "---\nid: CAP-A-x\nstatus: active\narea: a\n---\n")
    index = DocumentIndex.load(workspace)
    historical = {
        path for path, status in _SIX.items() if status in {"done", "dropped"} and "/roadmap/_archive/" not in path
    }
    assert {path for path in _SIX if index.is_historical_path(path)} == historical
    current = [
        *neighbours,
        "docs/packages/pkg/behavior/capabilities/a/CAP-A-x.md",
        "docs/packages/pkg/notes.md",
        "docs/x.md",
    ]
    assert [path for path in current if index.is_historical_path(path)] == []
