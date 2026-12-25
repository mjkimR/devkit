"""``devkit docs list --active-work``; the default browse commands call no provider (``SPEC-active-work-cli-overlay``
AC-06)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install, item, returning
from docs_support.types import Write

X = "docs/behavior/capabilities/a/CAP-A-x.md"
OLD = "docs/behavior/capabilities/a/CAP-A-old.md"


def _doc(identifier: str, status: str = "active") -> str:
    return f"---\nid: {identifier}\ntitle: T\nsummary: S.\nstatus: {status}\n---\n# [{identifier}] T\n"


@pytest.fixture
def project(workspace: Path, write: Write) -> Path:
    write(X, _doc("CAP-A-x"))
    write("docs/behavior/capabilities/a/CAP-A-y.md", _doc("CAP-A-y"))
    write("docs/behavior/capabilities/a/CAP-A-z.md", _doc("CAP-A-z"))
    write(OLD, _doc("CAP-A-w", "retired"))
    return workspace


def _docs(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(project)])


@pytest.mark.contract("CAP-DOCS-document-lookup#list-opt-in", "CAP-DOCS-document-lookup#active-work-is-read-only")
def test_list_keeps_documents_under_change_and_adds_their_work(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = install(
        monkeypatch,
        spec=returning(
            item("SPEC-b", "spec", "in-progress", "dev-b", (X, "reconcile")),
            item(
                "PROP-c",
                "proposal",
                "accepted",
                None,
                (X, "targets"),
                ("docs/behavior/capabilities/a/CAP-A-z.md", "owns"),
            ),
            item("SPEC-o", "spec", "planned", None, (OLD, "targets")),
        ),
    )
    text = _docs(project, "list", "capability", "--active-work", "-n", "1")
    assert text.exit_code == 0, text.output
    lines = text.stdout.splitlines()
    assert lines[0] == f"[DOCUMENT: CAP-A-x kind=capability status=active path={X} active_work=PROP-c,SPEC-b title=T]"
    assert lines[1] == "[PAGE: total=2 offset=0 limit=1 count=1 next=1 hidden=1]"
    assert "--active-work" in lines[2] and lines[2].startswith("[NEXT_CMD:")
    assert lines[3].startswith("[HISTORY_CMD:") and "--active-work" in lines[3]
    data = json.loads(_docs(project, "list", "capability", "--active-work", "--format", "json").stdout)
    assert [record["id"] for record in data["documents"]] == ["CAP-A-x", "CAP-A-z"]
    assert data["documents"][0]["active_work"] == [
        {"id": "PROP-c", "kind": "proposal", "status": "accepted", "ref": None, "via": "targets"},
        {"id": "SPEC-b", "kind": "spec", "status": "in-progress", "ref": "dev-b", "via": "reconcile"},
    ]
    calls.clear()
    plain = _docs(project, "list", "--format", "json")
    assert plain.exit_code == 0 and all("active_work" not in record for record in json.loads(plain.stdout)["documents"])
    assert "active_work" not in _docs(project, "list").stdout
    for args in (("resolve", "CAP-A-x"), ("refs", "CAP-A-x")):
        assert _docs(project, *args).exit_code == 0
    assert _docs(project, "search", "capability", "--mode", "lexical").exit_code == 0
    assert calls == []
