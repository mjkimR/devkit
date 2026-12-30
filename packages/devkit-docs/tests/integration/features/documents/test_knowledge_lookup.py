"""Entry lookup and read-only browsing across two distinct meanings of pivot."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.active_work import install
from docs_support.types import Write

from devkit_docs.features.documents import ACTIVE_WORK_GROUP, DocumentIndex
from devkit_docs.features.documents.repositories import index, memo
from devkit_docs.features.documents.usecases.browse import OVERLAY_GROUP

ANIMATION = "docs/reference/knowledge/animation/glossary.md"
EQUIPMENT = "docs/packages/materials/reference/knowledge/equipment/glossary.md"
PIVOT = "KN-animation-glossary#pivot"
ALIAS = "KN-old#pivot"
PIN = "KN-equipment-glossary#pivot"
MEMO = ".devkit/transient/docs/document-index.json"
CLAIM = """Definition: The reference point used to position a character.
When: A sprite jumps between frames.
Evidence: `MAT-export-demo` | Placement | 1 | 2026-12-28 | Unrotated sprites only
See `KN-trim-offset`.
"""
SPRITES = f"""---
id: KN-animation-glossary
aliases: [KN-old]
type: glossary
title: Sprite placement
summary: Defines terms for sprite placement.
when: [Placing a trimmed frame]
---
# [KN-animation-glossary] Sprite placement

## Pivot {{#pivot}}
{CLAIM}
## Frame origin {{#origin}}
Definition: The top left corner of the trimmed frame.
When: Converting coordinates.
Evidence: `MAT-origin` | Layout | 1 | 2026-12-28 | Top left only

```markdown
## Example {{#example}}
```
"""
BENCH = """---
id: KN-equipment-glossary
type: glossary
title: Bench fixture
summary: Describes parts of a bench fixture.
when: [Inspecting a rotating arm]
---
# [KN-equipment-glossary] Bench fixture

