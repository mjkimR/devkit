"""Real pytest, ``devkit docs evidence`` and ``devkit docs show`` runs against fixture projects
(``SPEC-contract-test-marker`` AC-06, AC-07, AC-10 and AC-13; ``SPEC-rule-status-lookup`` AC-08;
``SPEC-opt-in-contract-evidence`` AC-09 and AC-11). Fixture rule IDs:
CAP-A-x#first, CAP-A-x#second, CAP-B-y#only."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from docs_support.contract import write_file, write_project

REPOSITORY = Path(__file__).resolve().parents[6]
DIST_CONFIG = REPOSITORY / "packages" / "devkit-dist" / "pyproject.toml"

CONFIG = """\
    [tool.pytest.ini_options]
    testpaths = ["tests"]
    addopts = ["--strict-markers"{extra}]
"""

TESTS = """\
    import pytest


    @pytest.mark.contract("CAP-A-x#first")
    def test_one():
        pass


    @pytest.mark.xfail(reason="not yet")
    @pytest.mark.contract("CAP-A-x#first")
    def test_two():
        assert False
"""


def _environment(temporary: Path) -> dict[str, str]:
    environment = {key: value for key, value in os.environ.items() if not key.startswith("PYTEST_")}
    environment["TMPDIR"] = str(temporary)
    return environment


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com", *args], check=True)


@pytest.fixture
def temporary(tmp_path: Path) -> Path:
    path = tmp_path / "temporary"
    path.mkdir()
    return path


def _project(root: Path, tests: str = TESTS, extra: str = "") -> Path:
    write_project(root)
    write_file(root, "pyproject.toml", CONFIG.format(extra=extra))
    write_file(root, "tests/test_a.py", tests)
    _git(root, "init", "-q")
    _git(root, "add", ".")
    _git(root, "commit", "-q", "-m", "fixture")
    return root


def _evidence(root: Path, temporary: Path, *args: str, command: str = "evidence") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "devkit_dist", "docs", command, *args, "-w", str(root)],
        cwd=root,
        capture_output=True,
        text=True,
        env=_environment(temporary),
        check=False,
    )


def _head(root: Path) -> str:
    return subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()


@pytest.mark.contract("CAP-DOCS-contract-evidence#missing-evidence-is-data")
def test_the_report_comes_from_one_real_collection(tmp_path: Path, temporary: Path) -> None:
    root = _project(tmp_path / "project")
    result = _evidence(root, temporary)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        "[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0 status=linked marker=-]",
        "[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0 status=unlinked marker=-]",
        "[RULE_EVIDENCE: CAP-B-y#only counted=0 excluded=0 conditional=0 status=unlinked marker=-]",
        "[EVIDENCE_AREA: alpha rules=2 linked=1 unlinked=1 planned=0 partial=0]",
        "[EVIDENCE_AREA: beta rules=1 linked=0 unlinked=1 planned=0 partial=0]",
        "[EVIDENCE_SUMMARY: rules=3 covered=1 uncovered=2 linked=1 unlinked=2 planned=0 partial=0 uncollected=0 collected=2 "
        f"head={_head(root)}]",
        "[PAGE: total=3 offset=0 limit=20 count=3 next=-]",
    ]
    assert list(temporary.iterdir()) == []


def test_a_named_rule_in_json_lists_its_real_node_ids(tmp_path: Path, temporary: Path) -> None:
    root = _project(tmp_path / "project")
    result = _evidence(root, temporary, "CAP-A-x#first", "--format", "json")
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert [test["node"] for test in data["rules"][0]["tests"]] == [
        "tests/test_a.py::test_one",
        "tests/test_a.py::test_two",
    ]
    assert data["summary"]["statuses"] == {"linked": 1, "unlinked": 0, "planned": 0, "partial": 0}


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#one-collection-per-call",
    "CAP-DOCS-contract-evidence#computed-status",
)
def test_show_computes_status_from_one_real_collection(tmp_path: Path, temporary: Path) -> None:
    root = _project(tmp_path / "project")
    result = _evidence(root, temporary, "CAP-A-x#first", "CAP-A-x#second", command="show")
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    statuses = [line.split()[1:3] for line in lines if line.startswith("[RULE_STATUS:")]
    assert statuses == [["CAP-A-x#first", "status=linked"], ["CAP-A-x#second", "status=unlinked"]]
    assert [line for line in lines if line.startswith("[EVIDENCE_TEST:")] == [
        "[EVIDENCE_TEST: tests/test_a.py::test_one rule=CAP-A-x#first counted=yes reason=- conditional=no source=pytest]",
        "[EVIDENCE_TEST: tests/test_a.py::test_two rule=CAP-A-x#first counted=no reason=xfail conditional=no source=pytest]",
    ]
    assert f"[RULE_SHOW: rules=2 documents=0 collected=2 head={_head(root)}]" in lines
    assert lines[-2:] == ["[RULE_TEXT: CAP-A-x#second lines=1]", "2. **Second**: the second rule."]
    assert list(temporary.iterdir()) == []


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-report")
def test_an_empty_test_tree_reports_nothing_collected(tmp_path: Path, temporary: Path) -> None:
    root = _project(tmp_path / "project", tests="")
    result = _evidence(root, temporary, "--uncovered", "--limit", "0")
    assert result.returncode == 0, result.stderr
    assert (
        "[EVIDENCE_SUMMARY: rules=3 covered=0 uncovered=3 linked=0 unlinked=3 planned=0 partial=0 uncollected=0 collected=0 "
        f"head={_head(root)}]"
    ) in result.stdout


STALE = """\
    import pytest


    @pytest.mark.contract("CAP-A-x#first", "CAP-A-x#none")
    def test_a():
        pass
