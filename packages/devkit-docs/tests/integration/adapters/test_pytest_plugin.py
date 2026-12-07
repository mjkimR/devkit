"""The ``devkit-contract`` pytest plugin, run in-process by ``pytester`` (``SPEC-contract-test-marker`` AC-01 to AC-05,
AC-07 and AC-08; ``SPEC-opt-in-contract-evidence`` AC-06 to AC-10). Fixture rule IDs: CAP-A-x#first, CAP-A-x#second
(alias CAP-A-old), CAP-B-y#only."""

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
    assert config.getoption("contract_strict") is False
    assert config.getini("contract_strict") is False
    assert issubclass(pytest_plugin.ContractMarkerWarning, pytest.PytestWarning)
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


MALFORMED = [
    ("contract()", "argument=-"),
    ('contract("CAP-A-x")', "argument=CAP-A-x"),
    ('contract(rule="CAP-A-x#first")', "argument=rule='CAP-A-x#first'"),
    ("contract(3)", "argument=3"),
    ('contract("ADR-a#first")', "argument=ADR-a#first"),
]
UNRESOLVED = [
    ("CAP-A-none#first", "DOCS_ID_UNRESOLVED"),
    ("CAP-A-x#none", "DOCS_RULE_UNRESOLVED"),
    ("CAP-A-x#Bad_Slug", "DOCS_RULE_UNRESOLVED"),
]
MIXED = """\
    import pytest


    @pytest.mark.contract("CAP-A-x#first", "CAP-A-x#nope")
    def test_mixed():
        pass


    @pytest.mark.contract(1)
    def test_number():
        pass
"""


def _bad_module(project: Path, marker: str) -> None:
    write_file(project, "tests/test_bad.py", f"import pytest\n\n@pytest.mark.{marker}\ndef test_bad():\n    pass\n")
    write_file(project, "tests/test_good.py", "def test_good():\n    pass\n")


@pytest.mark.parametrize(("marker", "argument"), MALFORMED)
@pytest.mark.contract("CAP-DOCS-contract-evidence#validation-at-collection", "CAP-DOCS-contract-evidence#opt-out")
def test_a_malformed_marker_warns_and_the_test_runs(
    pytester: pytest.Pytester, project: Path, marker: str, argument: str
) -> None:
    _bad_module(project, marker)
    result = _run(pytester, "tests")
    assert result.ret == 0
    result.assert_outcomes(passed=2, warnings=1)
    output = result.stdout.str()
    assert "ContractMarkerWarning" in output
    assert "CONTRACT_MARKER_INVALID tests/test_bad.py::test_bad" in output
    assert argument in output
    assert OPT_OUT in output


@pytest.mark.parametrize(("argument", "code"), UNRESOLVED)
@pytest.mark.contract("CAP-DOCS-contract-evidence#validation-at-collection", "CAP-DOCS-contract-evidence#opt-out")
def test_an_unresolved_marker_warns_with_the_resolution_code(
    pytester: pytest.Pytester, project: Path, argument: str, code: str
) -> None:
    _bad_module(project, f'contract("{argument}")')
    result = _run(pytester, "tests")
    assert result.ret == 0
    result.assert_outcomes(passed=2, warnings=1)
    output = result.stdout.str()
    assert f"{code} tests/test_bad.py::test_bad argument={argument}" in output
    assert OPT_OUT in output


@pytest.mark.contract("CAP-DOCS-contract-evidence#validation-at-collection")
def test_each_bad_argument_warns_once_and_drops_only_its_link(pytester: pytest.Pytester, project: Path) -> None:
    write_file(project, "tests/test_mixed.py", MIXED)
    result = _run(pytester, "tests")
    assert result.ret == 0
    result.assert_outcomes(passed=2, warnings=2)
    output = result.stdout.str()
    assert "DOCS_RULE_UNRESOLVED tests/test_mixed.py::test_mixed argument=CAP-A-x#nope" in output
    assert "CONTRACT_MARKER_INVALID tests/test_mixed.py::test_number argument=1" in output
    assert "fix: " in output