## Pivot {#pivot}
Definition: The pin about which the arm turns.
When: Identifying the joint.
Evidence: `MAT-rotation-demo` | Mount | 1 | 2026-12-28 | Bench fixture only
"""


@pytest.fixture
def pivots(workspace: Path, write: Write) -> Path:
    write(".devkit/config.toml", '[[tool.docs.namespaces]]\nname = "materials"\npath = "machine"\n')
    write(ANIMATION, SPRITES)
    write(EQUIPMENT, BENCH)
    write("docs/reference/knowledge/animation/KN-trim-offset.md", "---\nid: KN-trim-offset\ntype: method\n---\n")
    write("docs/reference/knowledge/equipment/KN-mount.md", "---\nid: KN-mount\ntype: concept\n---\n")
    write("docs/first.md", f"---\nid: UC-first\n---\n`{PIVOT}` and `{PIVOT}`, `KN-old#origin`\n")
    write("docs/second.md", f"---\nid: UC-second\n---\n`{ALIAS}` and `{PIN}`\n")
    write("docs/rules.md", "---\nid: CAP-A-test\n---\n1. **Load**: Read the file.\n")
    for source in ("MAT-export-demo", "MAT-origin", "MAT-rotation-demo"):
        write(f"docs/reference/materials/{source}.md", f"---\nid: {source}\n---\n")
    return workspace


def _run(root: Path, *args: str, code: int = 0) -> Result:
    result = CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(root)])
    assert result.exit_code == code, result.output
    return result


def _json(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    result = _run(root, *args, "--format", "json", code=code)
    assert not result.stderr
    return json.loads(result.stdout)


def test_exact_topic_intersects_namespace_and_filters_before_paging(pivots: Path) -> None:
    query = ("list", "knowledge", "--topic", "equipment")
    assert [d["id"] for d in _json(pivots, *query, "--namespace", "global")["documents"]] == ["KN-mount"]
    selected = (*query, "--namespace", "materials", "--limit", "1")
    first = _json(pivots, *selected)
    assert first["total"] == 2
    assert first["documents"][0]["path"] == EQUIPMENT
    assert first["documents"][0]["namespace"] == "materials"
    assert _json(pivots, *selected, "--offset", "1")["documents"][0]["id"] == "KN-mount"
    next_command = _run(pivots, *selected).stdout.splitlines()[-1]
    assert next_command.startswith("[NEXT_CMD: uv run devkit docs list knowledge --topic equipment ")
    assert "--namespace materials" in next_command
    filtered = _json(pivots, *query, "--where", "type=concept", "--all-namespaces")
    assert [d["id"] for d in filtered["documents"]] == ["KN-mount"]
    assert _json(pivots, "list", "knowledge", "--topic", "equip")["total"] == 0


@pytest.mark.parametrize(
    "args",
    [
        ("--topic", "animation"),
        ("spec", "--topic", "animation"),
        ("knowledge", "spec", "--topic", "animation"),
        ("knowledge", "--topic", "materials"),
        ("knowledge", "--topic", "a--b"),
        ("knowledge", "--topic", "2-words"),
        ("knowledge", "--topic", ""),
    ],
)
def test_invalid_topic_or_kind_selection(pivots: Path, args: tuple[str, ...]) -> None:
    assert _json(pivots, "list", *args, code=2)["error"]["code"] == "ARGUMENT_INVALID"


def test_resolve_preserves_order_alias_and_location_across_a_heading_edit(pivots: Path, write: Write) -> None:
    args = ("resolve", ALIAS, "UC-first", "CAP-A-test#load", PIN)
    for name in ("Pivot", "Sprite pivot"):
        write(ANIMATION, SPRITES.replace("## Pivot ", f"## {name} "))
        lines = _run(pivots, *args).stdout.splitlines()
        rendered = f'"{name}"' if " " in name else name
        assert lines[0] == (
            f"[KNOWLEDGE_ENTRY: {PIVOT} document=KN-animation-glossary path={ANIMATION} "
            f"line=11 name={rendered} alias=KN-old]"
        )
        assert lines[1].startswith("[DOCUMENT: UC-first ")
        assert lines[2].startswith("[CAP_RULE: CAP-A-test#load ")
        assert (
            lines[3] == f"[KNOWLEDGE_ENTRY: {PIN} document=KN-equipment-glossary path={EQUIPMENT} line=10 name=Pivot]"
        )
        resolved = _json(pivots, *args)
        assert resolved["entries"] == [
            {
                "id": PIVOT,
                "document": "KN-animation-glossary",
                "path": ANIMATION,
                "line": 11,
                "name": name,
                "alias": "KN-old",
            },
            {"id": PIN, "document": "KN-equipment-glossary", "path": EQUIPMENT, "line": 10, "name": "Pivot"},
        ]
        assert [doc["id"] for doc in resolved["documents"]] == ["UC-first"]
        assert [rule["id"] for rule in resolved["rules"]] == ["CAP-A-test#load"]


@pytest.mark.parametrize(
    "key", ["origin", "Pivot", "", "bad key", "pivot#extra", "[pivot]", "pivot]", "pi`vot", "pi\nvot"]
)
def test_absent_or_malformed_key_preserves_other_results(pivots: Path, key: str) -> None:
    bad = f"KN-equipment-glossary#{key}"
    args = ("resolve", PIVOT, bad, "UC-first", PIN)
    resolved = _json(pivots, *args, code=2)
    assert [entry["id"] for entry in resolved["entries"]] == [PIVOT, PIN]
    assert [doc["id"] for doc in resolved["documents"]] == ["UC-first"]
    (error,) = resolved["errors"]
    assert error["code"] == "DOCS_ENTRY_UNRESOLVED"
    assert error["advisory"]["mode"] == "INPUT_ERROR"
    assert "docs show KN-equipment-glossary" in error["advisory"]["fix"]
    assert "(DOCS_ENTRY_UNRESOLVED)" in _run(pivots, "refs", bad, code=2).stderr


def test_duplicate_keys_report_lines_but_document_errors_win(pivots: Path, write: Write) -> None:
    duplicate = SPRITES + "## Second pivot {#pivot}\n"
    write(ANIMATION, duplicate)
    result = _json(pivots, "resolve", PIVOT, "KN-old#example", "KN-missing#", code=2)
    repeated, fenced, absent = result["errors"]
    assert repeated["code"] == "DOCS_ENTRY_DUPLICATE"
    assert repeated["advisory"]["mode"] == "MAINTENANCE"
    assert repeated["advisory"]["target_files"] == [f"{ANIMATION}:11", f"{ANIMATION}:{len(duplicate.splitlines())}"]
    assert fenced["code"] == "DOCS_ENTRY_UNRESOLVED"
    assert absent["code"] == "DOCS_ID_UNRESOLVED"
    write(EQUIPMENT, SPRITES)
    error = _json(pivots, "refs", PIVOT, code=2)["error"]
    assert error["code"] == "DOCS_ID_DUPLICATE"
    assert set(error["advisory"]["target_files"]) == {ANIMATION, EQUIPMENT}


@pytest.mark.parametrize(
    "direction,expected",
    [("in", ["UC-first", "UC-second"]), ("out", ["KN-trim-offset", "MAT-export-demo"])],
)
def test_entry_paging_uses_canonical_address(pivots: Path, direction: str, expected: list[str]) -> None:
    args = ("refs", ALIAS, "--direction", direction, "--limit", "1")
    assert _run(pivots, *args).stdout.splitlines()[-1] == (
        f"[NEXT_CMD: uv run devkit docs refs '{PIVOT}' --direction {direction} -w {pivots} --limit 1 --offset 1]"
    )
    for offset, document in enumerate(expected):
        page = _json(pivots, *args, "--offset", str(offset))
        assert (page["id"], page["total"]) == (PIVOT, 2)
        (item,) = page["items"]
        assert item["id"] == document
        if direction == "in":
            assert [ref["entry"] for ref in item["references"]] == ["pivot"] * (2 - offset)
    parent = _json(pivots, "refs", "KN-old", "--direction", "in")
    assert len(parent["items"][0]["references"]) == 3


def test_promote_then_move_without_leaving_a_second_definition(pivots: Path, write: Write) -> None:
    page = "docs/reference/knowledge/animation/KN-placement.md"
    write(ANIMATION, SPRITES.replace(f"## Pivot {{#pivot}}\n{CLAIM}\n", ""))
    source = write(page, f"---\nid: KN-placement\ntype: concept\n---\n# [KN-placement] Sprite pivot\n\n{CLAIM}")
    for path, address in (("docs/first.md", PIVOT), ("docs/second.md", ALIAS)):
        write(path, (pivots / path).read_text().replace(address, "KN-placement"))
    result = _json(pivots, "resolve", PIVOT, "KN-old#origin", PIN, code=2)
    assert [error["code"] for error in result["errors"]] == ["DOCS_ENTRY_UNRESOLVED"]
    assert [entry["id"] for entry in result["entries"]] == ["KN-animation-glossary#origin", PIN]
    incoming = _json(pivots, "refs", "KN-placement", "--direction", "in")
    assert [item["id"] for item in incoming["items"]] == ["UC-first", "UC-second"]
    outgoing = _json(pivots, "refs", "KN-placement")
    assert [item["id"] for item in outgoing["items"]] == ["KN-trim-offset", "MAT-export-demo"]
    target = "docs/reference/knowledge/coordinates/KN-placement.md"
    (pivots / target).parent.mkdir()
    source.rename(pivots / target)
    assert _json(pivots, "resolve", "KN-placement")["documents"][0]["path"] == target
    assert _json(pivots, "list", "knowledge", "--topic", "coordinates")["documents"][0]["id"] == "KN-placement"
    assert sum(path.read_text().count(CLAIM) for path in pivots.rglob("*.md")) == 1


def _snapshot(root: Path) -> dict[Path, tuple[int, int, bytes]]:
    """Observe creations, replacements and in-place edits anywhere in the fixture."""
    return {
        path: (path.stat().st_ino, path.stat().st_mtime_ns, path.read_bytes() if path.is_file() else b"")
        for path in root.rglob("*")
    }


@pytest.mark.contract("CAP-DOCS-document-model#memo-writes")
def test_material_alone_can_populate_the_workspace_memo(pivots: Path, write: Write) -> None:
    (pivots / ".devkit/transient").mkdir()
    path = "docs/reference/materials/MAT-export-demo.md"
    original = (pivots / path).read_bytes()
    (document,) = _json(pivots, "resolve", "MAT-export-demo")["documents"]
    assert document["path"] == path
    assert path in json.loads((pivots / MEMO).read_bytes())["entries"]
    write("docs/added.md", "---\nid: UC-added\n---\n")
    _json(pivots, "resolve", "MAT-export-demo")
    assert "docs/added.md" in json.loads((pivots / MEMO).read_bytes())["entries"]
    assert (pivots / path).read_bytes() == original


@pytest.mark.contract("CAP-DOCS-document-lookup#knowledge-reads")
@pytest.mark.contract("CAP-DOCS-document-model#memo-writes")
@pytest.mark.parametrize("state", ["cold", "warm", "stale", "malformed"])
def test_explicit_reads_do_not_write_even_on_failure(
    pivots: Path, write: Write, monkeypatch: pytest.MonkeyPatch, state: str
) -> None:
    monkeypatch.setattr(index, "_parsed", {})
    (pivots / ".devkit/transient").mkdir()
    if state in {"warm", "stale"}:
        DocumentIndex.load(pivots)
        assert (pivots / MEMO).is_file()
    if state == "malformed":
        write(MEMO, "{invalid")
    title = "Sprite placement" if state == "warm" else "Sprite coordinates"
    material = "MAT-export-demo" if state == "warm" else "MAT-origin"
    if state != "warm":
        changed = SPRITES.replace("Sprite placement", title).replace("MAT-export-demo", material)
        write(ANIMATION, changed.replace("## Pivot ", "## Updated "))
    index._parsed.clear()
    before = _snapshot(pivots)
    with (
        patch.object(memo.ParseMemo, "open", wraps=memo.ParseMemo.open) as opened,
        patch.object(memo, "atomic_write_bytes", wraps=memo.atomic_write_bytes) as writer,
    ):
        combined = _json(pivots, "resolve", PIVOT, material, "MAT-rotation-demo")
        (entry,) = combined["entries"]
        assert (entry["id"], entry["document"], entry["path"], entry["line"]) == (
            PIVOT,
            "KN-animation-glossary",
            ANIMATION,
            11,
        )
        assert [(doc["id"], doc["path"]) for doc in combined["documents"]] == [
            (source, f"docs/reference/materials/{source}.md") for source in (material, "MAT-rotation-demo")
        ]
        # Resolving both paths does not establish a citation.
        assert "MAT-rotation-demo" not in _run(pivots, "show", PIVOT).stdout
        page = _json(pivots, "resolve", "KN-trim-offset", material)
        assert [doc["path"] for doc in page["documents"]] == [
            "docs/reference/knowledge/animation/KN-trim-offset.md",
            f"docs/reference/materials/{material}.md",
        ]
        partial = _json(pivots, "resolve", PIVOT, material, "MAT-missing", code=2)
        assert partial["entries"] == [entry]
        assert partial["documents"] == combined["documents"][:1]
        assert partial["errors"][0]["code"] == "DOCS_ID_UNRESOLVED"
        result = _json(pivots, "resolve", "UC-first", ALIAS, "KN-missing", code=2)
        assert result["entries"][0]["name"] == ("Pivot" if state == "warm" else "Updated")
        _json(pivots, "resolve", "KN-old")
        refs = _json(pivots, "refs", PIVOT)
        assert [item["id"] for item in refs["items"]] == ["KN-trim-offset", material]
        _json(pivots, "refs", "KN-missing#pivot", code=2)
        for invalid in ("KN-old", PIVOT):
            refused = _json(pivots, "refs", invalid, "--supersedes", code=2)
            assert refused["error"]["code"] == "ARGUMENT_INVALID"
        listed = _json(pivots, "list", "knowledge", "--topic", "animation")
        assert listed["documents"][0]["title"] == title
        _json(pivots, "list", "spec", "knowledge", "--active-work")
        _json(pivots, "list", "knowledge", "--namespace", "missing", code=2)
        for command in ("knowledge", "terms"):
            assert _json(pivots, command) == _json(pivots, command)
            _json(pivots, command, "--limit", "-1", code=2)
        search = ("search", "KN-old", "--mode", "lexical", "--kind", "knowledge")
        assert _json(pivots, *search)["hits"][0]["title"] == title
        assert _json(pivots, *search) == _json(pivots, *search)
        _json(pivots, *search, "--topic", "INVALID", code=2)
        _json(pivots, *search, "--kind", "spec")
        results = _json(pivots, *search, "--query", "KN-equipment-glossary")
        assert [hit["path"] for hit in results["hits"][:2]] == [ANIMATION, EQUIPMENT]
        _json(pivots, *search, "--kind", "spec", "--namespace", "missing", code=2)
        writer.assert_not_called()
        assert opened.called and all(not call.kwargs["writes"] for call in opened.call_args_list)
    assert _snapshot(pivots) == before
    write("docs/changed.md", "---\nid: UC-changed\n---\n")
    _json(pivots, "resolve", "UC-first")
    assert "docs/changed.md" in json.loads((pivots / MEMO).read_bytes())["entries"]


@pytest.mark.parametrize("group", [OVERLAY_GROUP, ACTIVE_WORK_GROUP])
def test_nested_loader_stays_read_only_and_provider_failure_releases_scope(
    pivots: Path, monkeypatch: pytest.MonkeyPatch, group: str
) -> None:
    (pivots / ".devkit/transient").mkdir()

    def failing(root: Path, _documents: object) -> None:
        DocumentIndex.load(root)
        raise RuntimeError("provider failure")

    calls = install(monkeypatch, group=group, broken=failing)
    before = _snapshot(pivots)
    result = _json(pivots, "list", "knowledge", "--active-work")
    assert calls == ["broken"]
    assert "DOCS_OVERLAY_FAILED" in {notice["code"] for notice in result["notices"]}
    assert _snapshot(pivots) == before
    DocumentIndex.load(pivots)
    assert (pivots / MEMO).is_file()


def test_browse_counts_and_scope_match_term_pages(pivots: Path, write: Write) -> None:
    write(
        ANIMATION,
        SPRITES.replace(
            "Definition: The reference", "Terms: placement anchor\nEquivalent: 기준점\nDefinition: The reference"
        )
        + "<!--\n## Hidden {#hidden}\nDefinition: draft\n-->\n",
    )
    first = _json(pivots, "knowledge", "--all-namespaces", "-n", "1")
    assert first["total"] == 3
    assert first["topics"] == [{"namespace": "global", "topic": "animation", "pages": 1, "entries": 2}]
    assert _json(pivots, "knowledge", "--namespace", "global", "--offset", "1", "-n", "0")["topics"] == [
        {"namespace": "global", "topic": "equipment", "pages": 1, "entries": 0}
    ]
    args = ("terms", "pivot", "--namespace", "materials", "--limit", "1")
    assert _json(pivots, *args)["total"] == 2
    assert _json(pivots, *args, "--offset", "1")["terms"][0]["address"] == PIN
    assert "docs terms pivot --namespace materials" in _run(pivots, *args).stdout
    for spelling in ("Pivot", "placement_Anchor", "기준점"):
        (term,) = _json(pivots, "terms", spelling, "--all-namespaces", "--topic", "animation")["terms"]
        assert term == {
            "namespace": "global",
            "topic": "animation",
            "address": PIVOT,
            "name": "Pivot",
            "meaning": "The reference point used to position a character.",
            "path": ANIMATION,
            "line": 11,
        }
    assert _json(pivots, "terms", "anchor")["total"] == 0
    assert _json(pivots, "terms", "--topic", "animation")["total"] == 3
    for args in (("terms", "!!!"), ("terms", "--topic", "materials"), ("knowledge", "--offset", "-1")):
        assert _json(pivots, *args, code=2)["error"]["code"] == "ARGUMENT_INVALID"


@pytest.mark.parametrize("args", [("terms",), ("knowledge",)])
def test_browse_duplicate_identity_and_invalid_entries(pivots: Path, write: Write, args: tuple[str, ...]) -> None:
    write(ANIMATION, SPRITES + "## Broken\nDefinition: no key\n## Missing {#none}\n<!-- Definition: hidden -->\n")
    before = _snapshot(pivots)
    assert [n["code"] for n in _json(pivots, *args)["notices"]] == ["DOCS_DOCUMENT_INVALID"] * 2
    assert _run(pivots, *args, "--strict", code=1).stderr
    assert _snapshot(pivots) == before
    write(ANIMATION, SPRITES + "## More {#pivot}\n")
    assert _json(pivots, *args, code=2)["error"]["code"] == "DOCS_ENTRY_DUPLICATE"
    write(EQUIPMENT, SPRITES)
    assert _json(pivots, *args, code=2)["error"]["code"] == "DOCS_ID_DUPLICATE"
