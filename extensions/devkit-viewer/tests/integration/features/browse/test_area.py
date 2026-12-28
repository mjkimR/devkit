"""The area endpoints (``CAP-VIEW-repository-viewer`` section 4.6, ``SPEC-viewer-area-status-view`` AC-02 to AC-08).

Tests needing the optional extra ``devkit-viewer[docs]`` skip without ``devkit_docs``; the missing-name and
failed-import tests run either way.
"""

from __future__ import annotations

import http.client
import json
import os
import subprocess
import sys
import threading
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

import pytest
from viewer_fixtures import MakeRepo

from devkit_viewer.features.browse.http.server import ViewerServer
from devkit_viewer.features.browse.models.repository import Repository

AREA_MODULE = "devkit_docs.features.evidence.usecases.area"
TRANSIENT = ".devkit/transient"
MEMO = f"{TRANSIENT}/docs/document-index.json"
CONFIG = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'


def _doc(document_id: str, status: str = "active", header: str = "", body: str = "") -> str:
    return f"---\nid: {document_id}\ntitle: T\nsummary: S.\nstatus: {status}\n{header}---\n# [{document_id}] T\n{body}"


FILES = {
    ".devkit/config.toml": CONFIG,
    "docs/behavior/capabilities/a/CAP-A-x.md": _doc(
        "CAP-A-x", header="area: a\nentrypoints: [src/x.py]\n", body="\n## 3. Rules\n\n1. **First**: the first rule.\n"
    ),
    "docs/behavior/usecases/a/UC-a-u.md": _doc("UC-a-u", header="area: a\n"),
    "docs/direction/decisions/ADR-d.md": _doc("ADR-d", "accepted", body="\nBuilds on `CAP-A-x`.\n"),
    "docs/reference/operations/OPS-o.md": _doc("OPS-o", body="\nRuns `CAP-A-x`.\n"),
    "docs/behavior/capabilities/beta/CAP-B-y.md": _doc("CAP-B-y", header="area: Beta\n"),
    "docs/behavior/capabilities/old/CAP-OLD-r.md": _doc("CAP-OLD-r", "retired", header="area: Old\n"),
    "docs/packages/pkg/behavior/capabilities/p/CAP-P-p.md": _doc("CAP-P-p", header="area: Pkg\n"),
}
AREAS = ["a", "Beta", "Old", "Pkg"]


@dataclass
class Response:
    status: int
    body: bytes

    def json(self) -> dict:
        return json.loads(self.body)


def request(server: ViewerServer, path: str) -> Response:
    connection = http.client.HTTPConnection("127.0.0.1", server.port, timeout=30)
    connection.request("GET", path)
    response = connection.getresponse()
    result = Response(response.status, response.read())
    connection.close()
    return result


@pytest.fixture
def root(make_repo: MakeRepo) -> Path:
    return make_repo("alpha", FILES, devkit=False)


