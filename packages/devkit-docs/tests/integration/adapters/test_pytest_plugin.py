"""The ``devkit-contract`` pytest plugin, run in-process by ``pytester`` (``SPEC-contract-test-marker`` AC-01 to AC-05,
AC-07 and AC-08). Fixture rule IDs: CAP-A-x#first, CAP-A-x#second (alias CAP-A-old), CAP-B-y#only."""

from __future__ import annotations

import ast
import json
import subprocess
from pathlib import Path

import pytest
from docs_support.contract import write_file, write_project

from devkit_docs.adapters import pytest_plugin
from devkit_docs.features.documents import DocumentIndex

pytest_plugins = ["pytester"]

OPT_OUT = "-p no:devkit-contract"

MARKER_FORMS = """\
    import pytest

    pytestmark = pytest.mark.contract("CAP-B-y#only")


    @pytest.mark.contract("CAP-A-x#first")
    def test_decorated():
        pass


    @pytest.mark.contract("CAP-A-x#first")
    class TestClass:
        def test_method(self):
            pass


    @pytest.mark.parametrize("value", [pytest.param(1, marks=pytest.mark.contract("CAP-A-x#second")), 2])
    def test_param(value):
        pass


    @pytest.mark.contract("CAP-A-old#second")
    def test_alias():
        pass
"""


def _run(pytester: pytest.Pytester, *args: str) -> pytest.RunResult:
    return pytester.runpytest_inprocess("--strict-markers", "-p", "no:cacheprovider", *args)


def _git_init(root: Path) -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True)


@pytest.fixture
def project(pytester: pytest.Pytester) -> Path:
    return write_project(pytester.path)


@pytest.mark.contract("CAP-DOCS-contract-evidence#plugin", "CAP-DOCS-contract-evidence#activation")
def test_the_plugin_is_registered_with_its_option_and_marker(pytester: pytest.Pytester) -> None:
    config = pytester.parseconfigure()
    assert config.pluginmanager.get_plugin("devkit-contract") is pytest_plugin
    assert config.getoption("contract_index") is None
    assert any(line.startswith("contract(") for line in config.getini("markers"))


def test_the_plugin_module_imports_only_pytest_at_load() -> None:
    tree = ast.parse(Path(pytest_plugin.__file__).read_text(encoding="utf-8"))
    imported = {
        alias.name.split(".")[0] for node in tree.body if isinstance(node, ast.Import) for alias in node.names
    } | {node.module.split(".")[0] for node in tree.body if isinstance(node, ast.ImportFrom) and node.module}
    assert imported <= {"__future__", "pathlib", "pytest"}


@pytest.mark.contract("CAP-DOCS-contract-evidence#marker-form")
def test_every_marker_form_collects_and_runs(pytester: pytest.Pytester, project: Path) -> None:
    write_file(project, "tests/test_forms.py", MARKER_FORMS)
    result = _run(pytester, "tests")
    assert result.ret == 0
    result.assert_outcomes(passed=5)


