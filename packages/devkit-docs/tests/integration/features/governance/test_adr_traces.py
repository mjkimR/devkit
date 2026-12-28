"""The ``devkit.hygiene`` extension ``docs-adr-traces`` (``SPEC-area-status-rollup-and-adr-traces`` AC-12). Fixture IDs
(CAP-A-x, ADR-d, ...) are plain test data."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit.advisory import Level
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

from devkit_docs.features.governance.usecases.adr_traces import stale_traces

CAP = "---\nid: CAP-A-x\ntitle: X\nsummary: S.\narea: a\nstatus: active\n---\n# [CAP-A-x] X\n\n1. **First**: one.\n"
ADR = "---\nid: {id}\ntitle: D\nstatus: {status}\n---\n# [{id}] D\n\n## 4. Decision Outcome\n\n{items}"
STALE = '- Landed. → CAP-A-x (planned) rule "First" (MUST)\n'
PLANNED = '- Not yet. → CAP-A-x (planned) rule "Later" (MUST)\n'


@pytest.fixture
def project(workspace: Path, write: Write) -> Path:
    write("docs/behavior/capabilities/a/CAP-A-x.md", CAP)
    write("docs/direction/decisions/ADR-d.md", ADR.format(id="ADR-d", status="accepted", items=STALE + PLANNED))
    write("docs/direction/decisions/ADR-old.md", ADR.format(id="ADR-old", status="superseded", items=STALE))
    return workspace


@pytest.mark.contract("CAP-DOCS-document-model#stale-trace-notice")
def test_one_notice_per_stale_item_of_an_accepted_decision(project: Path) -> None:
    found = stale_traces(project)
    assert found is not None
    (notice,) = found
    assert (notice.code, notice.level) == ("DOCS_ADR_TRACE_PLANNED_STALE", Level.NOTICE)
    assert list(notice.target_files) == ["docs/direction/decisions/ADR-d.md:10"]
    assert notice.fix == "Replace the trace with: → `CAP-A-x#first` (MUST)"
    assert stale_traces(project / "docs" / "direction/decisions") is None


@pytest.mark.contract("CAP-DOCS-document-model#stale-trace-notice")
def test_the_hygiene_run_reports_it_through_the_installed_entry_point_without_failing(project: Path) -> None:
    for strict in ([], ["--strict"]):
        result = CliRunner().invoke(devkit_cli, ["rules", "check", "-p", "hygiene", *strict, "-w", str(project)])
        assert result.exit_code == 0, result.output
        assert result.stderr.count("(DOCS_ADR_TRACE_PLANNED_STALE) ADR-d:") == 1
        assert "ADR-old" not in result.stderr
        assert "[FIX]    Replace the trace with: → `CAP-A-x#first` (MUST)" in result.stderr