@pytest.mark.parametrize("escalation", [("-W", "error"), ("-W", "error::pytest.PytestWarning")])
@pytest.mark.contract("CAP-DOCS-contract-evidence#escalated-warning")
def test_an_escalated_warning_is_the_modules_collection_error(
    pytester: pytest.Pytester, project: Path, escalation: tuple[str, str]
) -> None:
    write_file(project, "tests/test_mixed.py", MIXED)
    write_file(project, "tests/test_good.py", "def test_good():\n    pass\n")
    result = _run(pytester, *escalation, "tests")
    assert result.ret == pytest.ExitCode.INTERRUPTED
    result.assert_outcomes(errors=1)
    output = result.stdout.str()
    assert "ERROR collecting tests/test_mixed.py" in output
    assert "devkit-contract: invalid contract markers in tests/test_mixed.py" in output
    assert "DOCS_RULE_UNRESOLVED tests/test_mixed.py::test_mixed argument=CAP-A-x#nope" in output
    assert "CONTRACT_MARKER_INVALID tests/test_mixed.py::test_number argument=1" in output
    assert "INTERNALERROR" not in output


@pytest.mark.contract("CAP-DOCS-contract-evidence#escalated-warning")
def test_an_ini_warning_filter_escalates_too(pytester: pytest.Pytester, project: Path) -> None:
    write_file(project, "pyproject.toml", '[tool.pytest.ini_options]\nfilterwarnings = ["error"]\n')
    write_file(project, "tests/test_mixed.py", MIXED)
    result = _run(pytester, "tests")
    assert result.ret == pytest.ExitCode.INTERRUPTED
    result.assert_outcomes(errors=1)
    assert "INTERNALERROR" not in result.stdout.str()


@pytest.mark.parametrize(
    ("marker", "argument"), [MALFORMED[0], MALFORMED[3], ('contract("CAP-A-x#none")', "argument=CAP-A-x#none")]
)
@pytest.mark.parametrize("strict", ["option", "ini"])
@pytest.mark.contract("CAP-DOCS-contract-evidence#strict-validation", "CAP-DOCS-contract-evidence#opt-out")
def test_strict_validation_fails_collection_and_runs_nothing(
    pytester: pytest.Pytester, project: Path, marker: str, argument: str, strict: str
) -> None:
    _bad_module(project, marker)
    args = ["--contract-strict"] if strict == "option" else []
    if strict == "ini":
        write_file(project, "pyproject.toml", "[tool.pytest.ini_options]\ncontract_strict = true\n")
    result = _run(pytester, *args, "tests")
    assert result.ret != 0
    result.assert_outcomes(errors=1)
    output = result.stdout.str()
    assert "ERROR collecting tests/test_bad.py" in output
    assert "tests/test_bad.py::test_bad" in output
    assert argument in output
    assert OPT_OUT in output
    assert "ContractMarkerWarning" not in output


@pytest.mark.contract("CAP-DOCS-contract-evidence#validation-at-collection")
def test_a_git_work_tree_without_devkit_documents_resolves_nothing(pytester: pytest.Pytester) -> None:
    _git_init(pytester.path)
    write_file(
        pytester.path,
        "tests/test_a.py",
        '@__import__("pytest").mark.contract("CAP-A-x#first")\ndef test_a():\n    pass\n',
    )
    result = _run(pytester, "tests")
    assert result.ret == 0
    result.assert_outcomes(passed=1, warnings=1)
    assert "DOCS_ID_UNRESOLVED tests/test_a.py::test_a" in result.stdout.str()


def _nested_project(pytester: pytest.Pytester) -> None:
    _git_init(pytester.path)
    write_project(pytester.path / "sub")
    for name in ("test_a", "test_b"):
        write_file(
            pytester.path,
            f"sub/tests/{name}.py",
            f'@__import__("pytest").mark.contract("CAP-A-x#first")\ndef {name}():\n    pass\n',
        )
    write_file(pytester.path, "sub/tests/test_plain.py", "def test_plain():\n    pass\n")


@pytest.mark.contract("CAP-DOCS-contract-evidence#project-lookup-warning")
def test_a_failing_project_lookup_warns_once_and_every_test_runs(pytester: pytest.Pytester) -> None:
    _nested_project(pytester)
    result = _run(pytester, "--rootdir", "sub", "sub/tests")
    assert result.ret == 0
    result.assert_outcomes(passed=3, warnings=1)
    output = result.stdout.str()
    assert "DEVKIT_ROOT_NESTED" in output
    assert "contract markers were not validated" in output