@pytest.fixture
def server(root: Path) -> Iterator[ViewerServer]:
    viewer = ViewerServer([Repository("alpha", root)], 0)
    thread = threading.Thread(target=viewer.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    yield viewer
    viewer.shutdown()
    viewer.server_close()


@pytest.fixture
def docs() -> ModuleType:
    """The rollup module of the optional extra; the test skips without it."""
    pytest.importorskip("devkit_docs")
    import devkit_docs.features.evidence.usecases.area as area

    return area


@pytest.fixture
def fresh_parse(docs: ModuleType) -> Iterator[None]:
    """Each load starts like a new process: no in-process parse results."""
    from devkit_docs.features.documents.repositories import index

    index._parsed.clear()
    yield
    index._parsed.clear()


@pytest.fixture
def processes(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Every process start attempted while the test runs, refused and recorded."""
    started: list[str] = []

    def refuse(name: str):
        def start(*args: object, **_kwargs: object) -> object:
            started.append(f"{name}{args[:1]}")
            raise AssertionError(f"{name} started a process")

        return start

    monkeypatch.setattr(subprocess, "Popen", refuse("subprocess.Popen"))
    for name in ("posix_spawn", "posix_spawnp", "fork", "system", "execv", "execve"):
        if hasattr(os, name):
            monkeypatch.setattr(os, name, refuse(f"os.{name}"))
    return started


def _use_case_json(docs: ModuleType, root: Path, area: str) -> dict:
    """The area object the rollup use case returns for ``area`` over every namespace, as JSON."""
    rollup = docs.AreaRollupUseCase().execute(root, area, all_namespaces=True, read_only=True)
    return json.loads(json.dumps(rollup.to_dict()))


def _transient(root: Path) -> dict[str, bytes]:
    base = root / TRANSIENT
    return {path.relative_to(base).as_posix(): path.read_bytes() for path in base.rglob("*") if path.is_file()}


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-rollup-endpoint")
def test_area_answers_the_use_case_object_with_unrequested_layers_null(
    server: ViewerServer, root: Path, docs: ModuleType
) -> None:
    response = request(server, "/api/repos/alpha/area?name=a")
    assert response.status == 200
    data = response.json()
    assert data == _use_case_json(docs, root, "a")
    assert data["summary"]["caps"] == 1 and data["summary"]["adrs"] == 1 and data["summary"]["ops"] == 1
    assert data["blockers"] is None and data["summary"]["blockers"] is None
    for row in data["capabilities"]:
        assert row["linked"] is None and row["unlinked"] is None and row["active_work"] is None
    assert all(row["active_work"] is None for row in data["documents"])


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-list")
def test_areas_are_the_unknown_area_fix_list(server: ViewerServer, root: Path, docs: ModuleType) -> None:
    response = request(server, "/api/repos/alpha/areas")
    assert response.status == 200
    assert response.json() == {"areas": AREAS}
    from devkit_docs.base.errors import AreaUnknownError

    with pytest.raises(AreaUnknownError) as unknown:
        docs.AreaRollupUseCase().execute(root, "zz", all_namespaces=True, read_only=True)
    assert unknown.value.code == "DOCS_AREA_UNKNOWN"
    assert f"areas the selected documents carry: {', '.join(AREAS)}" in str(unknown.value.fix)


@pytest.mark.contract("CAP-VIEW-repository-viewer#default-layer-only")
def test_area_requests_start_no_process(server: ViewerServer, docs: ModuleType, processes: list[str]) -> None:
    assert request(server, "/api/repos/alpha/areas").status == 200
    assert request(server, "/api/repos/alpha/area?name=a").status == 200
    assert request(server, "/api/repos/alpha/area?name=pkg").json()["area"] == "Pkg"
    assert processes == []


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-reads-write-nothing")
def test_area_requests_never_create_the_memo(
    server: ViewerServer, root: Path, fresh_parse: None, processes: list[str]
) -> None:
    (root / TRANSIENT).mkdir()
    assert request(server, "/api/repos/alpha/areas").status == 200
    assert request(server, "/api/repos/alpha/area?name=a").status == 200
    assert _transient(root) == {}
    assert not (root / MEMO).exists()
    assert processes == []


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-reads-write-nothing")
def test_area_requests_leave_a_stale_memo_byte_identical(
    server: ViewerServer, root: Path, docs: ModuleType, fresh_parse: None
) -> None:
    (root / TRANSIENT).mkdir()
    docs.AreaListUseCase().execute(root, all_namespaces=True)
    before = _transient(root)
    assert "docs/document-index.json" in before
    (root / "docs/behavior/usecases/a/UC-a-u.md").write_text(_doc("UC-a-u", header="area: A2\n"), encoding="utf-8")
    from devkit_docs.features.documents.repositories import index

    index._parsed.clear()
    assert request(server, "/api/repos/alpha/areas").json() == {"areas": ["a", "A2", "Beta", "Old", "Pkg"]}
    assert request(server, "/api/repos/alpha/area?name=a2").json()["area"] == "A2"
    assert _transient(root) == before


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-name-required")
@pytest.mark.parametrize("query", ["", "?name=", "?name=%20%20", "?other=a"])
def test_area_without_a_name_is_invalid(server: ViewerServer, query: str) -> None:
    response = request(server, f"/api/repos/alpha/area{query}")
    assert response.status == 400
    assert response.json()["error"]["code"] == "VIEWER_AREA_INVALID"


@pytest.mark.contract("CAP-VIEW-repository-viewer#unknown-area")
def test_unknown_area_keeps_the_rollup_code_and_message(server: ViewerServer, docs: ModuleType) -> None:
    response = request(server, "/api/repos/alpha/area?name=nowhere")
    assert response.status == 404
    assert response.json() == {"error": {"code": "DOCS_AREA_UNKNOWN", "message": "no document has the area nowhere"}}


def _others_answer(server: ViewerServer) -> None:
    for path in ("info", "tree?path=docs", "blob?path=docs/direction/decisions/ADR-d.md"):
        assert request(server, f"/api/repos/alpha/{path}").status == 200, path


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-unavailable")
def test_a_failed_import_is_unavailable_and_names_the_extra(
    server: ViewerServer, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A ``None`` entry makes the import fail as if devkit-docs were not installed, whether or not it is.
    monkeypatch.setitem(sys.modules, AREA_MODULE, None)  # type: ignore[arg-type]
    for path in ("areas", "area?name=a"):
        response = request(server, f"/api/repos/alpha/{path}")
        assert response.status == 500
        error = response.json()["error"]
        assert error["code"] == "VIEWER_AREA_UNAVAILABLE"
        assert "ModuleNotFoundError" in error["message"]
        for needle in (
            "devkit-viewer[docs]",
            "viewer-docs",
            '#subdirectory=extensions/devkit-viewer"',  # the whole subdirectory, closed by the requirement's quote
            "extensions/devkit-viewer/README.md",
        ):
            assert needle in error["message"]
    _others_answer(server)


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-unavailable")
def test_a_refused_configuration_is_unavailable_with_its_code(
    server: ViewerServer, root: Path, docs: ModuleType
) -> None:
    (root / ".devkit/config.toml").write_text("[tool.docs]\nbogus = 1\n", encoding="utf-8")
    for path in ("areas", "area?name=a"):
        response = request(server, f"/api/repos/alpha/{path}")
        assert response.status == 500
        assert response.json()["error"] == {
            "code": "VIEWER_AREA_UNAVAILABLE",
            "message": "config tool.docs: unknown keys: bogus (DOCS_CONFIG_INVALID)",
        }
    _others_answer(server)


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-unavailable")
def test_a_missing_yaml_binding_is_unavailable_with_its_code(
    server: ViewerServer, docs: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    from devkit_core.base.errors import YamlBindingUnavailableError

    def refuse(*_args: object, **_kwargs: object) -> object:
        raise YamlBindingUnavailableError("docs/behavior/capabilities/a/CAP-A-x.md")

    monkeypatch.setattr(docs, "_load", refuse)
    for path in ("areas", "area?name=a"):
        error = request(server, f"/api/repos/alpha/{path}").json()["error"]
        assert error["code"] == "VIEWER_AREA_UNAVAILABLE"
        assert error["message"].endswith("(YAML_BINDING_UNAVAILABLE)")
    _others_answer(server)


@pytest.mark.contract("CAP-VIEW-repository-viewer#area-rollup-endpoint")
def test_concurrent_area_requests_answer_identical_objects(server: ViewerServer, docs: ModuleType) -> None:
    barrier = threading.Barrier(2)
    answers: list[Response] = []
    lock = threading.Lock()

    def ask() -> None:
        barrier.wait()
        response = request(server, "/api/repos/alpha/area?name=a")
        with lock:
            answers.append(response)

    threads = [threading.Thread(target=ask) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(30)
    assert [answer.status for answer in answers] == [200, 200]
    assert answers[0].json() == answers[1].json()
