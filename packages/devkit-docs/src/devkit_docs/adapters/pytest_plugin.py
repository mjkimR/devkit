"""The ``devkit-contract`` pytest plugin: validates ``contract`` markers at collection and writes the collected index.

``devkit-docs`` registers this module under pytest's ``pytest11`` entry-point group as ``devkit-contract``, so every
pytest run of an environment that installs ``devkit-docs`` loads it, consumer projects included, with no
configuration (``ADR-contract-marker-plugin``). ``-p no:devkit-contract`` (or turning plugin autoloading off) is the
only way to turn it off. It is the pytest transport of ``devkit_docs.features.evidence`` (``CAP-DOCS-contract-evidence``):

- ``pytest_configure`` registers the ``contract`` marker and refuses ``--contract-index`` without ``--collect-only``;
- ``pytest_collection_modifyitems`` validates the ``contract`` marks of the collected items. Only when some item
  carries one does it import the evidence feature and load the project and its document index, so a suite without
  markers is unaffected, even outside a devkit project or a Git work tree. Each module with an invalid or unresolved
  marker becomes one failed collect report naming the code, the node ID and the argument, and its items are removed;
  pytest then stops before running tests;
- ``pytest_collection_finish`` writes the index of the completed collection to ``--contract-index PATH``.

At load the module imports nothing beyond pytest; per-run state lives in ``config.stash``.
"""

from __future__ import annotations

from pathlib import Path

import pytest

MARKER = "contract"
MARKER_LINE = "contract(*rule_ids): capability rules this test verifies (devkit-contract plugin)"
OPT_OUT_HINT = (
    "If `contract` is this project's own marker, turn this plugin off with `-p no:devkit-contract` in the pytest "
    "addopts and declare the marker in the project's own `markers`."
)
_RULES = pytest.StashKey[dict[str, tuple[str, ...]]]()


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.getgroup("devkit-contract", "contract evidence (devkit-docs)").addoption(
        "--contract-index",
        dest="contract_index",
        metavar="PATH",
        default=None,
        help="With --collect-only, write the collected contract markers per rule ID as JSON to PATH",
    )


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", MARKER_LINE)
    if config.getoption("contract_index") is not None and not config.getoption("collectonly"):
        raise pytest.UsageError("--contract-index requires --collect-only")


def _module_id(item: pytest.Item) -> str:
    module = item.getparent(pytest.Module)
    return module.nodeid if module is not None else item.nodeid


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(session: pytest.Session, config: pytest.Config, items: list[pytest.Item]) -> None:
    marked = [(item, marks) for item in items if (marks := list(item.iter_markers(MARKER)))]
    if not marked:
        config.stash[_RULES] = {}
        return
    from devkit_docs.features.evidence.models.evidence import MarkUse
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
    modules = {item.nodeid: _module_id(item) for item, _ in marked}
    failed: dict[str, list[str]] = {}
    for problem in validation.problems:
        line = f"{problem.error.code} {problem.node} argument={problem.argument}: {problem.error.message}"
        if problem.error.fix:
            line += f"\n    fix: {problem.error.fix}"
        lines = failed.setdefault(modules[problem.node], [])
        if line not in lines:
            lines.append(line)
    for module, lines in failed.items():
        text = "\n".join([f"devkit-contract: invalid contract markers in {module}", *lines, OPT_OUT_HINT])
        report = pytest.CollectReport(module, "failed", text, [])
        config.hook.pytest_collectreport(report=report)
    items[:] = [item for item in items if _module_id(item) not in failed]


def pytest_collection_finish(session: pytest.Session) -> None:
    path = session.config.getoption("contract_index")
    if path is None:
        return
    from devkit_docs.features.evidence.models.evidence import MarkUse
    from devkit_docs.features.evidence.usecases.index import WriteEvidenceIndexUseCase

    rules = session.config.stash.get(_RULES, {})
    tests = [
        (item.nodeid, [MarkUse(mark.name, tuple(mark.args), dict(mark.kwargs)) for mark in item.iter_markers()])
        for item in session.items
        if item.nodeid in rules
    ]
    WriteEvidenceIndexUseCase().execute(Path(path), len(session.items), tests, rules)
