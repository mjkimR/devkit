"""Knowledge selections in docs show (SPEC-knowledge-documents AC-01 and AC-03)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install, item, returning
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.documents.repositories import index, memo
from devkit_docs.features.evidence.usecases.collect import CollectEvidenceUseCase

GLOSSARY = "docs/reference/knowledge/animation/glossary.md"
EQUIPMENT = "docs/packages/rig/reference/knowledge/equipment/glossary.md"
PAGE = "docs/reference/knowledge/animation/KN-trim.md"
PIVOT = """## Pivot {#pivot}
Definition: The reference point used to position the character.
Equivalent: 피벗
When: A sprite jumps between frames.
Evidence: `MAT-export-demo` | Placement | 1 | 2026-12-28 | Unrotated sprites only
"""
ORIGIN = """## Frame origin {#origin}
Definition: The upper left corner of a trimmed frame.
When: Converting coordinates.
Evidence: `MAT-export-demo` | Placement | 1 | 2026-12-28 | Top-left coordinates only
"""
SPRITES = (
    """---
id: KN-sprites
aliases: [KN-old]
type: glossary
title: Sprite placement
summary: Defines terms used to align a sprite.
when: [Placing a trimmed character frame]
---
# [KN-sprites] Sprite placement

"""
    + PIVOT
    + ORIGIN
)
TRIM = """---
id: KN-trim
type: method
title: Trim offset
summary: Converts a canvas anchor to frame coordinates.
when: [Feet move after cropping]
---
# [KN-trim] Trim offset