"""


@pytest.mark.contract("CAP-DOCS-contract-evidence#invalid-marker-notice", "CAP-DOCS-contract-evidence#evidence-report")
def test_a_stale_marker_is_a_warning_of_the_real_report(tmp_path: Path, temporary: Path) -> None:
    """``SPEC-opt-in-contract-evidence`` AC-11."""
    root = _project(tmp_path / "project", tests=STALE, extra=', "-W", "error"')
    result = _evidence(root, temporary, "CAP-A-x#first")
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[0].startswith("[RULE_EVIDENCE: CAP-A-x#first counted=1 ")
    assert "(EVIDENCE_MARKER_INVALID)" in result.stderr
    assert "argument CAP-A-x#none is invalid (DOCS_RULE_UNRESOLVED)" in result.stderr
    assert "[TARGET] tests/test_a.py::test_a" in result.stderr
    assert _evidence(root, temporary, "CAP-A-x#first", "--strict").returncode == 1
    assert list(temporary.iterdir()) == []


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-report", "CAP-DOCS-contract-evidence#strict-validation")
def test_a_project_with_strict_validation_fails_the_collection(tmp_path: Path, temporary: Path) -> None:
    root = _project(tmp_path / "project", tests=STALE)
    write_file(root, "pyproject.toml", CONFIG.format(extra="") + "    contract_strict = true\n")
    result = _evidence(root, temporary)
    assert result.returncode == 2
    assert "EVIDENCE_COLLECTION_FAILED" in result.stderr
    assert "DOCS_RULE_UNRESOLVED tests/test_a.py::test_a" in result.stderr
    assert list(temporary.iterdir()) == []


@pytest.mark.contract("CAP-DOCS-contract-evidence#plugin-disabled")
def test_an_opted_out_project_is_evidence_plugin_disabled(tmp_path: Path, temporary: Path) -> None:
    root = _project(
        tmp_path / "project",
        tests='@__import__("pytest").mark.contract("own")\ndef test_a():\n    pass\n',
        extra=', "-p", "no:devkit-contract"]\nmarkers = ["contract: own marker"',
    )
    result = _evidence(root, temporary)
    assert result.returncode == 2
    assert "EVIDENCE_PLUGIN_DISABLED" in result.stderr
    assert list(temporary.iterdir()) == []


@pytest.mark.parametrize("strict", [False, True])
@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#validation-at-collection", "CAP-DOCS-contract-evidence#strict-validation"
)
def test_under_xdist_an_invalid_marker_warns_or_strictly_stops_its_module(
    tmp_path: Path, temporary: Path, strict: bool
) -> None:
    # A temporary directory inside a checkout has an enclosing pytest project.
    write_file(tmp_path, "pytest.ini", "[pytest]\n")
    root = write_project(tmp_path / "project")
    write_file(root, "pyproject.toml", CONFIG.format(extra=""))
    ran = tmp_path / "ran"
    write_file(root, "tests/test_good.py", "def test_good():\n    pass\n")
    write_file(
        root,
        "tests/test_bad.py",
        f"""\
        import pathlib

        import pytest


        @pytest.mark.contract("CAP-A-x#none")
        def test_bad():
            pathlib.Path({str(ran)!r}).write_text("ran")
        """,
    )
    strict_args = ["--contract-strict"] if strict else []
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-n",
            "2",
            "-p",
            "no:cacheprovider",
            "--strict-markers",
            *strict_args,
            "tests",
        ],
        cwd=root,
        capture_output=True,
        text=True,
        env=_environment(temporary),
        check=False,
    )
    assert "DOCS_RULE_UNRESOLVED" in result.stdout
    if strict:
        assert result.returncode != 0
        assert not ran.exists()
    else:
        assert result.returncode == 0, result.stdout
        assert "ContractMarkerWarning" in result.stdout
        assert ran.exists()


@pytest.mark.contract("CAP-DOCS-contract-evidence#workspace-configuration")
def test_a_marked_test_collects_under_the_dist_configuration_when_opted_out(tmp_path: Path, temporary: Path) -> None:
    write_file(
        tmp_path,
        "test_marked.py",
        '@__import__("pytest").mark.contract("CAP-A-x#first")\ndef test_marked():\n    pass\n',
    )
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-c",
            str(DIST_CONFIG),
            "--rootdir",
            str(tmp_path),
            "-p",
            "no:devkit-contract",
            "-p",
            "no:cacheprovider",
            "-W",
            "error",
            str(tmp_path / "test_marked.py"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        env=_environment(temporary),
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "1 passed" in result.stdout
    assert "warning" not in result.stdout.lower()


SOURCE = """\
    import json, os, pathlib

    test = {"node": "web/a.test.ts::a", "counted": True, "reason": None, "conditional": False}
    index = {"version": 1, "collected": 4, "rules": {"CAP-B-y#only": [test]}}
    pathlib.Path(os.environ["DEVKIT_CONTRACT_INDEX"]).write_text(json.dumps(index))
"""


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-report", "CAP-DOCS-contract-evidence#source-in-the-report")
def test_a_declared_source_merges_into_a_real_collection(tmp_path: Path, temporary: Path) -> None:
    root = tmp_path / "project"
    write_project(root)
    write_file(root, "tools/source.py", SOURCE)
    write_file(
        root,
        ".devkit/config.toml",
        f'[[tool.docs.evidence.sources]]\nname = "web"\ncommand = {json.dumps([sys.executable, "tools/source.py"])}\n',
    )
    root = _project(root)
    result = _evidence(root, temporary, "CAP-B-y#only")
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[:4] == [
        "[RULE_EVIDENCE: CAP-B-y#only counted=1 excluded=0 conditional=0 status=linked marker=-]",
        "[EVIDENCE_TEST: web/a.test.ts::a rule=CAP-B-y#only counted=yes reason=- conditional=no source=web]",
        "[EVIDENCE_AREA: beta rules=1 linked=1 unlinked=0 planned=0 partial=0]",
        f"[EVIDENCE_SUMMARY: rules=1 covered=1 uncovered=0 linked=1 unlinked=0 planned=0 partial=0 uncollected=0 collected=6 head={_head(root)}]",
    ]
    assert list(temporary.iterdir()) == []
