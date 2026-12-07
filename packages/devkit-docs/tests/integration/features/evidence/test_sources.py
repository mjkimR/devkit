"""Evidence sources of ``devkit docs evidence`` and ``devkit docs show`` (``SPEC-frontend-contract-evidence`` AC-01 to
AC-06, ``SPEC-external-evidence-source-scoping`` AC-01, AC-03, AC-04 and AC-08).

The pytest collection is a recorded ``CollectionRun``; each source is a real subprocess: a Python script in the fixture
project that writes the index its mode names (``docs_support.sources``).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.contract import write_file
from docs_support.sources import docs, record_runs, source_entry, source_project


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    """Record each pytest collection run."""
    return record_runs(monkeypatch)


def _project(tmp_path: Path, *entries: str) -> Path:
    return source_project(tmp_path, *entries)


def _source(mode: str, *, name: str = "web", extra: str = "") -> str:
    return source_entry(mode, name=name, extra=extra)


def _source_abs(project_dir: str, mode: str, extra: str = "") -> str:
    command = json.dumps([sys.executable, f"{project_dir}/tools/source.py", mode])
    return f'[[tool.docs.evidence.sources]]\nname = "web"\ncommand = {command}\n{extra}\n'


def _docs(project: Path, *args: str) -> Result:
    return docs(project, *args)


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#evidence-report",
    "CAP-DOCS-contract-evidence#source-index",
    "CAP-DOCS-contract-evidence#source-in-the-report",
)
def test_a_source_merges_after_pytest_sorted_and_named(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("ok"))
    result = _docs(project, "evidence", "CAP-A-x#first")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[:6] == [
        "[RULE_EVIDENCE: CAP-A-x#first counted=2 excluded=1 conditional=0 status=linked marker=- work=-]",
        "[EVIDENCE_TEST: tests/test_a.py::test_one rule=CAP-A-x#first counted=yes reason=- conditional=no source=pytest]",
        "[EVIDENCE_TEST: web/a.test.ts::a rule=CAP-A-x#first counted=no reason=skip conditional=no source=web]",
        "[EVIDENCE_TEST: web/b.test.ts::b rule=CAP-A-x#first counted=yes reason=- conditional=no source=web]",
        "[EVIDENCE_AREA: alpha rules=1 linked=1 unlinked=0 planned=0 partial=0]",
        "[EVIDENCE_SUMMARY: rules=1 covered=1 uncovered=0 linked=1 unlinked=0 planned=0 partial=0 uncollected=0 collected=8 head=-]",
    ]
    report = json.loads(_docs(project, "evidence", "CAP-A-x#first", "--format", "json").stdout)
    assert [test["source"] for test in report["rules"][0]["tests"]] == ["pytest", "web", "web"]
    assert report["summary"]["collected"] == 8


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-index")
def test_a_source_test_alone_makes_a_rule_linked(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("ok"))
    result = _docs(project, "evidence", "CAP-B-y")
    assert result.stdout.splitlines()[0].endswith("status=unlinked marker=- work=-]")
    shown = json.loads(_docs(project, "show", "CAP-A-x#first", "--format", "json").stdout)
    assert shown["rules"][0]["status"] == "linked"
    assert shown["rules"][0]["tests"][1] == {
        "node": "web/a.test.ts::a",
        "counted": False,
        "reason": "skip",
        "conditional": False,
        "source": "web",
    }


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-run")
def test_a_source_runs_from_its_cwd_with_a_fresh_index_outside_the_workspace(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path)
    (project / "web").mkdir()
    write_file(project, ".devkit/config.toml", _source_abs(str(project), "ok", 'cwd = "web"'))
    result = _docs(project, "evidence")
    assert result.exit_code == 0, result.output
    assert "line of output" not in result.output
    seen = json.loads((project / "seen.json").read_text())
    assert Path(seen["root"]) == project.resolve()
    assert Path(seen["cwd"]).resolve() == (project / "web").resolve()
    index = Path(seen["index"])
    assert not index.is_relative_to(project.resolve())
    assert not index.parent.exists()


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-failure")
@pytest.mark.parametrize(
    ("mode", "expected"),
    [("fail", "exited 3"), ("silent", "wrote no contract index"), ("malformed", "the contract index is malformed")],
)
def test_a_failing_source_fails_the_report_with_its_setup(
    tmp_path: Path, runs: list[Path], mode: str, expected: str
) -> None:
    project = _project(tmp_path, _source(mode, extra='setup = "just viewer install"'))
    result = _docs(project, "evidence")
    assert result.exit_code == 2
    assert result.stdout == ""
    assert "EVIDENCE_SOURCE_FAILED" in result.stderr
    assert f"source web: {expected}" in result.stderr
    assert "[FIX]    just viewer install" in result.stderr
    if mode == "fail":
        assert "vitest missing" in result.stderr
    assert not Path(json.loads((project / "seen.json").read_text())["index"]).parent.exists()


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-failure")
def test_a_path_like_command_that_cannot_start_is_broken(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, '[[tool.docs.evidence.sources]]\nname = "web"\ncommand = ["tools/no-such-runner"]\n')
    result = _docs(project, "evidence")
    assert result.exit_code == 2
    assert result.stdout == ""
    assert "EVIDENCE_SOURCE_FAILED" in result.stderr
    assert "source web: could not start tools/no-such-runner" in result.stderr
    assert "[FIX]    Fix the source the message names" in result.stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-validation")
def test_invalid_and_unresolved_keys_warn_and_never_count(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("invalid"))
    result = _docs(project, "evidence", "-n", "0")
    assert result.exit_code == 0, result.output
    assert "EVIDENCE_SOURCE_FAILED" not in result.stderr
    assert result.stderr.count("EVIDENCE_MARKER_INVALID") == 3
    assert "source web: rule key CAP-A-x is invalid (CONTRACT_MARKER_INVALID)" in result.stderr
    assert "source web: rule key CAP-A-x#nope is invalid (DOCS_RULE_UNRESOLVED)" in result.stderr
    assert "source web: rule key CAP-Q-none#x is invalid (DOCS_ID_UNRESOLVED)" in result.stderr
    assert "[TARGET] web/a.test.ts::a" in result.stderr
    lines = result.stdout.splitlines()
    assert lines[0].startswith("[RULE_EVIDENCE: CAP-A-x#first counted=1 ")
    assert lines[1].startswith("[RULE_EVIDENCE: CAP-A-x#second counted=1 ")
    strict = CliRunner().invoke(devkit_cli, ["docs", "evidence", "-w", str(project), "--strict"])
    assert strict.exit_code == 1


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-validation")
def test_a_sources_invalid_list_warns_like_a_key(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("listed"))
    result = _docs(project, "evidence", "--format", "json")
    assert result.exit_code == 0, result.output
    notices = [notice for notice in json.loads(result.stdout)["notices"] if notice["code"] == "EVIDENCE_MARKER_INVALID"]
    assert len(notices) == 1
    assert "source web: rule key CAP-A-x#gone is invalid (DOCS_RULE_UNRESOLVED)" in notices[0]["message"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-validation")
def test_show_returns_no_warning_for_a_dropped_source_key(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("invalid"))
    result = _docs(project, "show", "CAP-A-x#second", "--strict")
    assert result.exit_code == 0, result.output
    assert "EVIDENCE_MARKER_INVALID" not in result.stderr
    assert "[EVIDENCE_TEST: web/b.test.ts::b rule=CAP-A-x#second" in result.stdout


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-scope-enforcement")
def test_an_out_of_scope_key_never_counts_and_warns(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("both", extra='capabilities = ["CAP-A-old"]'))
    result = _docs(project, "evidence", "-n", "0")
    assert result.exit_code == 0, result.output
    assert "[RULE_EVIDENCE: CAP-B-y#only counted=0 excluded=0 conditional=0 status=unlinked" in result.stdout
    assert "[RULE_EVIDENCE: CAP-A-x#second counted=1 " in result.stdout
    assert result.stderr.count("EVIDENCE_MARKER_INVALID") == 1
    assert "source web: rule key CAP-B-y#only is invalid (EVIDENCE_SOURCE_OUT_OF_SCOPE)" in result.stderr
    assert "[TARGET] web/a.test.ts::a" in result.stderr
    strict = CliRunner().invoke(devkit_cli, ["docs", "evidence", "-w", str(project), "--strict"])
    assert strict.exit_code == 1


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-validation")
def test_an_alias_key_counts_under_the_canonical_rule_once(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("alias"))
    report = json.loads(_docs(project, "evidence", "CAP-A-x#first", "--format", "json").stdout)
    assert [(test["node"], test["source"]) for test in report["rules"][0]["tests"]] == [
        ("tests/test_a.py::test_one", "pytest"),
        ("web/b.test.ts::b", "web"),
    ]


@pytest.mark.contract("CAP-DOCS-contract-evidence#lookup-without-collection")
def test_show_degrades_on_a_failing_source(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("fail", extra='setup = "just viewer install"'))
    result = _docs(project, "show", "CAP-A-x#first")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[0].startswith("[RULE_STATUS: CAP-A-x#first status=- ")
    assert "[EVIDENCE_TEST:" not in result.stdout
    assert "RULE_EVIDENCE_UNCOLLECTED" in result.stderr
    assert "EVIDENCE_SOURCE_FAILED" in result.stderr
    strict = CliRunner().invoke(devkit_cli, ["docs", "show", "CAP-A-x#first", "-w", str(project), "--strict"])
    assert strict.exit_code == 1


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-sources")
@pytest.mark.parametrize(
    ("entry", "message"),
    [
        ('name = "web"\ncommand = ["x"]\ntimeout = 3', "expected the keys name and command"),
        ('name = "web"', "expected the keys name and command"),
        ('name = "web"\ncommand = []', "command must be a non-empty array"),
        ('name = "pytest"\ncommand = ["x"]', "not 'pytest'"),
        ('name = "Web"\ncommand = ["x"]', "lower-case letters"),
        ('name = "web"\ncommand = ["x"]\ncwd = "missing"', "is not an existing directory"),
        ('name = "web"\ncommand = ["x"]\ncwd = "./tools"', "canonical form"),
        ('name = "web"\ncommand = ["x"]\ncwd = "../out"', "workspace-relative directory"),
        ('name = "web"\ncommand = ["x"]\nsetup = ""', "setup must be one non-empty line"),
        ('name = "web"\ncommand = ["x"]\ncapabilities = []', "capabilities must be a non-empty array"),
        ('name = "web"\ncommand = ["x"]\ncapabilities = "CAP-A-x"', "capabilities must be a non-empty array"),
        ('name = "web"\ncommand = ["x"]\ncapabilities = [1]', "capabilities must be a non-empty array"),
        (
            'name = "web"\ncommand = ["x"]\ncapabilities = ["CAP-Q-none"]',
            "CAP-Q-none does not resolve (DOCS_ID_UNRESOLVED)",
        ),
        ('name = "web"\ncommand = ["x"]\ncapabilities = ["ADR-a"]', "is a decision document, not a capability"),
        ('name = "web"\ncommand = ["x"]\ncapabilities = ["CAP-A-x", "CAP-A-old"]', "CAP-A-old repeats CAP-A-x"),
    ],
)
def test_a_malformed_entry_fails_evidence_and_show_before_collection(
    tmp_path: Path, runs: list[Path], entry: str, message: str
) -> None:
    project = _project(tmp_path, f"[[tool.docs.evidence.sources]]\n{entry}\n")
    write_file(project, "docs/decisions/ADR-a.md", "---\nid: ADR-a\nstatus: accepted\n---\n# [ADR-a] A\n")
    for args in (["evidence"], ["show", "CAP-A-x#first"]):
        result = _docs(project, *args)
        assert result.exit_code == 2, result.output
        assert "DOCS_CONFIG_INVALID" in result.stderr
        assert message in result.stderr
    assert runs == []
    assert _docs(project, "list", "capability").exit_code == 0


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-sources")
def test_a_duplicate_source_name_is_refused(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, '[[tool.docs.evidence.sources]]\nname = "web"\ncommand = ["x"]\n' * 2)
    result = _docs(project, "evidence")
    assert result.exit_code == 2
    assert "name 'web' is already declared" in result.stderr
    assert runs == []


@pytest.mark.parametrize(
    "table",
    [
        "[tool.docs]\nevidence = 1\n",
        "[tool.docs.evidence]\nother = 1\n",
        "[tool.docs.evidence]\nsources = [1]\n",
    ],
)
def test_a_broken_evidence_table_fails_every_tool_docs_reader(tmp_path: Path, runs: list[Path], table: str) -> None:
    project = _project(tmp_path, table)
    for args in (["list", "capability"], ["evidence"]):
        result = _docs(project, *args)
        assert result.exit_code == 2, result.output
        assert "DOCS_CONFIG_INVALID" in result.stderr