@pytest.mark.parametrize(
    ("marker", "argument"),
    [
        ("contract()", "argument=-"),
        ('contract("CAP-A-x")', "argument=CAP-A-x"),
        ('contract(rule="CAP-A-x#first")', "argument=rule='CAP-A-x#first'"),
        ("contract(3)", "argument=3"),
        ('contract("ADR-a#first")', "argument=ADR-a#first"),
    ],
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#validation-at-collection", "CAP-DOCS-contract-evidence#opt-out")
def test_a_malformed_marker_fails_collection_and_runs_nothing(
    pytester: pytest.Pytester, project: Path, marker: str, argument: str
) -> None:
    write_file(project, "tests/test_bad.py", f"import pytest\n\n@pytest.mark.{marker}\ndef test_bad():\n    pass\n")
    write_file(project, "tests/test_good.py", "def test_good():\n    pass\n")
    result = _run(pytester, "tests")
    assert result.ret != 0
    result.assert_outcomes(errors=1)
    output = result.stdout.str()
    assert "ERROR collecting tests/test_bad.py" in output
    assert "CONTRACT_MARKER_INVALID tests/test_bad.py::test_bad" in output
    assert argument in output
    assert OPT_OUT in output


@pytest.mark.parametrize(
    ("argument", "code"),
    [
        ("CAP-A-none#first", "DOCS_ID_UNRESOLVED"),
        ("CAP-A-x#none", "DOCS_RULE_UNRESOLVED"),
        ("CAP-A-x#Bad_Slug", "DOCS_RULE_UNRESOLVED"),
    ],
)
@pytest.mark.contract("CAP-DOCS-contract-evidence#validation-at-collection", "CAP-DOCS-contract-evidence#opt-out")
def test_an_unresolved_marker_fails_collection_with_the_resolution_code(
    pytester: pytest.Pytester, project: Path, argument: str, code: str
) -> None:
    write_file(
        project,
        "tests/test_bad.py",
        f'import pytest\n\n@pytest.mark.contract("{argument}")\ndef test_bad():\n    pass\n',
    )
    result = _run(pytester, "tests")
    assert result.ret != 0
    result.assert_outcomes(errors=1)
    output = result.stdout.str()
    assert f"{code} tests/test_bad.py::test_bad argument={argument}" in output
    assert OPT_OUT in output


def test_a_git_work_tree_without_devkit_documents_resolves_nothing(pytester: pytest.Pytester) -> None:
    _git_init(pytester.path)
    write_file(
        pytester.path,
        "tests/test_a.py",
        '@__import__("pytest").mark.contract("CAP-A-x#first")\ndef test_a():\n    pass\n',
    )
    result = _run(pytester, "tests")
    assert result.ret != 0
    assert "DOCS_ID_UNRESOLVED tests/test_a.py::test_a" in result.stdout.str()


@pytest.mark.contract("CAP-DOCS-contract-evidence#validation-at-collection")
def test_a_failing_project_lookup_is_the_marked_modules_collection_error(pytester: pytest.Pytester) -> None:
    _git_init(pytester.path)
    write_project(pytester.path / "sub")
    write_file(
        pytester.path,
        "sub/tests/test_a.py",
        '@__import__("pytest").mark.contract("CAP-A-x#first")\ndef test_a():\n    pass\n',
    )
    write_file(pytester.path, "sub/tests/test_plain.py", "def test_plain():\n    pass\n")
    result = _run(pytester, "--rootdir", "sub", "sub/tests")
    assert result.ret != 0
    result.assert_outcomes(errors=1)
    assert "DEVKIT_ROOT_NESTED tests/test_a.py::test_a" in result.stdout.str()


@pytest.mark.contract("CAP-DOCS-contract-evidence#activation")
def test_a_suite_without_markers_loads_no_project(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("the plugin loaded a project")

    monkeypatch.setattr(DocumentIndex, "load", refuse)
    monkeypatch.setattr("devkit_docs.features.evidence.usecases.validate.find_project_root", refuse)
    write_file(pytester.path, "tests/test_plain.py", "def test_plain():\n    pass\n")
    result = _run(pytester, "tests")
    assert result.ret == 0
    result.assert_outcomes(passed=1)


@pytest.mark.contract("CAP-DOCS-contract-evidence#opt-out")
def test_the_opt_out_keeps_a_projects_own_marker(pytester: pytest.Pytester) -> None:
    write_file(
        pytester.path,
        "pyproject.toml",
        """\
        [tool.pytest.ini_options]
        addopts = ["--strict-markers", "-p", "no:devkit-contract"]
        markers = ["contract(name): the project's own marker"]
        """,
    )
    write_file(
        pytester.path,
        "tests/test_own.py",
        '@__import__("pytest").mark.contract("anything")\ndef test_own():\n    pass\n',
    )
    result = pytester.runpytest_inprocess("-W", "error", "-p", "no:cacheprovider", "tests")
    assert result.ret == 0
    result.assert_outcomes(passed=1)
    assert "warning" not in result.stdout.str().lower()


INDEX_FORMS = """\
    import pytest


    @pytest.mark.contract("CAP-A-x#first")
    def test_plain():
        pass


    @pytest.mark.skip(reason="never")
    @pytest.mark.contract("CAP-A-x#first")
    def test_skip():
        pass


    @pytest.mark.xfail(reason="not yet")
    @pytest.mark.contract("CAP-A-x#first")
    def test_xfail():
        pass


    @pytest.mark.xfail(True, reason="sometimes")
    @pytest.mark.contract("CAP-A-x#first")
    def test_xfail_conditional():
        pass


    @pytest.mark.skipif(True, reason="here")
    @pytest.mark.contract("CAP-A-x#first")
    def test_skipif_bool():
        pass


    @pytest.mark.skipif("sys.platform == 'x'")
    @pytest.mark.contract("CAP-A-x#first")
    def test_skipif_string():
        pass


    def test_unmarked():
        pass
"""


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#marker-form",
    "CAP-DOCS-contract-evidence#canonical-ids",
    "CAP-DOCS-contract-evidence#collected-index",
    "CAP-DOCS-contract-evidence#counted-tests",
)
def test_the_collected_index_lists_every_form_with_its_counting(pytester: pytest.Pytester, project: Path) -> None:
    write_file(project, "tests/test_forms.py", MARKER_FORMS)
    write_file(project, "tests/test_index.py", INDEX_FORMS)
    index = project / "index.json"
    result = _run(pytester, "--collect-only", "-q", f"--contract-index={index}", "tests")
    assert result.ret == 0
    data = json.loads(index.read_text(encoding="utf-8"))
    assert data["version"] == 1
    assert data["collected"] == 12
    tests = {rule: {test["node"]: test for test in found} for rule, found in data["rules"].items()}
    assert set(tests) == {"CAP-A-x#first", "CAP-A-x#second", "CAP-B-y#only"}
    assert set(tests["CAP-A-x#second"]) == {"tests/test_forms.py::test_param[1]", "tests/test_forms.py::test_alias"}
    assert len(tests["CAP-B-y#only"]) == 5
    first = tests["CAP-A-x#first"]
    assert first["tests/test_forms.py::TestClass::test_method"]["counted"] is True
    expected = {
        "test_plain": (True, None, False),
        "test_skip": (False, "skip", False),
        "test_xfail": (False, "xfail", False),
        "test_xfail_conditional": (True, None, True),
        "test_skipif_bool": (True, None, True),
        "test_skipif_string": (True, None, True),
    }
    for name, (counted, reason, conditional) in expected.items():
        entry = first[f"tests/test_index.py::{name}"]
        assert (entry["counted"], entry["reason"], entry["conditional"]) == (counted, reason, conditional)
    assert "tests/test_index.py::test_unmarked" not in first


@pytest.mark.contract("CAP-DOCS-contract-evidence#index-needs-collect-only")
def test_the_index_option_requires_collect_only(pytester: pytest.Pytester, project: Path) -> None:
    write_file(project, "tests/test_a.py", "def test_a():\n    pass\n")
    index = project / "index.json"
    result = _run(pytester, f"--contract-index={index}", "tests")
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert "--contract-index requires --collect-only" in result.stderr.str()
    assert not index.exists()
