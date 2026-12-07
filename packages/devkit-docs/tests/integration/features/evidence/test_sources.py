"""Evidence sources of ``devkit docs evidence`` and ``devkit docs show`` (``SPEC-frontend-contract-evidence`` AC-01 to
AC-06).

The pytest collection is a recorded ``CollectionRun``; each source is a real subprocess: a Python script in the fixture
project that writes the index its mode names.
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.contract import write_file, write_project

from devkit_docs.features.evidence.models.evidence import EvidenceIndex, EvidenceTest
from devkit_docs.features.evidence.repositories.collection import CollectionRun
from devkit_docs.features.evidence.usecases import collect as collect_module

PYTEST_INDEX = EvidenceIndex(3, {"CAP-A-x#first": (EvidenceTest("tests/test_a.py::test_one", True, None, False),)})

SOURCE = """\
import json, os, pathlib, sys

mode = sys.argv[1]
index = os.environ["DEVKIT_CONTRACT_INDEX"]
record = pathlib.Path(os.environ["DEVKIT_WORKSPACE_ROOT"]) / "seen.json"
record.write_text(json.dumps({"index": index, "root": os.environ["DEVKIT_WORKSPACE_ROOT"], "cwd": os.getcwd()}))
print("line of output")
tests = [
    {"node": "web/b.test.ts::b", "counted": True, "reason": None, "conditional": False},
    {"node": "web/a.test.ts::a", "counted": False, "reason": "skip", "conditional": False},
]
rules = {
    "ok": {"CAP-A-x#first": tests},
    "alias": {"CAP-A-old#first": tests[:1], "CAP-A-x#first": tests[:1]},
    "invalid": {"CAP-A-x": tests[:1], "CAP-A-x#nope": tests[1:], "CAP-Q-none#x": tests},
}
if mode == "fail":
    print("vitest missing", file=sys.stderr)
    sys.exit(3)
if mode == "silent":
    sys.exit(0)
if mode == "malformed":
    pathlib.Path(index).write_text('{"version": 1, "collected": -1, "rules": {}}')
    sys.exit(0)
pathlib.Path(index).write_text(json.dumps({"version": 1, "collected": 5, "rules": rules[mode]}))
"""


@pytest.fixture
def runs(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    """Record each pytest collection run and answer with ``PYTEST_INDEX``."""
    seen: list[Path] = []

    def run(root: Path, python: str) -> CollectionRun:
        seen.append(root)
        return CollectionRun(0, "3 tests collected", json.dumps(PYTEST_INDEX.to_dict()))

    monkeypatch.setattr(collect_module, "run_collection", run)
    return seen


def _project(tmp_path: Path, *entries: str) -> Path:
    project = write_project(tmp_path / "project")
    write_file(project, "tools/source.py", SOURCE)
    write_file(project, ".devkit/config.toml", "\n".join(textwrap.dedent(entry) for entry in entries))
    return project


def _source(mode: str, *, name: str = "web", extra: str = "") -> str:
    command = json.dumps([sys.executable, str(Path("tools/source.py")), mode])
    return f'[[tool.docs.evidence.sources]]\nname = "{name}"\ncommand = {command}\n{extra}\n'


def _source_abs(project_dir: str, mode: str, extra: str = "") -> str:
    command = json.dumps([sys.executable, f"{project_dir}/tools/source.py", mode])
    return f'[[tool.docs.evidence.sources]]\nname = "web"\ncommand = {command}\n{extra}\n'


def _docs(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(project)])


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
        "[EVIDENCE_SUMMARY: rules=1 covered=1 uncovered=0 linked=1 unlinked=0 planned=0 partial=0 collected=8 head=-]",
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
def test_a_source_that_cannot_start_names_its_command_and_a_default_fix(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, '[[tool.docs.evidence.sources]]\nname = "web"\ncommand = ["no-such-runner-xyz"]\n')
    result = _docs(project, "evidence")
    assert result.exit_code == 2
    assert "source web: could not start no-such-runner-xyz" in result.stderr
    assert "[FIX]    Make the source the message names runnable" in result.stderr


@pytest.mark.contract("CAP-DOCS-contract-evidence#source-validation")
def test_invalid_and_unresolved_keys_are_listed_with_their_codes(tmp_path: Path, runs: list[Path]) -> None:
    project = _project(tmp_path, _source("invalid"))
    result = _docs(project, "evidence")
    assert result.exit_code == 2
    assert "source web: invalid rule IDs:" in result.stderr
    assert "CONTRACT_MARKER_INVALID CAP-A-x node=web/b.test.ts::b" in result.stderr
    assert "DOCS_RULE_UNRESOLVED CAP-A-x#nope node=web/a.test.ts::a" in result.stderr
    assert "DOCS_ID_UNRESOLVED CAP-Q-none#x node=web/b.test.ts::b" in result.stderr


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
    ],
)
def test_a_malformed_entry_fails_evidence_and_show_before_collection(
    tmp_path: Path, runs: list[Path], entry: str, message: str
) -> None:
    project = _project(tmp_path, f"[[tool.docs.evidence.sources]]\n{entry}\n")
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
