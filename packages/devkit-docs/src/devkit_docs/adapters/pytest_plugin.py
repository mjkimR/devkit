"""The ``devkit-contract`` pytest plugin: validates ``contract`` markers at collection and writes the collected index.

``devkit-docs`` registers this module under pytest's ``pytest11`` entry-point group as ``devkit-contract``, so every
pytest run of an environment that installs ``devkit-docs`` loads it, consumer projects included, with no
configuration (``ADR-contract-marker-plugin``). ``-p no:devkit-contract`` (or turning plugin autoloading off) is the
only way to turn it off. It is the pytest transport of ``devkit_docs.features.evidence`` (``CAP-DOCS-contract-evidence``):

- ``pytest_configure`` registers the ``contract`` marker and refuses ``--contract-index`` without ``--collect-only``;
- ``pytest_collection_modifyitems`` validates the ``contract`` marks of the collected items. Only when some item
  carries one does it import the evidence feature and load the project and its document index, so a suite without
  markers is unaffected, even outside a devkit project or a Git work tree. By default an invalid or unresolved
  argument is one ``ContractMarkerWarning`` on its item and only its link is dropped; a failing project lookup is one
  warning per collecting process (``ADR-warning-contract-validation``). A warning the project's filters escalate,
  every problem under ``--contract-strict`` or ``contract_strict``, and a failing project lookup with
  ``--contract-index`` become one failed collect report per module naming the code, the node ID and the argument,
  and the module's items are removed. With ``--contract-index`` and strict validation off no warning is issued: the
  invalid arguments go into the index instead;
- ``pytest_collection_finish`` writes the index of the completed collection to ``--contract-index PATH``.

At load the module imports nothing beyond pytest; per-run state lives in ``config.stash``.
"""

from __future__ import annotations

from pathlib import Path

import pytest

MARKER = "contract"
MARKER_LINE = "contract(*rule_ids): capability rules this test verifies (devkit-contract plugin)"
STRICT_INI = "contract_strict"
OPT_OUT_HINT = (
    "If `contract` is this project's own marker, turn this plugin off with `-p no:devkit-contract` in the pytest "
    "addopts and declare the marker in the project's own `markers`."
)
_RULES = pytest.StashKey[dict[str, tuple[str, ...]]]()
_INVALID = pytest.StashKey[list[object]]()


class ContractMarkerWarning(pytest.PytestWarning):
    """An invalid or unresolved ``contract`` marker argument whose link was dropped, or a failing project lookup that
    left every marker unvalidated (``CAP-DOCS-contract-evidence`` section 3.1)."""


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("devkit-contract", "contract evidence (devkit-docs)")
    group.addoption(
        "--contract-index",
        dest="contract_index",
        metavar="PATH",
        default=None,
        help="With --collect-only, write the collected contract markers per rule ID as JSON to PATH",
    )
    group.addoption(
        "--contract-strict",
        dest="contract_strict",
        action="store_true",
        default=False,
        help="Fail collection on an invalid or unresolved contract marker instead of warning",
    )
    parser.addini(
        STRICT_INI,
        "Fail collection on an invalid or unresolved contract marker instead of warning (devkit-contract)",
        type="bool",
        default=False,
    )


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", MARKER_LINE)
    if config.getoption("contract_index") is not None and not config.getoption("collectonly"):
        raise pytest.UsageError("--contract-index requires --collect-only")


def _module_id(item: pytest.Item) -> str:
    module = item.getparent(pytest.Module)
    return module.nodeid if module is not None else item.nodeid


def _strict(config: pytest.Config) -> bool:
    return bool(config.getoption("contract_strict")) or bool(config.getini(STRICT_INI))


def _with_fix(line: str, fix: str | None) -> str:
    return f"{line}\n    fix: {fix}" if fix else line


def _warn(item: pytest.Item, line: str) -> bool:
    """Issue ``line`` as a ``ContractMarkerWarning`` on ``item``; ``False`` when a warning filter escalated it."""
    try:
        item.warn(ContractMarkerWarning(f"{line}\n{OPT_OUT_HINT}"))
    except ContractMarkerWarning:
        return False
    return True


def _fail_modules(config: pytest.Config, items: list[pytest.Item], failed: dict[str, list[str]]) -> None:
    """One failed collect report per module of ``failed`` with its lines, and the module's items removed."""
    for module, lines in failed.items():
        text = "\n".join([f"devkit-contract: invalid contract markers in {module}", *lines, OPT_OUT_HINT])
        report = pytest.CollectReport(module, "failed", text, [])
        config.hook.pytest_collectreport(report=report)
    if failed:
        items[:] = [item for item in items if _module_id(item) not in failed]


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(session: pytest.Session, config: pytest.Config, items: list[pytest.Item]) -> None:
    config.stash[_INVALID] = []
    marked = [(item, marks) for item in items if (marks := list(item.iter_markers(MARKER)))]
    if not marked:
        config.stash[_RULES] = {}
        return
    from devkit_docs.features.evidence.models.evidence import InvalidLink, MarkUse
    from devkit_docs.features.evidence.usecases.validate import ValidateContractMarkersUseCase

    validation = ValidateContractMarkersUseCase().execute(
        config.rootpath,
        [
            (item.nodeid, [MarkUse(mark.name, tuple(mark.args), dict(mark.kwargs)) for mark in marks])
            for item, marks in marked
        ],
    )
    config.stash[_RULES] = validation.rules
    if not validation.problems:
        return
    indexing = config.getoption("contract_index") is not None
    strict = _strict(config) or (indexing and validation.lookup is not None)
    if indexing and not strict:
        invalid: list[object] = [
            InvalidLink(problem.node, problem.argument, problem.error.code, problem.error.message)
            for problem in validation.problems
        ]
        config.stash[_INVALID] = invalid
        return
    modules = {item.nodeid: _module_id(item) for item, _ in marked}
    failed: dict[str, list[str]] = {}
    lookup = validation.lookup
    if lookup is not None and not strict:
        line = _with_fix(
            f"{lookup.code} {config.rootpath}: contract markers were not validated: {lookup.message}", lookup.fix
        )
        if not _warn(marked[0][0], line):
            failed = {module: [line] for module in modules.values()}
        _fail_modules(config, items, failed)
        return
    nodes = {item.nodeid: item for item, _ in marked}
    for problem in validation.problems:
        error = problem.error
        line = _with_fix(f"{error.code} {problem.node} argument={problem.argument}: {error.message}", error.fix)
        if not strict and _warn(nodes[problem.node], line):
            continue
        lines = failed.setdefault(modules[problem.node], [])
        if line not in lines:
            lines.append(line)
    _fail_modules(config, items, failed)


def pytest_collection_finish(session: pytest.Session) -> None:
    path = session.config.getoption("contract_index")
    if path is None:
        return
    from devkit_docs.features.evidence.models.evidence import InvalidLink, MarkUse
    from devkit_docs.features.evidence.usecases.index import WriteEvidenceIndexUseCase

    rules = session.config.stash.get(_RULES, {})
    tests = [
        (item.nodeid, [MarkUse(mark.name, tuple(mark.args), dict(mark.kwargs)) for mark in item.iter_markers()])
        for item in session.items
        if item.nodeid in rules
    ]
    invalid = [item for item in session.config.stash.get(_INVALID, []) if isinstance(item, InvalidLink)]
    WriteEvidenceIndexUseCase().execute(Path(path), len(session.items), tests, rules, invalid)