Subtract the offset.
Evidence: `MAT-export-demo` | Placement | 1 | 2026-12-28 | Canvas coordinates
Keep the given coordinate.
Evidence: `MAT-export-demo` | Placement | 2 | 2026-12-28 | Frame coordinates
"""


@pytest.fixture
def project(workspace: Path, write: Write, monkeypatch: pytest.MonkeyPatch) -> Path:
    (workspace / ".devkit/transient").mkdir()
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "rig"\npath = "tools/rig"\n')
    write(GLOSSARY, SPRITES)
    write(PAGE, TRIM)
    write(
        EQUIPMENT,
        "---\nid: KN-rig\ntype: glossary\ntitle: Fixture\n---\n# [KN-rig] Fixture\n"
        "## Pivot {#pivot}\nDefinition: The pin about which the arm turns.\nWhen: Identifying the joint.\n"
        "Evidence: `MAT-rotation-demo` | Mount | 1 | 2026-12-28 | Bench fixture only\n",
    )
    write(
        "docs/behavior/capabilities/a/CAP-A-x.md",
        "---\nid: CAP-A-x\ntitle: X\nstatus: active\n---\n# [CAP-A-x] X\n\n## Rules\n\n1. **First**: A rule.\n",
    )
    monkeypatch.setattr(CollectEvidenceUseCase, "execute", lambda *_: pytest.fail("unexpected collection"))
    return workspace


def _show(project: Path, *args: str) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", "show", *args, "-w", str(project)])


def test_entry_selects_only_its_sense_and_keeps_parent_work(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install(monkeypatch, spec=returning(item("SPEC-b", "spec", "in-progress", None, (GLOSSARY, "targets"))))
    args = ("KN-old#pivot", "KN-sprites#pivot", "CAP-A-x", "KN-rig#pivot", "KN-sprites#origin")
    text = _show(project, *args)
    assert text.exit_code == 0, text.output
    assert text.stdout.startswith(
        f"[KNOWLEDGE: KN-sprites#pivot document=KN-sprites topic=animation type=glossary path={GLOSSARY} "
        "line=11 title=Pivot lines=5 alias=KN-old]\n" + PIVOT + "[DOCUMENT_SHOW: CAP-A-x "
    )
    assert text.stdout.count("[KNOWLEDGE:") == 3
    assert f"[KNOWLEDGE: KN-rig#pivot document=KN-rig topic=equipment type=glossary path={EQUIPMENT} " in text.stdout
    assert text.stdout.count("[ACTIVE_WORK:") == 1
    assert "[ACTIVE_WORK: KN-sprites work=SPEC-b kind=spec status=in-progress ref=- via=targets]" in text.stdout
    assert "[RULE_STATUS:" not in text.stdout
    result = _show(project, *args, "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.stdout)
    assert data["collected"] is None and data["rules"] == []
    assert list(data["active_work"]) == ["KN-sprites", "CAP-A-x", "KN-rig"]
    assert data["active_work"]["KN-sprites"][0]["id"] == "SPEC-b"
    pivot, cap, rig, origin = data["documents"]
    assert pivot == {
        "id": "KN-sprites#pivot",
        "document": "KN-sprites",
        "kind": "knowledge",
        "topic": "animation",
        "type": "glossary",
        "path": GLOSSARY,
        "line": 11,
        "title": "Pivot",
        "alias": "KN-old",
        "text": PIVOT.rstrip("\n"),
    }
    assert cap["id"] == "CAP-A-x" and rig["id"] == "KN-rig#pivot"
    assert "Bench fixture only" in rig["text"] and "MAT-export-demo" not in rig["text"]
    assert origin["text"] == ORIGIN.rstrip("\n")


def test_whole_documents_keep_all_source_rows_in_order(project: Path) -> None:
    args = ("KN-trim", "KN-sprites", "KN-old", "KN-old#origin")
    text = _show(project, *args)
    assert text.exit_code == 0, text.output
    assert f"[KNOWLEDGE: KN-trim document=KN-trim topic=animation type=method path={PAGE} line=1 " in text.stdout
    assert TRIM in text.stdout and SPRITES in text.stdout
    page, glossary, sibling = json.loads(_show(project, *args, "--format", "json").stdout)["documents"]
    assert page["text"] == TRIM.rstrip("\n") and page["title"] == "Trim offset"
    assert glossary["text"] == SPRITES.rstrip("\n") and glossary["alias"] is None
    assert sibling["id"] == "KN-sprites#origin" and sibling["alias"] == "KN-old"


@pytest.mark.parametrize("knowledge", ["KN-sprites#pivot", "KN-trim"])
def test_mixed_rules_and_knowledge_offer_separate_calls(project: Path, knowledge: str) -> None:
    rule = "CAP-A-x#first"
    text = _show(project, rule, knowledge)
    assert text.exit_code == 2 and text.stdout == ""
    assert "(ARGUMENT_INVALID)" in text.stderr
    result = _show(project, knowledge, rule, "--format", "json")
    assert result.exit_code == 2 and result.stderr == ""
    (error,) = json.loads(result.stdout)["errors"]
    assert error["code"] == "ARGUMENT_INVALID"
    for address in (knowledge, rule):
        command = f"devkit docs show {address}"
        assert command in text.stderr and command in error["advisory"]["fix"]
    assert not (project / ".devkit/transient/docs").exists()


def test_missing_rule_still_reports_mixed_request_and_each_lookup_error(project: Path) -> None:
    result = _show(project, "KN-old#missing", "CAP-A-x#missing", "--format", "json")
    assert result.exit_code == 2 and result.stderr == ""
    errors = json.loads(result.stdout)["errors"]
    assert [e["code"] for e in errors] == ["DOCS_ENTRY_UNRESOLVED", "DOCS_RULE_UNRESOLVED", "ARGUMENT_INVALID"]
    fix = errors[-1]["advisory"]["fix"]
    assert "devkit docs show KN-old#missing" in fix and "devkit docs show CAP-A-x#missing" in fix


def test_errors_are_document_first_and_include_every_duplicate_line(project: Path, write: Write) -> None:
    write(GLOSSARY, SPRITES.replace("{#origin}", "{#pivot}"))
    result = _show(project, "KN-none#bad!", "KN-rig#origin", "KN-rig#", "KN-old#pivot", "--format", "json")
    assert result.exit_code == 2, result.output
    errors = json.loads(result.stdout)["errors"]
    assert [e["code"] for e in errors] == [
        "DOCS_ID_UNRESOLVED",
        "DOCS_ENTRY_UNRESOLVED",
        "DOCS_ENTRY_UNRESOLVED",
        "DOCS_ENTRY_DUPLICATE",
    ]
    assert "devkit docs show KN-rig" in errors[1]["advisory"]["fix"]
    assert all(f"{GLOSSARY}:{line}" in result.stdout for line in (11, 16))
    assert not (project / ".devkit/transient/docs").exists()


def _snapshot(root: Path) -> dict[Path, tuple[int, int]]:
    return {path: (path.stat().st_ino, path.stat().st_mtime_ns) for path in root.rglob("*")}


@pytest.mark.parametrize("state", ["cold", "warm", "edited", "malformed"])
def test_current_source_without_writes_including_overlays(
    project: Path, state: str, write: Write, monkeypatch: pytest.MonkeyPatch
) -> None:
    cache = project.joinpath(*memo.MEMO_PARTS)
    if state != "cold":
        DocumentIndex.load(project)
        assert cache.is_file()
    if state == "malformed":
        cache.write_bytes(b"{")
    title = "Sprite pivot" if state in {"edited", "malformed"} else "Pivot"
    write(GLOSSARY, SPRITES.replace("Pivot", title))
    monkeypatch.setattr(index, "_parsed", {})
    before = _snapshot(project)
    memo_path = memo.memo_path

    def read_path(root: Path, *, create: bool = False) -> Path | None:
        assert not create
        return memo_path(root, create=create)

    with monkeypatch.context() as guard:
        guard.setattr(memo, "memo_path", read_path)
        guard.setattr(memo, "atomic_write_bytes", lambda *_: pytest.fail("memo write or replacement"))
        text = _show(project, "KN-old#pivot")
        assert text.exit_code == 0 and text.stderr == "", text.output
        assert f"## {title} {{#pivot}}" in text.stdout and "Frame origin" not in text.stdout
        assert f"path={GLOSSARY} line=11 " in text.stdout and "Unrotated sprites only" in text.stdout
        result = _show(project, "KN-old#pivot", "--format", "json")
        (entry,) = json.loads(result.stdout)["documents"]
        assert (entry["id"], entry["title"], entry["path"], entry["line"]) == ("KN-sprites#pivot", title, GLOSSARY, 11)
        assert entry["text"] == PIVOT.replace("Pivot", title).rstrip("\n")
        assert _show(project, "KN-sprites#missing").exit_code == 2
        assert _snapshot(project) == before
    DocumentIndex.load(project)
    assert json.loads(cache.read_bytes())["entries"][GLOSSARY]


def test_nested_load_and_failed_provider_restore_the_default(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(root: Path, _documents: object) -> None:
        DocumentIndex.load(root)
        raise RuntimeError("provider failed")

    calls = install(monkeypatch, failing=fail)
    result = _show(project, "KN-trim", "--strict")
    assert calls == ["failing"]
    assert result.exit_code == 1 and "(DOCS_OVERLAY_FAILED)" in result.stderr
    assert not (project / ".devkit/transient/docs").exists()
    DocumentIndex.load(project)
    assert project.joinpath(*memo.MEMO_PARTS).is_file()


def test_unicode_separator_keeps_evidence_with_its_entry(project: Path, write: Write) -> None:
    pivot = PIVOT.replace("피벗", "피벗\u2028중심점")
    write(GLOSSARY, SPRITES.replace(PIVOT, pivot))
    for key, body in (("pivot", pivot), ("origin", ORIGIN)):
        address = f"KN-sprites#{key}"
        text = _show(project, address)
        assert text.exit_code == 0, text.output
        assert text.stdout.partition("\n")[2] == body + "[RULE_SHOW: rules=0 documents=1 collected=- head=-]\n"
        [entry] = json.loads(_show(project, address, "--format", "json").stdout)["documents"]
        assert entry["text"] == body.removesuffix("\n")


def test_malformed_cli_suffixes_resolve_the_document_first(project: Path) -> None:
    result = _show(project, "KN-old#[pivot]", "KN-none#pivot]", "--format", "json")
    assert result.exit_code == 2
    assert [e["code"] for e in json.loads(result.stdout)["errors"]] == ["DOCS_ENTRY_UNRESOLVED", "DOCS_ID_UNRESOLVED"]
