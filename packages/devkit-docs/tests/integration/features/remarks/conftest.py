"""Fixtures of the ``devkit docs remarks`` tests: a workspace with an indexed capability ``CAP-X-alpha`` of the area
``alpha`` (one rule) and an anchor file ``src/a.py``, the command runner ``docs``, the ``snapshot`` of ``docs/``,
and the builders ``doc`` (a document's text), ``remark`` (writes a remark file) and ``digest`` (a text's anchor
digest). Test modules cannot import this file under ``--import-mode=importlib``, so the builders are fixtures."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write

CAP = "docs/behavior/capabilities/x/CAP-X-alpha.md"
ANCHOR = "src/a.py"
ANCHOR_TEXT = "print('a')\n"
NAMESPACE_CONFIG = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'

type Docs = Callable[..., Result]
type Snapshot = Callable[[], dict[str, tuple[bytes, int]]]


def document(identifier: str, *, area: str | None = None, status: str = "active", body: str = "") -> str:
    area_line = f"area: {area}\n" if area is not None else ""
    return f"---\nid: {identifier}\ntitle: T\nsummary: S.\nstatus: {status}\n{area_line}---\n# [{identifier}] T\n{body}"


def sha(text: str) -> str:
    return f"sha256:{hashlib.sha256(text.encode('utf-8')).hexdigest()}"


def remark_text(
    *,
    kind: str = "caveat",
    targets: tuple[str, ...] = ("CAP-X-alpha",),
    anchors: tuple[tuple[str, str], ...] = (),
    renewals: int = 0,
    extra: str = "",
    body: str = "A remark.\n",
) -> str:
    lines = ["---", f"kind: {kind}", "targets:", *(f"  - {target}" for target in targets)]
    if anchors:
        lines.append("anchors:")
        for path, digest in anchors:
            lines += [f"  - path: {path}", f"    digest: {digest}"]
    else:
        lines.append("anchors: []")
    lines += [f"renewals: {renewals}", "created_at: 2026-12-09"]
    return "\n".join(lines) + "\n" + extra + "---\n" + body


@pytest.fixture
def doc() -> Callable[..., str]:
    return document


@pytest.fixture
def digest() -> Callable[[str], str]:
    return sha


@pytest.fixture
def remark(project: Path) -> Callable[..., Path]:
    """Write ``remark_text(**fields)`` (or ``text``) to the workspace-relative ``path``."""

    def put(path: str, text: str | None = None, **fields: object) -> Path:
        target = project / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(remark_text(**fields) if text is None else text, encoding="utf-8")  # type: ignore[arg-type]
        return target

    return put


@pytest.fixture
def project(workspace: Path, write: Write) -> Path:
    write(CAP, document("CAP-X-alpha", area="alpha", body="\n## 3. Rules\n\n1. **First**: the first rule.\n"))
    write(ANCHOR, ANCHOR_TEXT)
    return workspace


@pytest.fixture
def docs(project: Path) -> Docs:
    def run(*args: str, strict: bool = False) -> Result:
        extra = ["--strict"] if strict else []
        return CliRunner().invoke(devkit_cli, ["docs", "remarks", *args, *extra, "-w", str(project)])

    return run


@pytest.fixture
def snapshot(project: Path) -> Snapshot:
    """Every file under ``docs/`` with its bytes and modification time."""

    def take() -> dict[str, tuple[bytes, int]]:
        return {
            path.relative_to(project).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in sorted((project / "docs").rglob("*"))
            if path.is_file()
        }

    return take