@pytest.mark.contract(
    "CAP-DOCS-contract-evidence#project-lookup-warning", "CAP-DOCS-contract-evidence#escalated-warning"
)
def test_an_escalated_project_lookup_warning_fails_each_marked_module(pytester: pytest.Pytester) -> None:
    _nested_project(pytester)
    result = _run(pytester, "-W", "error", "--rootdir", "sub", "sub/tests")
    assert result.ret == pytest.ExitCode.INTERRUPTED
    result.assert_outcomes(errors=2)
    output = result.stdout.str()
    assert "ERROR collecting tests/test_a.py" in output
    assert "ERROR collecting tests/test_b.py" in output
    assert "DEVKIT_ROOT_NESTED" in output
    assert "INTERNALERROR" not in output


@pytest.mark.contract("CAP-DOCS-contract-evidence#strict-validation")
def test_a_failing_project_lookup_fails_strict_collection(pytester: pytest.Pytester) -> None:
    _nested_project(pytester)
    result = _run(pytester, "--contract-strict", "--rootdir", "sub", "sub/tests")
    assert result.ret != 0
    result.assert_outcomes(errors=2)
    assert "DEVKIT_ROOT_NESTED tests/test_a.py::test_a" in result.stdout.str()


@pytest.mark.contract("CAP-DOCS-contract-evidence#strict-validation")
def test_a_failing_project_lookup_fails_index_collection_whatever_the_strict_setting(pytester: pytest.Pytester) -> None:
    _nested_project(pytester)
    index = pytester.path / "index.json"
    result = _run(pytester, "--collect-only", "-q", f"--contract-index={index}", "--rootdir", "sub", "sub/tests")
    assert result.ret != 0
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
    assert data["invalid"] == []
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


@pytest.mark.contract("CAP-DOCS-contract-evidence#invalid-arguments-in-the-index")
def test_the_index_lists_invalid_arguments_and_issues_no_warning(pytester: pytest.Pytester, project: Path) -> None:
    write_file(project, "tests/test_mixed.py", MIXED)
    index = project / "index.json"
    result = _run(pytester, "-W", "error", "--collect-only", "-q", f"--contract-index={index}", "tests")
    assert result.ret == 0
    assert "ContractMarkerWarning" not in result.stdout.str()
    data = json.loads(index.read_text(encoding="utf-8"))
    assert data["version"] == 1
    assert data["collected"] == 2
    assert [test["node"] for test in data["rules"]["CAP-A-x#first"]] == ["tests/test_mixed.py::test_mixed"]
    assert [(item["node"], item["argument"], item["code"]) for item in data["invalid"]] == [
        ("tests/test_mixed.py::test_mixed", "CAP-A-x#nope", "DOCS_RULE_UNRESOLVED"),
        ("tests/test_mixed.py::test_number", "1", "CONTRACT_MARKER_INVALID"),
    ]
    assert all(item["message"] for item in data["invalid"])


@pytest.mark.contract("CAP-DOCS-contract-evidence#invalid-arguments-in-the-index")
def test_the_invalid_list_keeps_argument_order_within_one_test(pytester: pytest.Pytester, project: Path) -> None:
    write_file(
        project,
        "tests/test_order.py",
        'import pytest\n\n@pytest.mark.contract("CAP-A-x#nope", 1, "CAP-A-x#first")\ndef test_order():\n    pass\n',
    )
    index = project / "index.json"
    result = _run(pytester, "--collect-only", "-q", f"--contract-index={index}", "tests")
    assert result.ret == 0
    data = json.loads(index.read_text(encoding="utf-8"))
    assert [item["argument"] for item in data["invalid"]] == ["CAP-A-x#nope", "1"]
    assert [test["node"] for test in data["rules"]["CAP-A-x#first"]] == ["tests/test_order.py::test_order"]


@pytest.mark.contract("CAP-DOCS-contract-evidence#index-needs-collect-only")
def test_the_index_option_requires_collect_only(pytester: pytest.Pytester, project: Path) -> None:
    write_file(project, "tests/test_a.py", "def test_a():\n    pass\n")
    index = project / "index.json"
    result = _run(pytester, f"--contract-index={index}", "tests")
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert "--contract-index requires --collect-only" in result.stderr.str()
    assert not index.exists()
