"""The marker grammar: which comment lines make a marker, and what breaks one."""

from __future__ import annotations

import pytest
from devkit_agt.features.shared import comment_lines, parse_fields, parse_markers

USE = '# [USE_WHEN: "adding paging to a listing command"]\n'
NOT = '# [NOT_WHEN: "capping the page size"]\n'
SHARED = '# [SHARED: check_page topic=paging summary="Validate paging"]\n'
PYTHON = SHARED + USE + NOT + "def check_page(limit: int) -> None: ...\n"


def one(text: str, path: str = "a.py"):
    markers, problems = parse_markers(text, path)
    assert problems == []
    assert len(markers) == 1
    return markers[0]


def problem(text: str, path: str = "a.py") -> tuple[int, str]:
    markers, problems = parse_markers(text, path)
    assert markers == []
    assert len(problems) == 1
    return problems[0].line, problems[0].message


@pytest.mark.contract("CAP-HARN-shared-code#marker-fields")
def test_a_marker_holds_its_fields_and_the_declared_name() -> None:
    marker = one('"""Doc."""\n\n' + PYTHON)
    assert (marker.symbol, marker.topic, marker.kind, marker.summary) == (
        "check_page",
        "paging",
        None,
        "Validate paging",
    )
    assert (marker.use_when, marker.not_when) == ("adding paging to a listing command", "capping the page size")
    assert (marker.line, marker.declared) == (3, "check_page")


@pytest.mark.parametrize(
    ("declaration", "name"),
    [
        ("async def load(x): ...", "load"),
        ("class Reader(Base):", "Reader"),
        ("LIMIT: int = 3", "LIMIT"),
        ("LIMIT = 3", "LIMIT"),
        ("type Names = list[str]", "Names"),
        ("# noqa\n@cache\n@retry(\n    times=3,\n)\ndef load(x): ...", "load"),
        ("if True:", None),
        ("LIMIT == 3", None),
    ],
)
def test_the_python_declaration_below_the_marker_is_identified(declaration: str, name: str | None) -> None:
    assert one(SHARED + USE + NOT + declaration + "\n").declared == name


@pytest.mark.parametrize(
    ("declaration", "name"),
    [
        ("export function UserPicker(props: Props) {", "UserPicker"),
        ("export default async function load() {", "load"),
        ("export const usePeople = () => {", "usePeople"),
        ("export const enum Mode {", "Mode"),
        ("export abstract class Store {", "Store"),
        ("export interface Person {", "Person"),
        ("function* walk() {", "walk"),
        ("export default () => {", None),
        ("export default class extends Base {", None),
    ],
)
def test_the_script_declaration_below_the_marker_is_identified(declaration: str, name: str | None) -> None:
    text = (SHARED + USE + NOT).replace("# [", "// [") + declaration + "\n"
    assert one(text, "ui/a.tsx").declared == name


@pytest.mark.contract("CAP-HARN-shared-code#svelte-marker")
def test_a_svelte_marker_names_its_file() -> None:
    text = "<script>\n" + (SHARED + USE + NOT).replace("# [", "  // [") + "\n  let x = 1\n</script>\n"
    assert one(text, "ui/Picker.svelte").declared == "Picker"


def test_a_language_without_a_pattern_identifies_no_declaration() -> None:
    assert one((SHARED + USE + NOT).replace("# [", "// [") + "func checkPage() {}\n", "a.go").declared is None


@pytest.mark.contract("CAP-HARN-shared-code#marker-lines")
@pytest.mark.contract("CAP-HARN-shared-code#marker-fields")
@pytest.mark.parametrize(
    ("text", "line", "message"),
    [
        (SHARED + USE + "def f(): ...\n", 1, "must follow the SHARED line"),
        (SHARED + NOT + USE + "def f(): ...\n", 1, "must follow the SHARED line"),
        (SHARED + USE + USE + NOT + "def f(): ...\n", 1, "must follow the SHARED line"),
        (SHARED + USE + NOT + NOT + "def f(): ...\n", 1, "must follow the SHARED line"),
        ("x = 1\n" + USE + "def f(): ...\n", 2, "follows no SHARED line"),
        (SHARED.replace("]", "") + USE + NOT + "def f(): ...\n", 1, "does not end with ]"),
        (SHARED + USE.replace("]", "") + NOT + "def f(): ...\n", 1, "does not end with ]"),
        (SHARED.replace("topic", "team") + USE + NOT + "def f(): ...\n", 1, "unknown key team"),
        (SHARED.replace("topic=paging ", "") + USE + NOT + "def f(): ...\n", 1, "needs topic"),
        (SHARED.replace("summary", "topic") + USE + NOT + "def f(): ...\n", 1, "repeats the key topic"),
        (SHARED.replace("check_page ", "") + USE + NOT + "def f(): ...\n", 1, "must start with a name"),
        (SHARED.replace('"Validate paging"', "Validate paging") + USE + NOT + "def f(): ...\n", 1, "unreadable field"),
        (SHARED + "# [USE_WHEN: adding paging]\n" + NOT + "def f(): ...\n", 1, "one JSON string"),
        (SHARED + '# [USE_WHEN: " "]\n' + NOT + "def f(): ...\n", 1, "is empty"),
        (SHARED + USE + NOT + "\ndef f(): ...\n", 1, "directly above"),
        (SHARED + USE + NOT, 1, "directly above"),
    ],
)
def test_a_broken_marker_is_one_problem_and_no_marker(text: str, line: int, message: str) -> None:
    found = problem(text)
    assert found[0] == line
    assert message in found[1]


def test_a_broken_marker_does_not_hide_the_next_one() -> None:
    markers, problems = parse_markers(SHARED + "def f(): ...\n\n\n" + PYTHON, "a.py")
    assert [marker.line for marker in markers] == [5]
    assert [item.line for item in problems] == [1]


def test_a_marker_inside_a_string_or_an_unknown_file_type_is_none() -> None:
    assert parse_markers(f'TEXT = """\n{PYTHON}"""\n', "a.py") == ([], [])
    assert parse_markers(PYTHON, "a.md") == ([], [])


def test_a_python_file_that_does_not_tokenize_still_shows_its_comments() -> None:
    assert comment_lines("# one\nx = (\n", "a.py") == {1: "one"}


def test_a_byte_order_mark_is_no_part_of_the_first_line() -> None:
    assert one("\ufeff" + PYTHON).line == 1


def test_windows_line_endings_are_read() -> None:
    assert one(PYTHON.replace("\n", "\r\n")).declared == "check_page"


def test_values_are_json_strings() -> None:
    name, fields = parse_fields("SEPARATE", r'a/b.py#f reason="says \"no\" [x]"]', frozenset({"reason"}))
    assert (name, fields) == ("a/b.py#f", {"reason": 'says "no" [x]'})
