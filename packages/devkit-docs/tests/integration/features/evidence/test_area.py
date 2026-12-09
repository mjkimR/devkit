"""``devkit docs area AREA``: the computed rollup of one capability area (``SPEC-area-status-rollup-and-adr-traces``
AC-01 to AC-09). The collection run is stubbed; active-work providers are stubs."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install, item, returning
from docs_support.sources import record_runs
from docs_support.types import Write

X = "docs/capabilities/a/CAP-A-x.md"
U = "docs/usecases/a/UC-a-u.md"
D = "docs/decisions/ADR-d.md"
OPS = "docs/operations/OPS-o.md"
CAP_X = (
    "---\nid: CAP-A-x\ntitle: X\nsummary: S.\nstatus: active\narea: a\nentrypoints: [src/x.py, src/y.py]\n"
    "related_operations: [OPS-o]\n---\n# [CAP-A-x] X\n\n## 3. Rules\n\n1. **First**: the first rule.\n"
    "2. **Second**: [planned] the second rule.\n3. **Third**: [partial] the third rule.\n"
)
SPEC_B = item("SPEC-b", "spec", "in-progress", "dev-b", (X, "reconcile"))
SUMMARY = (
    "[AREA_SUMMARY: a caps=1 active=1 planned=0 rules=3 planned_rules=1 partial_rules=1 docs=1 adrs=1 ops=1 "
    "blockers=- remarks=- drifted=-]"
)


def _doc(document_id: str, status: str = "active", header: str = "", body: str = "") -> str:
    return f"---\nid: {document_id}\ntitle: T\nsummary: S.\nstatus: {status}\n{header}---\n# [{document_id}] T\n{body}"


def _outcome(*items: str) -> str:
    return "\n## 4. Decision Outcome\n\n" + "".join(f"- {line}\n" for line in items)


def _cap(area: str, status: str = "active") -> str:
    return f"[AREA_CAP: CAP-A-x status={status} rules=3 planned=1 partial=1 linked=- unlinked=- entrypoints=2 " + (
        "active_work=-]" if area == "-" else f"active_work={area}]"
    )


@pytest.fixture
def project(workspace: Path, write: Write) -> Path:
    write(X, CAP_X)
    write(U, _doc("UC-a-u", header="area: a\n"))
    write(D, _doc("ADR-d", "accepted", body=_outcome("Clause. → `CAP-A-x#first` (MUST)")))
    write(OPS, _doc("OPS-o"))
    return workspace


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    return record_runs(monkeypatch)


def _area(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "area", *args, "-w", str(project)])


def _files(root: Path) -> set[str]:
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and not path.relative_to(root).as_posix().startswith(".devkit/transient/")
    }


def _lines(result: Result, sentinel: str) -> list[str]:
    return [line for line in result.stdout.splitlines() if line.startswith(f"[{sentinel}:")]


@pytest.mark.contract(
    "CAP-DOCS-document-lookup#area-rollup",
    "CAP-DOCS-document-lookup#capability-rows",
    "CAP-DOCS-document-lookup#related-decisions",
    "CAP-DOCS-document-lookup#related-operations-guides",
)
def test_area_rollup_prints_ordered_lines_and_writes_nothing(project: Path, runs: list[Path]) -> None:
    before = _files(project)
    result = _area(project, "a")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        SUMMARY,
        _cap("-"),
        f"[AREA_DOC: UC-a-u kind=usecase status=active active_work=- path={U}]",
        f"[AREA_DECISION: ADR-d status=accepted traces=1 planned_traces=0 stale_traces=0 path={D}]",
        f"[AREA_OPS: OPS-o status=active path={OPS}]",
    ]
    assert _files(project) == before and runs == []


@pytest.mark.contract("CAP-DOCS-document-lookup#area-membership")
def test_area_matches_exactly_and_case_insensitively(workspace: Path, write: Write) -> None:
    write("docs/capabilities/A/CAP-A-y.md", _doc("CAP-A-y", header="area: A\n"))
    write("docs/usecases/A/UC-A-v.md", _doc("UC-A-v", header="area: A\n"))
    write("docs/capabilities/a-extra/CAP-AX-z.md", _doc("CAP-AX-z", header="area: a-extra\n"))
    write("docs/usecases/a-extra/UC-ax-w.md", _doc("UC-ax-w", header="area: a-extra\n"))
    result = _area(workspace, "a")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[0].startswith("[AREA_SUMMARY: A caps=1 ")
    assert [line.split()[1] for line in _lines(result, "AREA_CAP") + _lines(result, "AREA_DOC")] == [
        "CAP-A-y",
        "UC-A-v",
    ]
    assert "CAP-AX-z" not in result.stdout and "UC-ax-w" not in result.stdout


@pytest.mark.contract("CAP-DOCS-document-lookup#unknown-area")
def test_unknown_area_fails_and_a_historical_only_area_is_known(project: Path, write: Write) -> None:
    write("docs/capabilities/b/CAP-B-y.md", _doc("CAP-B-y", header="area: b\n"))
    unknown = _area(project, "zz")
    assert unknown.exit_code == 2 and unknown.stdout == ""
    assert "(DOCS_AREA_UNKNOWN)" in unknown.stderr and "areas the selected documents carry: a, b" in unknown.stderr
    write("docs/capabilities/old/CAP-OLD-r.md", _doc("CAP-OLD-r", "retired", header="area: old\n"))
    historical = _area(project, "old")
    assert historical.exit_code == 0, historical.output
    assert historical.stdout.splitlines() == [
        "[AREA_SUMMARY: old caps=0 active=0 planned=0 rules=0 planned_rules=0 partial_rules=0 docs=0 adrs=0 ops=0 "
        "blockers=- remarks=- drifted=-]"
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#evidence-opt-in", "CAP-DOCS-document-lookup#capability-rows")
def test_evidence_counts_run_one_collection_only_when_asked(project: Path, runs: list[Path]) -> None:
    plain = _area(project, "a")
    assert plain.exit_code == 0 and _lines(plain, "AREA_CAP") == [_cap("-")] and runs == []
    evidence = _area(project, "a", "--with-evidence")
    assert evidence.exit_code == 0, evidence.output
    assert _lines(evidence, "AREA_CAP") == [
        "[AREA_CAP: CAP-A-x status=active rules=3 planned=1 partial=1 linked=1 unlinked=0 entrypoints=2 active_work=-]"
    ]
    assert len(runs) == 1


@pytest.mark.contract("CAP-DOCS-document-lookup#related-decisions")
def test_related_decisions_come_from_references_and_parsed_traces(project: Path, write: Write) -> None:
    write("docs/decisions/ADR-e.md", _doc("ADR-e", "accepted", body="\nBuilds on `CAP-A-x`.\n"))
    write(
        "docs/decisions/ADR-f.md",
        _doc("ADR-f", "accepted", body=_outcome('Clause. → CAP-A-x (planned) rule "First" (MUST)')),
    )
    write("docs/decisions/ADR-g.md", _doc("ADR-g", "superseded", body="\nBuilds on `CAP-A-x`.\n"))
    result = _area(project, "a")
    assert result.exit_code == 0, result.output
    assert _lines(result, "AREA_DECISION") == [
        f"[AREA_DECISION: ADR-d status=accepted traces=1 planned_traces=0 stale_traces=0 path={D}]",
        "[AREA_DECISION: ADR-e status=accepted traces=0 planned_traces=0 stale_traces=0 path=docs/decisions/ADR-e.md]",
        "[AREA_DECISION: ADR-f status=accepted traces=1 planned_traces=0 stale_traces=1 path=docs/decisions/ADR-f.md]",
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#related-operations-guides")
def test_related_operations_are_listed_or_referencing(project: Path, write: Write) -> None:
    write("docs/operations/OPS-p.md", _doc("OPS-p", body="\nRuns `CAP-A-x`.\n"))
    write("docs/operations/OPS-q.md", _doc("OPS-q", body="\nUnrelated.\n"))
    result = _area(project, "a")
    assert result.exit_code == 0, result.output
    assert _lines(result, "AREA_OPS") == [
        f"[AREA_OPS: OPS-o status=active path={OPS}]",
        "[AREA_OPS: OPS-p status=active path=docs/operations/OPS-p.md]",
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#area-active-work", "CAP-DOCS-document-lookup#area-notices-never-fail")
def test_active_work_is_opt_in_and_its_notices_never_fail(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = install(monkeypatch, spec=returning(SPEC_B))
    plain = _area(project, "a")
    assert plain.exit_code == 0 and _lines(plain, "AREA_CAP") == [_cap("-")] and calls == []
    work = _area(project, "a", "--active-work")
    assert work.exit_code == 0, work.output
    assert _lines(work, "AREA_CAP") == [_cap("SPEC-b")] and calls == ["spec"]
    assert _lines(work, "AREA_DOC") == [f"[AREA_DOC: UC-a-u kind=usecase status=active active_work=- path={U}]"]
    install(monkeypatch, broken=None)
    failed = _area(project, "a", "--active-work")
    assert failed.exit_code == 0 and "(DOCS_OVERLAY_FAILED)" in failed.stderr
    assert failed.stdout.splitlines()[0] == SUMMARY
    assert _area(project, "a", "--active-work", "--strict").exit_code == 1
    install(monkeypatch, skipping=returning(SPEC_B, skipped=(("dev-q", "budget exceeded"),)))
    partial = _area(project, "a", "--active-work")
    assert partial.exit_code == 0 and "(DOCS_ACTIVE_WORK_PARTIAL)" in partial.stderr
    assert _lines(partial, "AREA_CAP") == [_cap("SPEC-b")]
    assert _area(project, "a", "--active-work", "--strict").exit_code == 0


@pytest.mark.contract("CAP-DOCS-document-lookup#area-rollup")
def test_json_output_has_the_rollup_keys_and_nulls_without_options(project: Path) -> None:
    result = _area(project, "a", "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert list(data) == [
        "area",
        "summary",
        "capabilities",
        "documents",
        "decisions",
        "operations",
        "blockers",
        "remarks",
        "notices",
    ]
    assert data["area"] == "a" and data["summary"]["caps"] == 1
    assert list(data["summary"])[-3:] == ["blockers", "remarks", "drifted"]
    assert data["summary"]["blockers"] is None and data["blockers"] is None
    assert data["summary"]["remarks"] is None and data["summary"]["drifted"] is None and data["remarks"] is None
    [capability] = data["capabilities"]
    assert (capability["linked"], capability["unlinked"], capability["active_work"]) == (None, None, None)
    assert [document["active_work"] for document in data["documents"]] == [None]


@pytest.mark.contract("CAP-DOCS-document-lookup#area-rollup")
def test_namespace_selection(project: Path, write: Write) -> None:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n')
    write("docs/packages/pkg/capabilities/a/CAP-A-p.md", _doc("CAP-A-p", header="area: a\n"))
    scoped = _area(project, "a", "--namespace", "global")
    assert scoped.exit_code == 0, scoped.output
    assert [line.split()[1] for line in _lines(scoped, "AREA_CAP")] == ["CAP-A-x"]
    every = _area(project, "a", "--all-namespaces")
    assert every.exit_code == 0, every.output
    assert [line.split()[1] for line in _lines(every, "AREA_CAP")] == ["CAP-A-p", "CAP-A-x"]
    both = _area(project, "a", "--namespace", "global", "--all-namespaces")
    assert both.exit_code == 2 and "(ARGUMENT_INVALID)" in both.stderr and both.stdout == ""
