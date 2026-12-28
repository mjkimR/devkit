"""``AreaRollupUseCase``: the computed rollup of one capability area (``SPEC-area-status-rollup-and-adr-traces``
AC-01 to AC-09), and the removed ``devkit docs area`` command (``SPEC-cli-prune-features`` AC-04). The collection run
is stubbed; active-work providers are stubs. The area object is read as JSON (``AreaRollup.to_dict`` rendered)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from devkit.advisory import ArgumentError, ExitCode, Level
from devkit_dist.adapters.cli import render_json
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install, item, returning
from docs_support.sources import record_runs
from docs_support.types import Write

from devkit_docs.base.errors import AreaUnknownError
from devkit_docs.features.evidence.usecases.area import AreaRollup, AreaRollupUseCase

X = "docs/behavior/capabilities/a/CAP-A-x.md"
U = "docs/behavior/usecases/a/UC-a-u.md"
D = "docs/direction/decisions/ADR-d.md"
OPS = "docs/reference/operations/OPS-o.md"
CAP_X = (
    "---\nid: CAP-A-x\ntitle: X\nsummary: S.\nstatus: active\narea: a\nentrypoints: [src/x.py, src/y.py]\n"
    "related_operations: [OPS-o]\n---\n# [CAP-A-x] X\n\n## 3. Rules\n\n1. **First**: the first rule.\n"
    "2. **Second**: [planned] the second rule.\n3. **Third**: [partial] the third rule.\n"
)
SPEC_B = item("SPEC-b", "spec", "in-progress", "dev-b", (X, "reconcile"))
SUMMARY: dict[str, int | None] = {
    "caps": 1,
    "active": 1,
    "planned": 0,
    "rules": 3,
    "planned_rules": 1,
    "partial_rules": 1,
    "invariants": 0,
    "invariant_rules": 0,
    "planned_invariant_rules": 0,
    "partial_invariant_rules": 0,
    "docs": 1,
    "adrs": 1,
    "ops": 1,
    "blockers": None,
    "remarks": None,
    "drifted": None,
}


def _doc(document_id: str, status: str = "active", header: str = "", body: str = "") -> str:
    return f"---\nid: {document_id}\ntitle: T\nsummary: S.\nstatus: {status}\n{header}---\n# [{document_id}] T\n{body}"


def _outcome(*items: str) -> str:
    return "\n## 4. Decision Outcome\n\n" + "".join(f"- {line}\n" for line in items)


def _cap(linked: int | None = None, unlinked: int | None = None) -> dict[str, object]:
    return {
        "id": "CAP-A-x",
        "status": "active",
        "path": X,
        "rules": 3,
        "planned": 1,
        "partial": 1,
        "linked": linked,
        "unlinked": unlinked,
        "entrypoints": 2,
        "active_work": None,
    }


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


def _rollup(
    project: Path,
    area: str = "a",
    *,
    with_evidence: bool = False,
    active_work: bool = False,
    namespace: str | None = None,
    all_namespaces: bool = False,
) -> AreaRollup:
    return AreaRollupUseCase().execute(
        project,
        area,
        with_evidence=with_evidence,
        active_work=active_work,
        namespace=namespace,
        all_namespaces=all_namespaces,
    )


def _data(rollup: AreaRollup) -> dict[str, Any]:
    return json.loads(render_json(rollup.to_dict()))


def _files(root: Path) -> set[str]:
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and not path.relative_to(root).as_posix().startswith(".devkit/transient/")
    }


def _ids(rows: list[dict[str, Any]]) -> list[str]:
    return [row["id"] for row in rows]


def _codes(rollup: AreaRollup) -> list[tuple[str, Level]]:
    return [(notice.code, notice.level) for notice in rollup.notices]


def test_the_removed_area_command_is_an_unknown_command(project: Path) -> None:
    # SPEC-cli-prune-features AC-04: no alias answers the removed name; click reports its usage error.
    result = CliRunner().invoke(devkit_cli, ["docs", "area", "documents", "-w", str(project)])
    assert result.exit_code == 2 and result.stdout == ""
    assert "No such command 'area'" in result.stderr


@pytest.mark.contract(
    "CAP-DOCS-document-lookup#area-rollup",
    "CAP-DOCS-document-lookup#capability-rows",
    "CAP-DOCS-document-lookup#related-decisions",
    "CAP-DOCS-document-lookup#related-operations-guides",
)
def test_area_rollup_orders_its_rows_and_writes_nothing(project: Path, runs: list[Path]) -> None:
    before = _files(project)
    data = _data(_rollup(project))
    assert data["summary"] == SUMMARY
    assert data["capabilities"] == [_cap()]
    assert data["documents"] == [
        {"id": "UC-a-u", "kind": "usecase", "status": "active", "path": U, "active_work": None}
    ]
    assert data["decisions"] == [
        {"id": "ADR-d", "status": "accepted", "path": D, "traces": 1, "planned_traces": 0, "stale_traces": 0}
    ]
    assert data["operations"] == [{"id": "OPS-o", "status": "active", "path": OPS}]
    assert _files(project) == before and runs == []


@pytest.mark.contract("CAP-DOCS-document-lookup#area-membership")
def test_area_matches_exactly_and_case_insensitively(workspace: Path, write: Write) -> None:
    write("docs/behavior/capabilities/A/CAP-A-y.md", _doc("CAP-A-y", header="area: A\n"))
    write("docs/behavior/usecases/A/UC-A-v.md", _doc("UC-A-v", header="area: A\n"))
    write("docs/behavior/capabilities/a-extra/CAP-AX-z.md", _doc("CAP-AX-z", header="area: a-extra\n"))
    write("docs/behavior/usecases/a-extra/UC-ax-w.md", _doc("UC-ax-w", header="area: a-extra\n"))
    data = _data(_rollup(workspace))
    assert data["area"] == "A" and data["summary"]["caps"] == 1
    assert _ids(data["capabilities"]) + _ids(data["documents"]) == ["CAP-A-y", "UC-A-v"]


@pytest.mark.contract("CAP-DOCS-document-lookup#unknown-area")
def test_unknown_area_fails_and_a_historical_only_area_is_known(project: Path, write: Write) -> None:
    write("docs/behavior/capabilities/b/CAP-B-y.md", _doc("CAP-B-y", header="area: b\n"))
    with pytest.raises(AreaUnknownError) as unknown:
        _rollup(project, "zz")
    assert unknown.value.code == "DOCS_AREA_UNKNOWN" and unknown.value.exit_code is ExitCode.ERROR
    assert "areas the selected documents carry: a, b" in str(unknown.value.fix)
    write("docs/behavior/capabilities/old/CAP-OLD-r.md", _doc("CAP-OLD-r", "retired", header="area: old\n"))
    historical = _rollup(project, "old")
    assert historical.area == "old"
    assert historical.summary == {key: None if value is None else 0 for key, value in SUMMARY.items()}
    assert historical.capabilities == [] and historical.documents == []


@pytest.mark.contract("CAP-DOCS-document-lookup#evidence-opt-in", "CAP-DOCS-document-lookup#capability-rows")
def test_evidence_counts_run_one_collection_only_when_asked(project: Path, runs: list[Path]) -> None:
    assert _data(_rollup(project))["capabilities"] == [_cap()] and runs == []
    assert _data(_rollup(project, with_evidence=True))["capabilities"] == [_cap(linked=1, unlinked=0)]
    assert len(runs) == 1


@pytest.mark.contract("CAP-DOCS-document-lookup#related-decisions")
def test_related_decisions_come_from_references_and_parsed_traces(project: Path, write: Write) -> None:
    write("docs/direction/decisions/ADR-e.md", _doc("ADR-e", "accepted", body="\nBuilds on `CAP-A-x`.\n"))
    write(
        "docs/direction/decisions/ADR-f.md",
        _doc("ADR-f", "accepted", body=_outcome('Clause. → CAP-A-x (planned) rule "First" (MUST)')),
    )
    write("docs/direction/decisions/ADR-g.md", _doc("ADR-g", "superseded", body="\nBuilds on `CAP-A-x`.\n"))
    decisions = _data(_rollup(project))["decisions"]
    assert [
        (row["id"], row["status"], row["traces"], row["planned_traces"], row["stale_traces"], row["path"])
        for row in decisions
    ] == [
        ("ADR-d", "accepted", 1, 0, 0, D),
        ("ADR-e", "accepted", 0, 0, 0, "docs/direction/decisions/ADR-e.md"),
        ("ADR-f", "accepted", 1, 0, 1, "docs/direction/decisions/ADR-f.md"),
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#related-operations-guides")
def test_related_operations_are_listed_or_referencing(project: Path, write: Write) -> None:
    write("docs/reference/operations/OPS-p.md", _doc("OPS-p", body="\nRuns `CAP-A-x`.\n"))
    write("docs/reference/operations/OPS-q.md", _doc("OPS-q", body="\nUnrelated.\n"))
    assert _data(_rollup(project))["operations"] == [
        {"id": "OPS-o", "status": "active", "path": OPS},
        {"id": "OPS-p", "status": "active", "path": "docs/reference/operations/OPS-p.md"},
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#area-active-work", "CAP-DOCS-document-lookup#area-notices-never-fail")
def test_active_work_is_opt_in_and_its_notices_never_fail(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = install(monkeypatch, spec=returning(SPEC_B))
    plain = _data(_rollup(project))
    assert plain["capabilities"] == [_cap()] and calls == []
    work = _rollup(project, active_work=True)
    data = _data(work)
    [capability] = data["capabilities"]
    assert _ids(capability["active_work"]) == ["SPEC-b"] and calls == ["spec"]
    assert [document["active_work"] for document in data["documents"]] == [[]] and work.notices == []
    install(monkeypatch, broken=None)
    failed = _rollup(project, active_work=True)
    assert _codes(failed) == [("DOCS_OVERLAY_FAILED", Level.WARNING)] and failed.summary == SUMMARY
    install(monkeypatch, skipping=returning(SPEC_B, skipped=(("dev-q", "budget exceeded"),)))
    partial = _rollup(project, active_work=True)
    assert _codes(partial) == [("DOCS_ACTIVE_WORK_PARTIAL", Level.NOTICE)]
    [capability] = _data(partial)["capabilities"]
    assert _ids(capability["active_work"]) == ["SPEC-b"]


@pytest.mark.contract("CAP-DOCS-document-lookup#area-rollup")
def test_the_area_object_has_the_rollup_keys_and_nulls_without_options(project: Path) -> None:
    data = _data(_rollup(project))
    assert list(data) == [
        "area",
        "summary",
        "capabilities",
        "invariants",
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
    write("docs/packages/pkg/behavior/capabilities/a/CAP-A-p.md", _doc("CAP-A-p", header="area: a\n"))
    assert _ids(_data(_rollup(project, namespace="global"))["capabilities"]) == ["CAP-A-x"]
    assert _ids(_data(_rollup(project, all_namespaces=True))["capabilities"]) == ["CAP-A-p", "CAP-A-x"]
    with pytest.raises(ArgumentError) as both:
        _rollup(project, namespace="global", all_namespaces=True)
    assert both.value.code == "ARGUMENT_INVALID"
