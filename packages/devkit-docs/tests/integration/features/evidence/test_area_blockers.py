"""``devkit docs area AREA --blockers``: the provider-fed blockers layer of the area rollup, and ``show`` and ``list``
never asking a blocker provider (``SPEC-area-blockers-overlay`` AC-01 to AC-03). Providers are stubs; the collection
run is stubbed."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install, item, returning
from docs_support.blockers import BLOCKERS_GROUP, blocker, reporting
from docs_support.sources import record_runs
from docs_support.types import Write

X = "docs/capabilities/a/CAP-A-x.md"
Y = "docs/capabilities/a/CAP-A-y.md"
B1 = blocker("B1", "problem", "Worker\n  held", "dev-q:q/envelopes/worker-02.yaml", X)
B2 = blocker("B2", "question", "Which order?", "q/envelopes/worker-01.yaml", Y, X)
B3 = blocker("B3", "dependency", "depends on SPEC-z (planned)", "q/spec.md", "docs/capabilities/a/CAP-A-gone.md")
SUMMARY = "[AREA_SUMMARY: a caps=2 active=2 planned=0 rules=1 planned_rules=0 partial_rules=0 docs=0 adrs=0 ops=0 "
LINES = [
    '[AREA_BLOCKER: B1 kind=problem doc=CAP-A-x source=dev-q:q/envelopes/worker-02.yaml summary="Worker held"]',
    '[AREA_BLOCKER: B2 kind=question doc=CAP-A-x source=q/envelopes/worker-01.yaml summary="Which order?"]',
    '[AREA_BLOCKER: B2 kind=question doc=CAP-A-y source=q/envelopes/worker-01.yaml summary="Which order?"]',
]


def _cap(identifier: str, body: str = "") -> str:
    return f"---\nid: {identifier}\ntitle: T\nsummary: S.\nstatus: active\narea: a\n---\n# [{identifier}] T\n{body}"


@pytest.fixture
def project(workspace: Path, write: Write) -> Path:
    write(X, _cap("CAP-A-x", "\n## 3. Rules\n\n1. **First**: the first rule.\n"))
    write(Y, _cap("CAP-A-y"))
    write("docs/capabilities/b/CAP-B-z.md", _cap("CAP-B-z").replace("area: a", "area: b"))
    return workspace


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    return record_runs(monkeypatch)


def _docs(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(project)])


def _lines(result: Result, sentinel: str) -> list[str]:
    return [line for line in result.stdout.splitlines() if line.startswith(f"[{sentinel}:")]


@pytest.mark.contract(
    "CAP-DOCS-document-lookup#area-blockers",
    "CAP-DOCS-document-lookup#blocker-providers",
    "CAP-DOCS-document-lookup#blocker-matching",
)
def test_area_blockers_lists_each_blocker_per_area_document(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = install(monkeypatch, group=BLOCKERS_GROUP, spec=reporting(B2, B3, B1))
    result = _docs(project, "area", "a", "--blockers")
    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    assert lines[0] == f"{SUMMARY}blockers=2 remarks=- drifted=-]"
    assert lines[-3:] == LINES and _lines(result, "AREA_BLOCKER") == LINES
    assert calls == ["spec"] and result.stderr == ""
    data = json.loads(_docs(project, "area", "a", "--blockers", "--format", "json").stdout)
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
    assert list(data["summary"])[-4:] == ["ops", "blockers", "remarks", "drifted"] and data["summary"]["blockers"] == 2
    assert data["blockers"] == [
        {
            "id": "B1",
            "kind": "problem",
            "summary": "Worker held",
            "source": "dev-q:q/envelopes/worker-02.yaml",
            "documents": ["CAP-A-x"],
        },
        {
            "id": "B2",
            "kind": "question",
            "summary": "Which order?",
            "source": "q/envelopes/worker-01.yaml",
            "documents": ["CAP-A-x", "CAP-A-y"],
        },
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#area-blockers")
def test_blockers_outside_the_area_are_not_counted(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    outside = blocker("B5", "feedback", "Elsewhere", "docs/feedback/FB-x.md", "docs/capabilities/b/CAP-B-z.md", Y)
    install(monkeypatch, group=BLOCKERS_GROUP, spec=reporting(outside, blocker("B6", "feedback", "B only", "f.md")))
    result = _docs(project, "area", "a", "--blockers", "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert data["summary"]["blockers"] == 1
    assert [(record["id"], record["documents"]) for record in data["blockers"]] == [("B5", ["CAP-A-y"])]


@pytest.mark.contract("CAP-DOCS-document-lookup#blocker-matching")
def test_a_blocker_id_two_providers_report_is_kept_from_the_first(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    again = blocker("B1", "feedback", "Second report", "docs/feedback/FB-y.md", Y)
    install(monkeypatch, group=BLOCKERS_GROUP, a=reporting(B1), b=reporting(again, B2))
    result = _docs(project, "area", "a", "--blockers")
    assert result.exit_code == 0, result.output
    assert _lines(result, "AREA_BLOCKER") == LINES


@pytest.mark.contract("CAP-DOCS-document-lookup#area-blockers")
def test_without_the_flag_no_blocker_provider_is_called(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = install(monkeypatch, group=BLOCKERS_GROUP, spec=reporting(B1, B2))
    result = _docs(project, "area", "a")
    assert result.exit_code == 0, result.output
    assert (
        result.stdout.splitlines()[0] == f"{SUMMARY}blockers=- remarks=- drifted=-]"
        and _lines(result, "AREA_BLOCKER") == []
    )
    data = json.loads(_docs(project, "area", "a", "--format", "json").stdout)
    assert data["summary"]["blockers"] is None and data["blockers"] is None
    assert calls == []


@pytest.mark.parametrize(
    "broken",
    [
        None,
        lambda _root, _documents: (_ for _ in ()).throw(RuntimeError("provider broke")),
        lambda _root, _documents: "not a mapping",
        reporting(blocker("B9", "blocked", "S", "s.md", X)),
        reporting({"id": "B9", "kind": "problem", "summary": "S", "source": "s.md", "paths": X}),
    ],
)
@pytest.mark.contract(
    "CAP-DOCS-document-lookup#blocker-provider-failure-isolation", "CAP-DOCS-document-lookup#area-notices-never-fail"
)
def test_a_failing_provider_warns_and_the_others_still_apply(
    project: Path, monkeypatch: pytest.MonkeyPatch, broken: object
) -> None:
    install(monkeypatch, group=BLOCKERS_GROUP, a=broken, b=reporting(B1))  # type: ignore[arg-type]
    result = _docs(project, "area", "a", "--blockers")
    assert result.exit_code == 0, result.output
    assert _lines(result, "AREA_BLOCKER") == LINES[:1]
    assert result.stderr.count("(DOCS_OVERLAY_FAILED)") == 1 and "extension: a" in result.stderr
    assert _docs(project, "area", "a", "--blockers", "--strict").exit_code == 1
    data = json.loads(_docs(project, "area", "a", "--blockers", "--format", "json").stdout)
    (notice,) = data["notices"]
    assert notice["code"] == "DOCS_OVERLAY_FAILED" and notice["advisory"]["details"] == ["extension: a"]


@pytest.mark.contract(
    "CAP-DOCS-document-lookup#skipped-blocker-sources-reported", "CAP-DOCS-document-lookup#area-notices-never-fail"
)
def test_skipped_sources_add_one_partial_notice_that_never_fails(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    skipped = (("dev-q", "budget exceeded"), ("plan-r:r/envelopes", "unreadable"))
    install(monkeypatch, group=BLOCKERS_GROUP, spec=reporting(B1, skipped=skipped))
    result = _docs(project, "area", "a", "--blockers")
    assert result.exit_code == 0, result.output
    assert _lines(result, "AREA_BLOCKER") == LINES[:1]
    assert result.stderr.count("(DOCS_BLOCKERS_PARTIAL)") == 1
    assert "dev-q: budget exceeded" in result.stderr and "plan-r:r/envelopes: unreadable" in result.stderr
    assert _docs(project, "area", "a", "--blockers", "--strict").exit_code == 0
    data = json.loads(_docs(project, "area", "a", "--blockers", "--format", "json").stdout)
    (notice,) = data["notices"]
    assert notice["code"] == "DOCS_BLOCKERS_PARTIAL"
    assert notice["advisory"]["details"] == ["dev-q: budget exceeded", "plan-r:r/envelopes: unreadable"]


@pytest.mark.contract("CAP-DOCS-document-lookup#no-blockers-without-a-provider")
def test_no_provider_gives_an_empty_layer_without_notice(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install(monkeypatch, group=BLOCKERS_GROUP)
    result = _docs(project, "area", "a", "--blockers")
    assert result.exit_code == 0, result.output
    assert (
        result.stdout.splitlines()[0] == f"{SUMMARY}blockers=0 remarks=- drifted=-]"
        and _lines(result, "AREA_BLOCKER") == []
    )
    assert result.stderr == ""
    data = json.loads(_docs(project, "area", "a", "--blockers", "--format", "json").stdout)
    assert (data["summary"]["blockers"], data["blockers"], data["notices"]) == (0, [], [])


@pytest.mark.contract("CAP-DOCS-document-lookup#blockers-are-read-only")
def test_show_and_list_never_ask_a_blocker_provider(
    project: Path, runs: list[Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    install(monkeypatch, spec=returning(item("SPEC-b", "spec", "in-progress", "dev-b", (X, "reconcile"))))
    commands = [
        ("show", "CAP-A-x"),
        ("show", "CAP-A-x", "--format", "json"),
        ("list",),
        ("list", "--format", "json"),
        ("list", "--active-work"),
        ("list", "--active-work", "--format", "json"),
    ]
    install(monkeypatch, group=BLOCKERS_GROUP)
    without = [_docs(project, *command) for command in commands]
    calls = install(monkeypatch, group=BLOCKERS_GROUP, spec=reporting(B1, B2))
    with_provider = [_docs(project, *command) for command in commands]
    assert calls == []
    for command, before, after in zip(commands, without, with_provider, strict=True):
        assert before.exit_code == after.exit_code == 0, (command, before.output)
        assert (after.stdout, after.stderr) == (before.stdout, before.stderr), command
    assert "SPEC-b" in with_provider[4].stdout
