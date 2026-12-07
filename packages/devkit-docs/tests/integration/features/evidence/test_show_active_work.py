"""``devkit docs show`` on Living Spec document IDs and the active work of documents and rule capabilities
(``SPEC-active-work-cli-overlay`` AC-01 to AC-05). The collection run is stubbed; providers are stubs."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install, item, returning
from docs_support.types import Write

from devkit_docs.features.evidence.models.evidence import EvidenceIndex
from devkit_docs.features.evidence.repositories.collection import CollectionRun
from devkit_docs.features.evidence.usecases import collect as collect_module

X = "docs/capabilities/a/CAP-A-x.md"
Y = "docs/capabilities/a/CAP-A-y.md"
CAP_X = (
    "---\nid: CAP-A-x\ntitle: X\nsummary: S.\nstatus: active\naliases: [CAP-A-old]\n---\n# [CAP-A-x] X\n\n"
    "## 3. Rules\n\n1. **First**: the first rule.\n2. **Second**: [planned] the second rule.\n"
)
SPEC_B = item("SPEC-b", "spec", "in-progress", "dev-b", (X, "reconcile"))


@pytest.fixture
def project(workspace: Path, write: Write) -> Path:
    write(X, CAP_X)
    write(Y, "---\nid: CAP-A-y\ntitle: Y\nsummary: S.\nstatus: active\n---\n# [CAP-A-y] Y\n")
    write("docs/decisions/ADR-d.md", "---\nid: ADR-d\ntitle: D\nstatus: accepted\n---\n# [ADR-d] D\n")
    write("specs/2026-12/20261207-b/spec.md", "---\nid: SPEC-bb\ntitle: B\nstatus: planned\n---\n# [SPEC-bb] B\n")
    return workspace


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    seen: list[Path] = []

    def run(root: Path, python: str) -> CollectionRun:
        seen.append(root)
        return CollectionRun(0, "0 tests collected", json.dumps(EvidenceIndex(0, {}).to_dict()))

    monkeypatch.setattr(collect_module, "run_collection", run)
    return seen


def _show(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "show", *args, "-w", str(project)])


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#document-lookup",
    "CAP-DOCS-contract-evidence#one-collection-per-call",
)
def test_a_document_lookup_shows_active_work_without_collection(
    project: Path, runs: list[Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    install(monkeypatch, spec=returning(SPEC_B))
    result = _show(project, "CAP-A-x")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        f"[DOCUMENT_SHOW: CAP-A-x kind=capability status=active path={X} title=X]",
        "[ACTIVE_WORK: CAP-A-x work=SPEC-b kind=spec status=in-progress ref=dev-b via=reconcile]",
        "[RULE_SHOW: rules=0 documents=1 collected=- head=-]",
    ]
    data = json.loads(_show(project, "CAP-A-x", "--format", "json").stdout)
    assert list(data) == ["head", "collected", "rules", "documents", "active_work", "notices"]
    assert (data["collected"], data["rules"], data["notices"]) == (None, [], [])
    assert data["documents"] == [
        {"id": "CAP-A-x", "kind": "capability", "status": "active", "path": X, "title": "X", "alias": None}
    ]
    assert data["active_work"] == {
        "CAP-A-x": [{"id": "SPEC-b", "kind": "spec", "status": "in-progress", "ref": "dev-b", "via": "reconcile"}]
    }
    assert runs == []


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#active-work-of-a-rules-capability",
    "CAP-DOCS-contract-evidence#active-work-beside-markers",
    "CAP-DOCS-contract-evidence#one-collection-per-call",
)
def test_rules_carry_their_capability_s_active_work_once(
    project: Path, runs: list[Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    install(monkeypatch, spec=returning(SPEC_B))
    result = _show(project, "CAP-A-x#first", "CAP-A-x#second", "CAP-A-x")
    assert result.exit_code == 0, result.output
    lines = result.stdout.splitlines()
    assert [line for line in lines if line.startswith("[ACTIVE_WORK:")] == [
        "[ACTIVE_WORK: CAP-A-x work=SPEC-b kind=spec status=in-progress ref=dev-b via=reconcile]"
    ]
    assert "[RULE_SHOW: rules=2 documents=1 collected=0 head=-]" in lines
    second = next(line for line in lines if line.startswith("[RULE_STATUS: CAP-A-x#second"))
    assert "marker=planned counted=" in second and " work=" not in second
    assert len(runs) == 1
    install(monkeypatch, spec=returning())
    quiet = _show(project, "CAP-A-x#second")
    assert not any(line.startswith("[ACTIVE_WORK:") for line in quiet.stdout.splitlines())
    assert next(line for line in quiet.stdout.splitlines() if line.startswith("[RULE_STATUS:")) == second


@pytest.mark.contract("CAP-DOCS-contract-evidence#rule-arguments-only")
def test_argument_kinds_and_errors(project: Path, runs: list[Path], monkeypatch: pytest.MonkeyPatch) -> None:
    calls = install(monkeypatch, spec=returning(SPEC_B))
    decision = _show(project, "ADR-d", "CAP-A-old", "CAP-A-x")
    assert decision.exit_code == 0, decision.output
    assert decision.stdout.splitlines()[:2] == [
        "[DOCUMENT_SHOW: ADR-d kind=decision status=accepted path=docs/decisions/ADR-d.md title=D]",
        f"[DOCUMENT_SHOW: CAP-A-x kind=capability status=active path={X} title=X alias=CAP-A-old]",
    ]
    assert "documents=2" in decision.stdout
    calls.clear()
    spec = _show(project, "SPEC-bb")
    assert spec.exit_code == 2 and "(ARGUMENT_INVALID)" in spec.stderr and "SPEC-bb is a spec document" in spec.stderr
    missing = _show(project, "CAP-A-x", "CAP-NOPE-z")
    assert missing.exit_code == 2 and "(DOCS_ID_UNRESOLVED)" in missing.stderr
    assert missing.stdout == "" and runs == [] and calls == []


@pytest.mark.contract("CAP-DOCS-document-lookup#document-level-matching")
def test_matching_is_exact_ordered_and_first_provider_wins(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install(
        monkeypatch,
        a=returning(
            item("SPEC-b", "spec", "in-progress", "dev-b", (X, "reconcile"), ("docs/capabilities/a/", "targets")),
            item(
                "PROP-c", "proposal", "accepted", None, (X, "targets"), ("docs/none.md", "owns"), (f"{Y}#r", "targets")
            ),
        ),
        b=returning(item("SPEC-b", "spec", "planned", None, (X, "targets"))),
    )
    data = json.loads(_show(project, "CAP-A-x", "CAP-A-y", "--format", "json").stdout)
    assert [(work["id"], work["status"]) for work in data["active_work"]["CAP-A-x"]] == [
        ("PROP-c", "accepted"),
        ("SPEC-b", "in-progress"),
    ]
    assert data["active_work"]["CAP-A-y"] == []


@pytest.mark.contract(
    "CAP-DOCS-document-lookup#provider-failure-isolation",
    "CAP-DOCS-document-lookup#skipped-sources-reported",
    "CAP-DOCS-document-lookup#no-overlay-without-a-provider",
)
def test_failures_and_skipped_sources_never_block_the_lookup(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install(monkeypatch, skipping=returning(SPEC_B, skipped=(("dev-q", "budget exceeded"),)))
    partial = _show(project, "CAP-A-x")
    assert partial.exit_code == 0 and "[ACTIVE_WORK: CAP-A-x work=SPEC-b" in partial.stdout
    assert "(DOCS_ACTIVE_WORK_PARTIAL)" in partial.stderr and "dev-q: budget exceeded" in partial.stderr
    assert _show(project, "CAP-A-x", "--strict").exit_code == 0
    install(
        monkeypatch,
        a=lambda _root, _documents: (_ for _ in ()).throw(RuntimeError("provider broke")),
        b=lambda _root, _documents: {"items": "nope"},
        c=returning(SPEC_B),
    )
    failed = _show(project, "CAP-A-x")
    assert failed.exit_code == 0 and "[ACTIVE_WORK: CAP-A-x work=SPEC-b" in failed.stdout
    assert failed.stderr.count("(DOCS_OVERLAY_FAILED)") == 2
    assert "extension: a" in failed.stderr and "extension: b" in failed.stderr
    assert _show(project, "CAP-A-x", "--strict").exit_code == 1
    install(monkeypatch)
    alone = _show(project, "CAP-A-x")
    assert alone.exit_code == 0 and "ACTIVE_WORK" not in alone.stdout and alone.stderr == ""
