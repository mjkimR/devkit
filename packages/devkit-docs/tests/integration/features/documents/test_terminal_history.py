"""Terminal statuses are historical in browsing and search (``SPEC-list-terminal-statuses-historical``)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex

FEEDBACK = ("open", "resolved", "promoted", "dismissed", "forwarded")


def _doc(document_id: str, **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {document_id}\n{header}---\nThe slow sync observation.\n"


def _docs(*args: str, workspace: Path) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(workspace)])


def _ids(result: Result) -> list[str]:
    return [line.split()[1] for line in result.stdout.splitlines() if line.startswith("[DOCUMENT: ")]


@pytest.fixture
def settled(workspace: Path, write: Write) -> Path:
    for status in FEEDBACK:
        write(f"specs/2026-10/feedback/20261026-{status}.md", _doc(f"FB-{status}", status=status, title="Slow sync"))
    write("docs/direction/decisions/2026-10/20261026-kept.md", _doc("ADR-kept", status="accepted"))
    write("docs/direction/decisions/2026-10/20261026-old.md", _doc("ADR-old", status="Superseded"))
    write("docs/work/proposals/PROP-live/proposal.md", _doc("PROP-live", status="draft"))
    write("docs/work/proposals/PROP-no/proposal.md", _doc("PROP-no", status="rejected"))
    write("specs/2026-10/20261001-done/spec.md", _doc("SPEC-done", status="completed"))
    return workspace


@pytest.mark.contract("CAP-DOCS-document-model#terminal-statuses")
def test_terminal_statuses_are_hidden_by_default(settled: Path) -> None:
    result = _docs("list", "feedback", "decision", "proposal", workspace=settled)
    assert result.exit_code == 0
    assert _ids(result) == ["ADR-kept", "PROP-live", "FB-open"]
    assert result.stdout.splitlines()[-2:] == [
        "[PAGE: total=3 offset=0 limit=20 count=3 next=- hidden=6]",
        f"[HISTORY_CMD: uv run devkit docs list feedback decision proposal --history -w {settled}]",
    ]


def test_history_shows_them(settled: Path) -> None:
    result = _docs("list", "feedback", "decision", "proposal", "--history", workspace=settled)
    assert result.exit_code == 0
    assert sorted(_ids(result)) == sorted(
        ["ADR-kept", "ADR-old", "PROP-live", "PROP-no", *(f"FB-{status}" for status in FEEDBACK)]
    )
    assert result.stdout.splitlines()[-1] == "[PAGE: total=9 offset=0 limit=20 count=9 next=- hidden=0]"


def test_a_listed_status_shows_its_documents_whatever_their_history(settled: Path) -> None:
    resolved = _docs("list", "feedback", "--status", "resolved", workspace=settled)
    assert _ids(resolved) == ["FB-resolved"]
    assert resolved.stdout.splitlines()[-1].endswith(" hidden=0]")
    completed = _docs("list", "spec", "--status", "completed", workspace=settled)
    assert _ids(completed) == ["SPEC-done"]
    assert completed.stdout.splitlines()[-1].endswith(" hidden=0]")


def test_the_page_reports_what_it_hid(settled: Path) -> None:
    result = _docs("list", "feedback", "-n", "0", workspace=settled)
    assert result.stdout.splitlines()[-2:] == [
        "[PAGE: total=1 offset=0 limit=0 count=1 next=- hidden=4]",
        f"[HISTORY_CMD: uv run devkit docs list feedback --history -w {settled} --limit 0]",
    ]
    payload = json.loads(_docs("list", "feedback", "--format", "json", workspace=settled).stdout)
    assert payload["total"] == 1 and payload["hidden"] == 4
    assert [d["historical"] for d in payload["documents"]] == [False]


def test_no_hint_without_hidden_documents(workspace: Path, write: Write) -> None:
    write("specs/2026-10/feedback/20261026-open.md", _doc("FB-open", status="open"))
    result = _docs("list", "feedback", workspace=workspace)
    assert result.stdout.splitlines()[-1] == "[PAGE: total=1 offset=0 limit=20 count=1 next=- hidden=0]"
    assert "[HISTORY_CMD:" not in result.stdout


@pytest.mark.contract("CAP-DOCS-document-model#terminal-statuses", "CAP-DOCS-document-search#candidates")
def test_every_kind_selection_and_search_follow_the_rule(settled: Path) -> None:
    listed = _docs("list", workspace=settled)
    assert sorted(_ids(listed)) == ["ADR-kept", "FB-open", "PROP-live"]
    assert listed.stdout.splitlines()[-2].endswith(" hidden=7]")
    found = _docs(
        "search", "slow", "sync", "--kind", "feedback", "--mode", "lexical", "--format", "json", workspace=settled
    )
    assert [hit["id"] for hit in json.loads(found.stdout)["hits"]] == ["FB-open"]
    every = _docs(
        "search",
        "slow",
        "sync",
        "--kind",
        "feedback",
        "--mode",
        "lexical",
        "--history",
        "--format",
        "json",
        workspace=settled,
    )
    assert sorted(hit["id"] for hit in json.loads(every.stdout)["hits"]) == sorted(f"FB-{s}" for s in FEEDBACK)


@pytest.mark.contract("CAP-DOCS-document-model#terminal-statuses")
def test_historical_ids_stay_resolvable(settled: Path) -> None:
    result = _docs("resolve", "ADR-old", workspace=settled)
    assert result.exit_code == 0
    assert result.stdout.startswith("[DOCUMENT: ADR-old kind=decision status=Superseded ")


def test_terminal_documents_stay_out_of_the_rules_history(settled: Path) -> None:
    index = DocumentIndex.load(settled)
    old = index.resolve("ADR-old")
    assert index.is_terminal(old) and index.is_browsing_historical(old)
    assert not index.is_historical(old)


@pytest.fixture
def retired_living(workspace: Path, write: Write) -> Path:
    for status, suffix in (("active", "kept"), ("retired", "old"), ('" Retired "', "gone")):
        write(
            f"docs/behavior/capabilities/a/CAP-A-{suffix}.md", _doc(f"CAP-A-{suffix}", status=status, title="Slow sync")
        )
        write(f"docs/behavior/usecases/a/UC-{suffix}.md", _doc(f"UC-{suffix}", status=status, title="Slow sync"))
        write(f"docs/behavior/ux/a/UX-{suffix}.md", _doc(f"UX-{suffix}", status=status, title="Slow sync"))
        write(
            f"docs/system/architecture/ARCH-01-{suffix}.md", _doc(f"ARCH-01-{suffix}", status=status, title="Slow sync")
        )
    return workspace


@pytest.mark.contract("CAP-DOCS-document-model#terminal-statuses")
def test_retired_living_spec_documents_are_historical(retired_living: Path) -> None:
    kinds = ("capability", "usecase", "ux", "architecture")
    listed = _docs("list", *kinds, workspace=retired_living)
    assert sorted(_ids(listed)) == ["ARCH-01-kept", "CAP-A-kept", "UC-kept", "UX-kept"]
    assert listed.stdout.splitlines()[-2].endswith(" hidden=8]")
    every = _docs("list", *kinds, "--history", workspace=retired_living)
    assert len(_ids(every)) == 12
    retired = _docs("list", *kinds, "--status", "retired", workspace=retired_living)
    assert len(_ids(retired)) == 8 and "CAP-A-kept" not in _ids(retired)
    found = _docs("search", "slow", "sync", "--mode", "lexical", "--format", "json", workspace=retired_living)
    assert sorted(hit["id"] for hit in json.loads(found.stdout)["hits"]) == [
        "ARCH-01-kept", "CAP-A-kept", "UC-kept", "UX-kept",
    ]  # fmt: skip
    resolved = _docs("resolve", "CAP-A-gone", workspace=retired_living)
    assert resolved.exit_code == 0 and resolved.stdout.startswith("[DOCUMENT: CAP-A-gone kind=capability ")


@pytest.mark.contract("CAP-DOCS-document-model#terminal-statuses")
def test_retired_living_spec_documents_stay_queryable_and_out_of_default_evidence(
    retired_living: Path, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    from devkit_docs.features.evidence.models.evidence import EvidenceIndex
    from devkit_docs.features.evidence.repositories.collection import CollectionRun
    from devkit_docs.features.evidence.usecases import collect as collect_module

    for suffix, status in (("kept", "active"), ("old", "retired")):
        write(
            f"docs/behavior/capabilities/a/CAP-A-{suffix}.md",
            _doc(f"CAP-A-{suffix}", status=status, title="Slow sync", usecases=f"[UC-{suffix}]")
            + "\n## 3. Rules\n\n1. **Sync**: the sync rule.\n",
        )
    empty = json.dumps(EvidenceIndex(0, {}).to_dict())
    monkeypatch.setattr(collect_module, "run_collection", lambda root, python: CollectionRun(0, "0 tests", empty))
    evidence = _docs("evidence", "--format", "json", workspace=retired_living)
    assert evidence.exit_code == 0, evidence.output
    assert [rule["id"] for rule in json.loads(evidence.stdout)["rules"]] == ["CAP-A-kept#sync"]
    named = json.loads(_docs("evidence", "CAP-A-old", "--format", "json", workspace=retired_living).stdout)
    assert [rule["id"] for rule in named["rules"]] == ["CAP-A-old#sync"]
    refs = _docs("refs", "CAP-A-old", workspace=retired_living)
    assert refs.exit_code == 0 and "UC-old" in refs.stdout
    every = _docs(
        "search", "slow", "sync", "--mode", "lexical", "--history", "--format", "json", workspace=retired_living
    )
    assert {"UC-old", "UX-old", "ARCH-01-old"} <= {hit["id"] for hit in json.loads(every.stdout)["hits"]}


@pytest.mark.contract("CAP-DOCS-document-model#milestone-archive-placement")
def test_only_completed_spec_bundles_mark_their_directory_as_history(settled: Path, write: Write) -> None:
    write("specs/2026-10/20261001-done/plan.md", _doc("PLAN-done", status="draft"))
    write("specs/2026-10/20261001-done/feedback/slow.md", _doc("FB-slow", status="open"))
    write("docs/_archive/work/roadmap/MS-old.md", _doc("MS-old", status="done"))
    write("docs/_archive/work/roadmap/MS-back.md", _doc("MS-back", status="active"))
    write("docs/work/roadmap/MS-left.md", _doc("MS-left", status="dropped"))
    write("docs/work/roadmap/MS-live.md", _doc("MS-live", status="active"))
    write("docs/packages/api/_archive/work/roadmap/MS-api.md", _doc("MS-api", status="done"))
    index = DocumentIndex.load(settled)
    history = [
        "specs/2026-10/20261001-done/plan.md",
        "specs/2026-10/20261001-done/notes.txt",
        "docs/_archive/work/roadmap/MS-old.md",
        "docs/work/roadmap/MS-left.md",
        "docs/packages/api/_archive/work/roadmap/MS-api.md",
    ]
    current = [
        "specs/2026-10/20261001-done/feedback/slow.md",
        "docs/_archive/work/roadmap/MS-back.md",
        "docs/work/roadmap/MS-live.md",
        "docs/packages/api/behavior/capabilities/a/CAP-A-x.md",
        "docs/packages/api/_archive/work/roadmap/MS-next.md",
    ]
    assert [path for path in history if not index.is_historical_path(path)] == []
    assert [path for path in current if index.is_historical_path(path)] == []
