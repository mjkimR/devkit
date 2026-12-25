"""``RULE-function-copy``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules import RulesRunError, Severity, match_path
from devkit_agt.features.rules.services.testing import check, evaluate, load_rule, opened_files, write_files

RULE = load_rule(__file__)

ORIGINAL = '''import subprocess


def revision(root: str, name: str) -> str:
    """The commit of a name."""
    result: str = subprocess.run(["git", "rev-parse", name], cwd=root, capture_output=True).stdout
    if not result:
        raise ValueError(f"unknown revision {name}")
    return result.strip()
'''
COPY = """import subprocess
from functools import cache


@cache
def _commit(directory, ref):
    output = subprocess.run(["git", "rev-parse", ref], cwd=directory, capture_output=True).stdout
    if not output:
        raise ValueError(f"unknown revision {ref}")
    return output.strip()
"""


def run(root: Path, files: dict[str, str] | None = None, **options) -> list[tuple[str, int, str]]:
    return [(item.file, item.line, item.message) for item in check(RULE, root, files, **options)]


def reason(target: str, text: str = "no common owner") -> str:
    return f'# [SEPARATE: {target} reason="{text}"]\n'


def explained(source: str, comment: str) -> str:
    for start in ("@cache\n", "def "):
        if start in source:
            return source.replace(start, comment + start, 1)
    raise AssertionError(source)


@pytest.mark.contract("CAP-HARN-shared-code#copy-check")
@pytest.mark.contract("CAP-HARN-shared-code#equality")
def test_functions_that_differ_in_names_only_are_reported(tmp_path: Path) -> None:
    found = check(RULE, tmp_path, {"a.py": ORIGINAL, "b.py": COPY})
    assert [(item.file, item.line, item.message) for item in found] == [
        ("a.py", 4, "revision is equal to b.py#_commit"),
        ("b.py", 6, "_commit is equal to a.py#revision"),
    ]
    assert {item.severity for item in found} == {Severity.WARNING}


@pytest.mark.contract("CAP-HARN-shared-code#copy-check")
def test_a_targeted_file_is_compared_with_the_whole_workspace(tmp_path: Path) -> None:
    files = {"a.py": ORIGINAL, "b.py": COPY, "c.py": COPY}
    assert run(tmp_path, files, targets=["b.py"]) == [("b.py", 6, "_commit is equal to a.py#revision, c.py#_commit")]


@pytest.mark.contract("CAP-HARN-shared-code#equality")
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('"rev-parse"', '"rev-list"'),
        ("subprocess.run", "subprocess.call"),
        ("unknown revision", "no such revision"),
        ("(directory, ref)", "(ref, directory)"),
        ("(directory, ref)", "(directory, ref=None)"),
        ("def _commit", "async def _commit"),
        ("output.strip()", "output.strip"),
    ],
)
def test_any_other_difference_makes_two_functions(tmp_path: Path, old: str, new: str) -> None:
    assert old in COPY
    assert run(tmp_path, {"a.py": ORIGINAL, "b.py": COPY.replace(old, new)}) == []


def test_a_global_name_is_no_local_name(tmp_path: Path) -> None:
    body = "def {f}(value):\n    global {g}\n    {g} = value.strip().lower().split(',')\n    return [x.upper() for x in {g} if x]\n"
    assert run(tmp_path, {"a.py": body.format(f="f", g="ONE"), "b.py": body.format(f="f", g="TWO")}) == []


OUTSIDE = (
    "def f(rows):\n    found = {use}(sorted(rows, key={inner}), 3)\n    return [str(row) for row in found if row]\n"
)


@pytest.mark.contract("CAP-HARN-shared-code#equality")
@pytest.mark.parametrize(
    "inner", ["lambda {use}: {use}.id", "[{use} for {use} in rows]", "{{{use}: 1 for {use} in rows}}.get"]
)
def test_a_name_bound_in_a_nested_scope_stays_an_outside_name_around_it(tmp_path: Path, inner: str) -> None:
    files = {f"{use}.py": OUTSIDE.format(use=use, inner=inner.format(use=use)) for use in ("archive", "delete")}
    assert run(tmp_path, files) == []


@pytest.mark.contract("CAP-HARN-shared-code#equality")
@pytest.mark.parametrize(
    ("body", "one", "other", "count"),
    [
        ("class Row:\n        size: {}\n        name = 'row'\n", "int", "str", 0),
        ("class Row:\n        {} = 1\n        name = 'row'\n", "size", "width", 0),
        ("def {0}(x):\n        return x + 1\n    value = {0}(value)\n", "inner", "nested", 2),
        ("import json as {0}\n    value = {0}.loads(value)\n", "j", "codec", 2),
        ("total = 0\n    def add():\n        nonlocal {1}\n        {1} += 1\n    add()\n", "total", "total", 2),
        ("value = [{0} := item for item in value]\n    value.append({0})\n", "last", "final", 2),
        ("for {0} in value:\n        value = {0}\n", "item", "row", 2),
    ],
)
def test_names_are_compared_in_their_scope(tmp_path: Path, body: str, one: str, other: str, count: int) -> None:
    def source(name: str) -> str:
        return f"def f(value):\n    {body.format(name, name)}    return [str(item).strip() for item in value if item]\n"

    assert len(run(tmp_path, {"a.py": source(one), "b.py": source(other)})) == count


def test_a_global_of_a_nested_function_is_an_outside_name(tmp_path: Path) -> None:
    body = "def f(value):\n    {0} = 1\n    def g():\n        global {0}\n        {0} = value.strip().lower()\n    g()\n    return {0} + 1\n"
    assert run(tmp_path, {"a.py": body.format("one"), "b.py": body.format("two")}) == []


def test_names_bound_by_handlers_and_patterns_are_local(tmp_path: Path) -> None:
    body = (
        "def {f}(value):\n    try:\n        match value.load():\n            case [{a}, *{b}]:\n                return {a}, {b}\n"
        "    except OSError as {c}:\n        raise ValueError(str({c})) from {c}\n"
    )
    files = {"a.py": body.format(f="f", a="x", b="y", c="z"), "b.py": body.format(f="g", a="head", b="tail", c="exc")}
    assert len(run(tmp_path, files)) == 2


@pytest.mark.contract("CAP-HARN-shared-code#size-limit")
def test_small_functions_are_ignored(tmp_path: Path) -> None:
    small = "def name(x):\n    return x.name\n"
    assert run(tmp_path, {"a.py": small, "b.py": small}) == []
    assert len(run(tmp_path, settings={"min_nodes": 5})) == 2
    with pytest.raises(RulesRunError):
        run(tmp_path, settings={"min_nodes": 0})


@pytest.mark.contract("CAP-HARN-shared-code#reasoned-copy")
def test_a_reason_on_either_side_covers_the_pair(tmp_path: Path) -> None:
    assert run(tmp_path, {"a.py": explained(ORIGINAL, reason("b.py#_commit")), "b.py": COPY}) == []
    assert run(tmp_path, {"a.py": ORIGINAL, "b.py": explained(COPY, "# note\n" + reason("a.py#revision"))}) == []


@pytest.mark.contract("CAP-HARN-shared-code#reasoned-copy")
def test_a_reason_covers_its_pair_only(tmp_path: Path) -> None:
    files = {"a.py": explained(ORIGINAL, reason("b.py#_commit")), "b.py": COPY, "c.py": COPY}
    assert [message for _, _, message in run(tmp_path, files)] == [
        "revision is equal to c.py#_commit",
        "_commit is equal to c.py#_commit",
        "_commit is equal to a.py#revision, b.py#_commit",
    ]


@pytest.mark.contract("CAP-HARN-shared-code#stale-reason")
@pytest.mark.parametrize(
    ("comment", "message"),
    [
        (reason("gone.py#revision"), "gone.py#revision does not exist"),
        (reason("other.py#other"), "other.py#other is no longer equal"),
        (reason("a.py#revision", " "), "needs reason"),
        (reason("a.py"), "must name <path>#<symbol>"),
        ("# [SEPARATE: a.py#revision\n", "does not end with ]"),
        (reason("a.py#revision") + "\n", "above no top-level function"),
    ],
)
def test_a_reason_that_does_not_apply_is_reported(tmp_path: Path, comment: str, message: str) -> None:
    found = run(tmp_path, {"b.py": explained(COPY, comment), "other.py": "def other(): ...\n"})
    assert [(file, line) for file, line, _ in found] == [("b.py", 5)]
    assert message in found[0][2]


def test_a_reason_names_a_file_that_is_not_compared(tmp_path: Path) -> None:
    files = {"tests/a.py": ORIGINAL, "b.py": explained(COPY, reason("tests/a.py#revision"))}
    assert run(tmp_path, files) == [
        ("b.py", 5, "The SEPARATE comment does not apply: the file of tests/a.py#revision is not compared")
    ]


@pytest.mark.contract("CAP-HARN-shared-code#stale-reason")
def test_a_stale_reason_in_an_untargeted_file_stays_silent(tmp_path: Path) -> None:
    files = {"b.py": explained(COPY, reason("gone.py#revision")), "c.py": "x = 1\n"}
    assert run(tmp_path, files, targets=["c.py"]) == []


def test_functions_that_share_a_name_in_one_file_are_all_compared(tmp_path: Path) -> None:
    other = "\n\ndef revision(value):\n    return value\n"
    assert [file for file, *_ in run(tmp_path, {"a.py": ORIGINAL + other, "b.py": COPY})] == ["a.py", "b.py"]
    assert run(tmp_path, {"a.py": explained(ORIGINAL, reason("b.py#_commit")) + other}) == []


def test_a_linked_file_is_no_copy_of_itself(tmp_path: Path) -> None:
    write_files(tmp_path, {"a.py": ORIGINAL})
    (tmp_path / "b.py").symlink_to("a.py")
    assert run(tmp_path) == []


def test_a_reason_counts_on_the_first_line_after_a_byte_order_mark(tmp_path: Path) -> None:
    body = "def f(value):\n    found = value.strip().lower().split(',')\n    return [item.upper() for item in found if item]\n"
    assert run(tmp_path, {"a.py": "\ufeff" + reason("b.py#f") + body, "b.py": body}) == []


def test_tests_and_unparsable_files_are_left_out(tmp_path: Path) -> None:
    assert run(tmp_path, {"a.py": ORIGINAL, "tests/b.py": COPY, "test_c.py": COPY, "d.py": COPY + "def (:\n"}) == []


def test_facts_survive_the_cache(tmp_path: Path) -> None:
    from devkit_agt.features.rules import WorkspaceCache

    write_files(tmp_path, {"b.py": COPY})
    module = __import__(type(RULE).__module__, fromlist=["FACTS"])
    facts = WorkspaceCache(tmp_path).get_file_facts("b.py", module.FACTS)
    assert module.decode(module.encode(facts)) == facts
    with pytest.raises(ValueError):
        module.decode([["name"]])


def test_inputs_cover_every_file_the_rule_reads(tmp_path: Path) -> None:
    write_files(tmp_path, {"src/a.py": "x = 1\n", "docs/a.md": "# A\n", "web/a.ts": ""})
    assert evaluate(RULE, tmp_path, targets=["docs/a.md"]).skipped == [RULE.id]
    with opened_files(tmp_path) as opened:
        check(RULE, tmp_path)
    inputs = getattr(RULE, "inputs", None) or ()
    assert [name for name in sorted(opened) if not any(match_path(pattern, name) for pattern in inputs)] == []
