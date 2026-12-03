"""Real pytest and ``devkit docs evidence`` runs against fixture projects (``SPEC-contract-test-marker`` AC-06, AC-07,
AC-10 and AC-13). Fixture rule IDs: CAP-A-x#first, CAP-A-x#second, CAP-B-y#only."""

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


def _evidence(root: Path, temporary: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "devkit_dist", "docs", "evidence", *args, "-w", str(root)],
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
        "[RULE_EVIDENCE: CAP-A-x#first counted=1 excluded=1 conditional=0]",
        "[RULE_EVIDENCE: CAP-A-x#second counted=0 excluded=0 conditional=0]",
        "[RULE_EVIDENCE: CAP-B-y#only counted=0 excluded=0 conditional=0]",
        f"[EVIDENCE_SUMMARY: rules=3 covered=1 uncovered=2 collected=2 head={_head(root)}]",
        "[PAGE: total=3 offset=0 limit=20 count=3 next=-]",
    ]
    assert list(temporary.iterdir()) == []


def test_a_named_rule_in_json_lists_its_real_node_ids(tmp_path: Path, temporary: Path) -> None:
    root = _project(tmp_path / "project")
    result = _evidence(root, temporary, "CAP-A-x#first", "--format", "json")
    assert result.returncode == 0, result.stderr
    rules = json.loads(result.stdout)["rules"]
    assert [test["node"] for test in rules[0]["tests"]] == ["tests/test_a.py::test_one", "tests/test_a.py::test_two"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-report")
def test_an_empty_test_tree_reports_nothing_collected(tmp_path: Path, temporary: Path) -> None:
    root = _project(tmp_path / "project", tests="")
    result = _evidence(root, temporary, "--uncovered", "--limit", "0")
    assert result.returncode == 0, result.stderr
    assert f"[EVIDENCE_SUMMARY: rules=3 covered=0 uncovered=3 collected=0 head={_head(root)}]" in result.stdout


@pytest.mark.contract("CAP-DOCS-contract-evidence#evidence-report")
def test_a_collection_error_is_evidence_collection_failed(tmp_path: Path, temporary: Path) -> None:
    root = _project(
        tmp_path / "project", tests='@__import__("pytest").mark.contract("CAP-A-x#none")\ndef test_a():\n    pass\n'
    )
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


@pytest.mark.contract("CAP-DOCS-contract-evidence#validation-at-collection")
def test_under_xdist_the_invalid_module_does_not_run(tmp_path: Path, temporary: Path) -> None:
    root = write_project(tmp_path / "project")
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
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-n", "2", "-p", "no:cacheprovider", "--strict-markers", "tests"],
        cwd=root,
        capture_output=True,
        text=True,
        env=_environment(temporary),
        check=False,
    )
    assert result.returncode != 0
    assert "DOCS_RULE_UNRESOLVED" in result.stdout
    assert not ran.exists()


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
