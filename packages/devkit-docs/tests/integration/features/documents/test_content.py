from __future__ import annotations

from pathlib import Path

from docs_support.types import Write

from devkit_docs.features.documents.models.content import Binding, Occurrence
from devkit_docs.features.documents.models.graph import View
from devkit_docs.features.documents.repositories.index import DocumentIndex
from devkit_docs.features.documents.services.content import interactions
from devkit_docs.features.documents.usecases.graph import project

_TABLE = (
    "## Interactions\n"
    "| Trigger | Step | From | To | Target | Capability | Feedback |\n"
    "| --- | --- | --- | --- | --- | --- | --- |\n"
)


def _doc(name: str, body: str = "", **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {name}\n{header}---\n{body}"


def _rows(root: Path, files: dict[str, str], view: View | None = None) -> tuple[Occurrence, ...]:
    # No document exists on disk. Both the index and content must use the capture.
    index = DocumentIndex.load(
        root, files=(root / path for path in files), read=lambda p: files[p.relative_to(root).as_posix()]
    )
    return interactions(index, project(index, view or View()), files)


def test_local_items_and_step_evidence_follow_physical_documents(workspace: Path) -> None:
    raw = "| Open {item:files} | `UC-old` 1, `UC-read` \\*a | ready | loading | `UX-old` | | π \\| bar |"
    declaration = "- File list {#item:files}"
    source = _doc("UX-open", f"## Content\n{declaration}\n{_TABLE}{raw}\n{raw}\n")
    files = {
        "docs/source.md": source,
        "docs/other.md": _doc("UX-open", f"## Content\n{declaration}\n{_TABLE}{raw}\n"),
        "docs/end.md": _doc("UX-end", aliases="[UX-old]"),
        "docs/uc.md": _doc(
            "UC-read",
            "## Main Success Scenario\n1. Open\n   a file\n## Extensions\n- **\\*a.** Unavailable\n",
            aliases="[UC-old]",
        ),
    }
    other, first, second = _rows(workspace, files)
    assert len({other.occurrence, first.occurrence, second.occurrence}) == 3
    assert first.source == other.source == "UX-open"
    assert first.item == Binding("files", "UX-open", "docs/source.md", "files", line=5, text=declaration)
    assert other.item.path == "docs/other.md"
    assert first.steps == (
        Binding("UC-old", "UC-read", "docs/uc.md", "1", line=6, text="1. Open\n   a file"),
        Binding("UC-read", "UC-read", "docs/uc.md", "*a", line=9, text="- **\\*a.** Unavailable"),
    )
    assert first.target == Binding("`UX-old`", "UX-end", "docs/end.md")
    assert first.capabilities == ()
    assert first.trigger == "Open"
    assert first.cells == (
        "Open {item:files}",
        "`UC-old` 1, `UC-read` \\*a",
        "ready",
        "loading",
        "`UX-old`",
        "",
        "π \\| bar",
    )
    for row in (first, second):
        assert source[row.start : row.end] == raw == source.splitlines()[row.line - 1]


def test_gaps_do_not_erase_valid_pairs_or_create_links(workspace: Path) -> None:
    files = {
        "docs/source.md": _doc(
            "UX-open",
            "## Content\n- Read {#item:dup}\n- Again {#item:dup}\n"
            + _TABLE
            + "| Read | global: anywhere | | | back | - | |\n"
            "| Read {item:Bad} | - | | | | | |\n"
            "| Read {item:dup} | `UC-read` 2, broken | | | nonsense | bad | |\n"
            "| Read {item:other} | `UC-read` 1, `UC-read` 3 | | | `UC-read` | `UX-open` | |\n"
            "| Read | `UC-unknown` 5 | | | UX-gone | `CAP-X-gone#no` | |\n",
        ),
        "docs/other.md": _doc("UX-other", "## Content\n- Read {#item:other}"),
        "docs/read.md": _doc("UC-read", "## Main Success Scenario\n1. First\n1. Duplicate\n2. Second\n"),
    }
    global_row, empty, broken, duplicate, missing = _rows(workspace, files)
    assert global_row.global_reason == "anywhere"
    assert empty.global_reason is None
    assert global_row.steps == empty.steps == ()
    assert global_row.capabilities == empty.capabilities == ()
    assert global_row.target == Binding("back", reason="terminal")
    assert empty.target == Binding("", reason="absent")
    assert [r.item.reason for r in (global_row, empty, broken, duplicate)] == [
        "absent",
        "invalid",
        "ambiguous",
        "missing",
    ]
    assert broken.steps[0].text == "2. Second"
    assert broken.steps[1] == Binding("`UC-read` 2, broken", reason="malformed")
    assert broken.target.reason == broken.capabilities[0].reason == "malformed"
    assert duplicate.steps == (
        Binding("UC-read", "UC-read", "docs/read.md", "1", "ambiguous"),
        Binding("UC-read", "UC-read", "docs/read.md", "3", "missing"),
    )
    assert duplicate.target.reason == duplicate.capabilities[0].reason == "wrong-kind"
    assert missing.steps == (Binding("UC-unknown", key="5", reason="missing"),)
    assert missing.target == Binding("UX-gone", reason="missing")
    assert missing.capabilities == (Binding("CAP-X-gone", reason="missing", fragment="no"),)


def test_malformed_steps_remain_distinct_from_global_or_absent(workspace: Path) -> None:
    files = {
        "docs/source.md": _doc(
            "UX-open",
            _TABLE + "| Quit | global: | | | end | | |\n| Exit | `UX-open` 1 | | | close | | |\n",
        )
    }
    quit_row, exit_row = _rows(workspace, files)
    assert quit_row.global_reason is exit_row.global_reason is None
    assert quit_row.steps == (Binding("global:", reason="malformed"),)
    assert exit_row.steps == (Binding("`UX-open` 1", reason="malformed"),)
    assert quit_row.target == Binding("end", reason="terminal")
    assert exit_row.target == Binding("close", reason="terminal")


def test_only_capability_cell_citations_keep_rule_errors(workspace: Path) -> None:
    files = {
        "docs/source.md": _doc(
            "UX-open",
            _TABLE + "| π `CAP-X-outside` | | | | | [CAP-X-old#valid] `CAP-X-real#twice` "
            "`CAP-X-real#gone` `CAP-X-real#Bad` `CAP-X-real#` | `CAP-X-outside` |",
        ),
        "docs/cap.md": _doc("CAP-X-real", "1. **Valid**\n2. **Twice**\n3. **Twice**\n", aliases="[CAP-X-old]"),
    }
    (row,) = _rows(workspace, files)
    assert [(b.written, b.fragment, b.rule_error) for b in row.capabilities] == [
        ("CAP-X-old", "valid", None),
        ("CAP-X-real", "twice", "ambiguous"),
        ("CAP-X-real", "gone", "missing"),
        ("CAP-X-real", "Bad", "invalid"),
        ("CAP-X-real", "", "invalid"),
    ]
    assert {(b.id, b.path, b.reason) for b in row.capabilities} == {("CAP-X-real", "docs/cap.md", None)}


def test_select_whole_rows_after_full_resolution(workspace: Path, write: Write) -> None:
    write(
        ".devkit/config.toml",
        '[[tool.docs.namespaces]]\nname = "api"\npath = "api"\n[[tool.docs.namespaces]]\nname = "web"\npath = "web"\n',
    )
    files = {
        "docs/source.md": _doc(
            "UX-open",
            _TABLE + "| Target | | | | UX-web | | |\n"
            "| Step | `UC-web` 1 | | | | | |\n"
            "| Capability | | | | | `CAP-X-gone` `CAP-X-web#missing` | |\n"
            "| Retired | | | | `UX-retired` | | |\n"
            "| Ambiguous | `UC-same` 2 | | | UX-same | [CAP-X-same] | `UX-web` |\n",
        ),
        "docs/retired.md": _doc("UX-retired", status="retired"),
        "docs/packages/web/ux.md": _doc("UX-web", _TABLE + "| Owner | | | | | | |", aliases="[UX-same]"),
        "docs/packages/api/ux.md": _doc("UX-api", aliases="[UX-same]"),
    }
    for name in ("api", "web"):
        files[f"docs/packages/{name}/uc.md"] = _doc(f"UC-{name}", aliases="[UC-same]")
        files[f"docs/packages/{name}/cap.md"] = _doc(f"CAP-X-{name}", aliases="[CAP-X-same]")
    full = _rows(workspace, files, View(history=True))
    assert {row.trigger for row in full} == {"Target", "Step", "Capability", "Retired", "Ambiguous", "Owner"}
    (row,) = _rows(workspace, files, View(namespace="api"))
    assert row.trigger == "Ambiguous"
    assert row.target.reason == row.steps[0].reason == row.capabilities[0].reason == "ambiguous"
    assert row in full
