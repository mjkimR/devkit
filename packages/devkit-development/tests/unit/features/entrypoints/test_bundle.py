from __future__ import annotations

import pytest

from devkit_spec.features.entrypoints import classify_boundary, parse_boundaries


@pytest.mark.contract("CAP-TRACE-code-entrypoints#code-side")
def test_parse_boundaries_keeps_globs_and_strips_only_wrapping_bold() -> None:
    tasks = parse_boundaries("- [ ] t\n  - **_Boundary**: **src/a/**, src/**, `src/b/` (note), **src/c/**, N/A\n")
    assert [task.values for task in tasks] == [["src/a/", "src/**", "src/b/", "src/c/", "N/A"]]
    assert classify_boundary("src/**") == (None, "invalid-path")
    before = parse_boundaries("_Boundary: src/x\n- [ ] t\n")
    assert [(task.index, task.values) for task in before] == [(0, ["src/x"]), (1, [])]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#code-side")
def test_indented_continuation_lines_join_the_boundary() -> None:
    # AC-01: the value continues on lines indented deeper than its label line.
    wrapped = "- [ ] t\n  - **_Boundary**: src/a.py,\n    src/b.py,\n    src/c.py\n  - _Requirements: AC-01_\n"
    assert [task.values for task in parse_boundaries(wrapped)] == [["src/a.py", "src/b.py", "src/c.py"]]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#code-side")
def test_a_boundary_ends_at_a_list_item_blank_line_fence_or_shallower_line() -> None:
    # AC-02
    text = (
        "- [ ] one\n  - _Boundary: src/a.py\n    - _Requirements: AC-01_\n"
        "- [ ] two\n  - _Boundary: src/b.py\n\n    src/not-b.py\n"
        "- [ ] three\n  - _Boundary: src/c.py\n  src/not-c.py\n"
        "- [ ] four\n  - _Boundary: src/d.py\n    ```\n    src/not-d.py\n    ```\n"
        "- [ ] five\n  - _Boundary: src/e.py\n    1. step one\n"
        "- [ ] six\n  - _Boundary: src/f.py,\n    _Boundary: src/g.py\n"
    )
    # A deeper _Boundary line opens a boundary of its own (same task), never a continuation.
    assert [task.values for task in parse_boundaries(text)] == [
        ["src/a.py"],
        ["src/b.py"],
        ["src/c.py"],
        ["src/d.py"],
        ["src/e.py"],
        ["src/f.py", "src/g.py"],
    ]


def test_a_fence_closes_only_on_its_own_marker_of_at_least_its_length() -> None:
    text = (
        "````\n```\n_Boundary: src/inside-a.py\n````\n"
        "~~~\n```\n_Boundary: src/inside-b.py\n~~~\n"
        "- [ ] one\n  - _Boundary: src/a.py\n"
    )
    assert [task.values for task in parse_boundaries(text)] == [["src/a.py"]]


def test_notes_with_commas_are_removed_before_splitting() -> None:
    assert parse_boundaries("- [ ] t\n  - _Boundary: src/a.py (new, tests), src/b.py\n")[0].values == [
        "src/a.py",
        "src/b.py",
    ]
