"""``AreaRollupUseCase`` given ``with_remarks``: the remarks layer of the area rollup (``SPEC-volatile-remarks-store``
AC-11, AC-12, AC-14). Blocker providers are stubs; remark files are written directly with their anchor digests. The
area object is read as JSON (``AreaRollup.to_dict`` rendered)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
from devkit.advisory import Level
from devkit_dist.adapters.cli import render_json
from docs_support.active_work import install
from docs_support.blockers import BLOCKERS_GROUP, blocker, reporting
from docs_support.types import Write

from devkit_docs.features.evidence.usecases.area import AreaRollup, AreaRollupUseCase

X = "docs/behavior/capabilities/a/CAP-A-x.md"
ANCHOR = "src/a.py"
ANCHOR_TEXT = "print('a')\n"
NAMESPACES = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "packages/pkg"\n'
R1 = "20261201T000000Z-0000000a-one"
R2 = "20261202T000000Z-0000000b-two"
P1 = "20261203T000000Z-0000000c-pkg"
INVALID = "docs/remarks/a/not-a-remark-id.md"
SUMMARY: dict[str, int | None] = {
    "caps": 1,
    "active": 1,
    "planned": 0,
    "rules": 1,
    "planned_rules": 0,
    "partial_rules": 0,
    "invariants": 0,
    "invariant_rules": 0,
    "planned_invariant_rules": 0,
    "partial_invariant_rules": 0,
    "docs": 0,
    "adrs": 0,
    "ops": 1,
}
KEYS = [
    "area",
    "summary",
    "capabilities",
    "invariants",
    "documents",
    "decisions",
    "operations",
    "blockers",
    "remarks",
    "notices",
]


def _doc(identifier: str, header: str = "", body: str = "") -> str:
    return f"---\nid: {identifier}\ntitle: T\nsummary: S.\nstatus: active\n{header}---\n# [{identifier}] T\n{body}"


def _sha(text: str) -> str:
    return f"sha256:{hashlib.sha256(text.encode('utf-8')).hexdigest()}"


def _remark(kind: str = "caveat", anchors: tuple[tuple[str, str], ...] = (), renewals: int = 0) -> str:
    lines = ["---", f"kind: {kind}", "targets:", "  - CAP-A-x"]
    if anchors:
        lines.append("anchors:")
        for path, digest in anchors:
            lines += [f"  - path: {path}", f"    digest: {digest}"]
    else:
        lines.append("anchors: []")
    lines += [f"renewals: {renewals}", "created_at: 2026-12-09", "---", "A remark.", ""]
    return "\n".join(lines)


@pytest.fixture
def project(workspace: Path, write: Write) -> Path:
    write(X, _doc("CAP-A-x", "area: a\n", "\n## 3. Rules\n\n1. **First**: the first rule.\n"))
    write("docs/reference/operations/OPS-o.md", _doc("OPS-o", body="\nRuns `CAP-A-x`.\n"))
    write(ANCHOR, ANCHOR_TEXT)
    return workspace


@pytest.fixture
def remarked(project: Path, write: Write) -> Path:
    """Two remarks of the area ``a`` (``R1`` drifted after its anchor changed, ``R2`` without signals), written in
    reverse ID order, and one invalid remark file in the area directory."""
    write(f"docs/remarks/a/{R2}.md", _remark("boundary", renewals=1))
    write(f"docs/remarks/a/{R1}.md", _remark(anchors=((ANCHOR, _sha(ANCHOR_TEXT)),)))
    write(ANCHOR, "print('changed')\n")
    write(INVALID, "no frontmatter\n")
    return project


def _rollup(
    project: Path,
    *,
    blockers: bool = False,
    with_remarks: bool = True,
    namespace: str | None = None,
    all_namespaces: bool = False,
) -> AreaRollup:
    return AreaRollupUseCase().execute(
        project,
        "a",
        blockers=blockers,
        with_remarks=with_remarks,
        namespace=namespace,
        all_namespaces=all_namespaces,
    )


def _data(rollup: AreaRollup) -> dict[str, Any]:
    return json.loads(render_json(rollup.to_dict()))


def _codes(rollup: AreaRollup) -> list[tuple[str, Level]]:
    return [(notice.code, notice.level) for notice in rollup.notices]


def _remark_files(project: Path) -> dict[str, tuple[bytes, int]]:
    return {
        path.relative_to(project).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in sorted(project.glob("docs/**/remarks/**/*.md"))
    }


@pytest.mark.contract("CAP-DOCS-document-lookup#area-remarks")
def test_with_remarks_lists_the_area_remarks_with_their_signals(
    remarked: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    install(monkeypatch, group=BLOCKERS_GROUP, spec=reporting(blocker("B1", "problem", "Held", "q/spec.md", X)))
    both = _rollup(remarked, blockers=True)
    assert both.summary == {**SUMMARY, "blockers": 1, "remarks": 2, "drifted": 1}
    assert [record["id"] for record in _data(both)["blockers"]] == ["B1"]
    assert _codes(both) == [("REMARK_INVALID", Level.WARNING)] and INVALID in both.notices[0].message
    rollup = _rollup(remarked)
    data = _data(rollup)
    assert list(data) == KEYS
    assert list(data["summary"])[-3:] == ["blockers", "remarks", "drifted"]
    assert (data["summary"]["remarks"], data["summary"]["drifted"]) == (2, 1)
    assert data["remarks"] == [
        {"id": R1, "kind": "caveat", "signals": ["drifted"], "renewals": 0, "path": f"docs/remarks/a/{R1}.md"},
        {"id": R2, "kind": "boundary", "signals": [], "renewals": 1, "path": f"docs/remarks/a/{R2}.md"},
    ]
    assert [notice["code"] for notice in data["notices"]] == ["REMARK_INVALID"]


@pytest.mark.contract("CAP-DOCS-document-lookup#area-remarks")
def test_without_the_option_no_remark_file_is_read(remarked: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_args: object, **_kwargs: object) -> object:
        raise AssertionError("a remark file was read")

    monkeypatch.setattr("devkit_docs.features.remarks.usecases.area.AreaRemarksUseCase.execute", refuse)
    monkeypatch.setattr("devkit_docs.features.remarks.usecases.area.scan", refuse)
    rollup = _rollup(remarked, with_remarks=False)
    assert rollup.summary == {**SUMMARY, "blockers": None, "remarks": None, "drifted": None}
    data = _data(rollup)
    assert list(data) == KEYS
    assert (data["summary"]["remarks"], data["summary"]["drifted"], data["remarks"]) == (None, None, None)
    assert data["notices"] == []


@pytest.mark.contract("CAP-DOCS-volatile-remarks#signals-never-block")
def test_signals_never_add_a_notice_and_nothing_is_written(project: Path, write: Write) -> None:
    write(f"docs/remarks/a/{R1}.md", _remark(anchors=((ANCHOR, _sha(ANCHOR_TEXT)),)))
    write(ANCHOR, "print('changed')\n")
    before = _remark_files(project)
    rollup = _rollup(project)
    assert rollup.summary == {**SUMMARY, "blockers": None, "remarks": 1, "drifted": 1}
    assert rollup.notices == [] and _remark_files(project) == before
    write(INVALID, "no frontmatter\n")
    before = _remark_files(project)
    assert _codes(_rollup(project)) == [("REMARK_INVALID", Level.WARNING)]
    assert _remark_files(project) == before


def test_remarks_follow_the_namespace_selection(project: Path, write: Write) -> None:
    write(".devkit/config.toml", NAMESPACES)
    write(f"docs/remarks/a/{R1}.md", _remark())
    write(f"docs/packages/pkg/remarks/a/{P1}.md", _remark())

    def ids(namespace: str | None = None, all_namespaces: bool = False) -> list[str]:
        data = _data(_rollup(project, namespace=namespace, all_namespaces=all_namespaces))
        return [record["id"] for record in data["remarks"]]

    assert ids(namespace="pkg") == [R1, P1]
    assert ids(all_namespaces=True) == [R1, P1]
    assert ids(namespace="global") == [R1]
