"""AC-01 of SPEC-document-content-graph. Source evidence and optional local item markers."""

from __future__ import annotations

from pathlib import Path

import pytest

from devkit_docs.features.documents import DocumentIndex, parse_document
from devkit_docs.features.documents.services.ux import StepRef, UxDocument, use_case, ux_document

_HEADER = "---\nid: UX-files\nelement: panel\n---\n## 2. Content\n"
_TABLE = (
    "## 4. Interactions\n"
    "| Trigger | Step | From | To | Target | Capability | Feedback |\n"
    "| --- | --- | --- | --- | --- | --- | --- |\n"
)


def _screen(index: DocumentIndex, text: str) -> UxDocument:
    document = parse_document("docs/behavior/ux/UX-files.md", text)
    assert document is not None
    return ux_document(index, document, text)


def test_row_preserves_authored_evidence_and_normalizes_each_step(tmp_path: Path) -> None:
    index = DocumentIndex(tmp_path)
    case = (
        "---\nid: UC-read\naliases: [UC-open]\n---\n## 2. Main Success Scenario\n"
        "1. Open `UX-files`.\n   Read a file.\n## 3. Extensions\n- **\\*a.** Cancel.\n"
    )
    document = parse_document("docs/behavior/usecases/UC-read.md", case)
    assert document is not None
    index.add(document)
    main, extension = use_case(index, document, case).steps
    assert (main.key, main.line, main.end, main.screens) == ("1", 6, 7, ("UX-files",))
    assert (extension.key, extension.line, extension.end) == ("*a", 9, 9)

    trigger = r"열기 \| Open {item:files-2}"
    pairs = r"`UC-open` 1; `UC-read` \*a, `UC-open` 1"
    capability = "`CAP-UI-files#read`"
    raw = f"  | {trigger} | {pairs} | idle | open | end |   {capability}  | {capability} |"
    text = (_HEADER + _TABLE + raw + "\n").replace("\n", "\r\n")
    (row,) = _screen(index, text).rows
    assert text[row.start : row.end] == raw
    assert row.line == 9
    assert row.cells == (trigger, pairs, "idle", "open", "end", capability, capability)
    start = text.index(capability)
    assert row.capability_span == (start, start + len(capability))
    assert (row.trigger, row.selector, row.selector_error) == (r"열기 \| Open", "files-2", None)
    assert row.step_valid
    assert row.steps == (
        StepRef("UC-read", "1", "UC-open"),
        StepRef("UC-read", "*a", "UC-read"),
        StepRef("UC-read", "1", "UC-open"),
    )


def test_only_content_list_items_declare_keys_and_duplicates_survive(tmp_path: Path) -> None:
    text = (
        _HEADER + "- Files {#item:files}\n"
        "  - A second item {#item:files}\n"
        "1. View {#item:view-2}\n"
        "Prose {#item:prose}\n"
        "- Inline `{#item:demo}`\n"
        "- Bad {#item:Bad}\n"
        "- Extra {#item:a} {#item:b}\n"
        "- Reversed {item:files}\n"
        "<!--\n- Hidden {#item:hidden}\n-->\n"
        "```md\n- Example {#item:example}\n```\n"
        "## 3. States\n- Elsewhere {#item:state}\n"
    )
    items = _screen(DocumentIndex(tmp_path), text).items
    assert [(item.key, item.line, item.text) for item in items] == [
        ("files", 6, "- Files {#item:files}"),
        ("files", 7, "  - A second item {#item:files}"),
        ("view-2", 8, "1. View {#item:view-2}"),
    ]


@pytest.mark.parametrize(
    ("trigger", "error"),
    [
        ("Files", "absent"),
        ("Open `{item:files}`", "absent"),
        ("Open <!-- {item:files} -->", "absent"),
        ("Open{item:files}", "invalid"),
        ("Open {item:Files}", "invalid"),
        ("Open {item:2files}", "invalid"),
        ("Open {item:files--2}", "invalid"),
        ("Open {item:files-}", "invalid"),
        ("Open {item:files} now", "invalid"),
        ("Open {item:a} {item:b}", "invalid"),
        ("Open {#item:files}", "invalid"),
    ],
)
def test_failed_selector_preserves_trigger(tmp_path: Path, trigger: str, error: str) -> None:
    text = _HEADER + _TABLE + f"| {trigger} | global: panel | a | b | | | Done |\n"
    (row,) = _screen(DocumentIndex(tmp_path), text).rows
    assert (row.trigger, row.selector, row.selector_error) == (trigger, None, error)
    assert row.global_reason == "panel"


def test_hidden_tables_do_not_consume_the_real_header(tmp_path: Path) -> None:
    example = _TABLE + "| Example {item:demo} | | | | | | |\n"
    text = (
        _HEADER
        + f"<!--\n{example}-->\n```md\n{example}```\n"
        + _TABLE
        + "| Open `{item:demo}` {item:files} | `UC-read` 1, typo | idle | loading | end |\n"
    )
    (row,) = _screen(DocumentIndex(tmp_path), text).rows
    assert row.trigger == "Open `{item:demo}`"
    assert row.selector == "files"
    assert row.steps == (StepRef("UC-read", "1", "UC-read"),)
    assert not row.step_valid
    assert row.cells[-2:] == ("", "")
