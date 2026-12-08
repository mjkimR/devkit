"""Fixture evidence sources for ``devkit docs evidence`` and ``devkit docs show`` tests.

The pytest collection is a recorded ``CollectionRun`` answering ``PYTEST_INDEX``; each source is a real subprocess: the
Python script ``SOURCE`` in the fixture project, which records each run in ``seen.json`` (``runs.jsonl`` keeps every
run) and writes the index its mode names. Rule IDs are the fixture IDs of ``docs_support.contract``.
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli

from devkit_docs.features.evidence.models.evidence import EvidenceIndex
from devkit_docs.features.evidence.repositories.collection import CollectionRun
from devkit_docs.features.evidence.usecases import collect as collect_module
from docs_support.contract import write_file, write_project

PYTEST_INDEX_TESTS = {
    "CAP-A-x#first": [{"node": "tests/test_a.py::test_one", "counted": True, "reason": None, "conditional": False}]
}

SOURCE = """\
import json, os, pathlib, sys

mode = sys.argv[1]
name = sys.argv[2] if len(sys.argv) > 2 else "web"
index = os.environ["DEVKIT_CONTRACT_INDEX"]
root = pathlib.Path(os.environ["DEVKIT_WORKSPACE_ROOT"])
seen = {"name": name, "index": index, "root": str(root), "cwd": os.getcwd()}
(root / "seen.json").write_text(json.dumps(seen))
with (root / "runs.jsonl").open("a") as runs:
    runs.write(json.dumps(seen) + "\\n")
print("line of output")
tests = [
    {"node": "web/b.test.ts::b", "counted": True, "reason": None, "conditional": False},
    {"node": "web/a.test.ts::a", "counted": False, "reason": "skip", "conditional": False},
]
rules = {
    "ok": {"CAP-A-x#first": tests},
    "alias": {"CAP-A-old#first": tests[:1], "CAP-A-x#first": tests[:1]},
    "invalid": {"CAP-A-x": tests[:1], "CAP-A-x#nope": tests[1:], "CAP-Q-none#x": tests, "CAP-A-x#second": tests[:1]},
    "both": {"CAP-A-x#second": tests[:1], "CAP-B-y#only": tests[1:]},
    "listed": {"CAP-A-x#second": tests[:1]},
}
if mode == "fail":
    print("vitest missing", file=sys.stderr)
    sys.exit(3)
if mode == "silent":
    sys.exit(0)
if mode == "malformed":
    pathlib.Path(index).write_text('{"version": 1, "collected": -1, "rules": {}}')
    sys.exit(0)
if mode == "unavailable":
    pathlib.Path(index).write_text(json.dumps({"version": 1, "collected": 2, "rules": rules["ok"]}))
    print("error: node is not on PATH; run `just viewer install`", file=sys.stderr)
    sys.exit(69)
written = {"version": 1, "collected": 5, "rules": rules[mode]}
if mode == "listed":
    written["invalid"] = [{"node": "web/c.test.ts::c", "argument": "CAP-A-x#gone", "code": "DOCS_RULE_UNRESOLVED",
                           "message": "no rule gone"}]
pathlib.Path(index).write_text(json.dumps(written))
"""


def record_runs(
    monkeypatch: pytest.MonkeyPatch, index: EvidenceIndex | None = None, *, output: str = "3 tests collected"
) -> list[Path]:
    """Replace the pytest collection subprocess: record each run's workspace root and answer with ``index`` (by
    default ``PYTEST_INDEX_TESTS`` with 3 tests collected) and ``output``; return the recorded roots in run order."""
    if index is None:
        text = json.dumps({"version": 1, "collected": 3, "rules": PYTEST_INDEX_TESTS, "invalid": []})
    else:
        text = json.dumps(index.to_dict())
    seen: list[Path] = []

    def run(root: Path, python: str) -> CollectionRun:
        seen.append(root)
        return CollectionRun(0, output, text)

    monkeypatch.setattr(collect_module, "run_collection", run)
    return seen


def source_project(tmp_path: Path, *entries: str) -> Path:
    """A fixture project with the ``SOURCE`` script and ``entries`` as its ``.devkit/config.toml``."""
    project = write_project(tmp_path / "project")
    write_file(project, "tools/source.py", SOURCE)
    write_file(project, ".devkit/config.toml", "\n".join(textwrap.dedent(entry) for entry in entries))
    return project


def source_entry(mode: str, *, name: str = "web", extra: str = "") -> str:
    """A ``[[tool.docs.evidence.sources]]`` entry running ``SOURCE`` in ``mode`` from the workspace root."""
    command = json.dumps([sys.executable, str(Path("tools/source.py")), mode, name])
    return f'[[tool.docs.evidence.sources]]\nname = "{name}"\ncommand = {command}\n{extra}\n'


def source_runs(project: Path) -> list[str]:
    """The names of the sources that ran in ``project``, in run order."""
    path = project / "runs.jsonl"
    if not path.is_file():
        return []
    return [json.loads(line)["name"] for line in path.read_text().splitlines()]


def docs(project: Path, *args: str) -> Result:
    """``devkit docs <args> -w <project>``."""
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(project)])
