"""Extension notes are additive to the established boundary parser."""

import pytest

from devkit_spec.features.entrypoints.repositories.bundle import parse_acceptance_ids, parse_boundaries


@pytest.mark.contract("CAP-TRACE-code-entrypoints#code-side")
def test_annotation_preserves_values_and_scanner_ordinals() -> None:
    text = """---
example: '- [ ] skipped'
---
<!-- - [ ] skipped -->
```markdown
- [ ] skipped
```
- [ ] **Task 1**: Implement
  - **_Boundary**: `src/a.py` (existing note),
    `src/b.py` (scope extension: shares parsing: AC-01, AC-02), `tests/` (sync output)
  - _Requirements: AC-01, AC-02_
- [x] **Task 2**: Other
  - **_Boundary**: **src/c.py**
"""
    first, second = parse_boundaries(text)
    assert first.index == 1 and second.index == 2
    assert first.values == ["src/a.py", "src/b.py", "tests/"]
    assert first.requirements == ["AC-01", "AC-02"]
    assert [(e.path, e.reason) for e in first.extensions] == [("src/b.py", "shares parsing: AC-01, AC-02")]
    assert not first.annotation_errors
    assert second.values == ["src/c.py"] and not second.extensions


@pytest.mark.parametrize(
    ("note", "error"),
    [
        ("(scope extension: )", "Expected an exact path and one nonempty reason without parentheses"),
        ("(scope extension: nested (why))", "Expected an exact path and one nonempty reason without parentheses"),
        ("(scope extension: unclosed", "Unclosed scope extension annotation"),
    ],
)
def test_invalid_note_is_exposed_for_inspection(note: str, error: str) -> None:
    task = parse_boundaries(f"- [ ] task\n  - **_Boundary**: `src/x.py` {note}\n")[0]
    assert task.values == ["src/x.py"]
    assert not task.extensions
    assert task.annotation_errors == [error]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#code-side")
def test_legacy_multiline_note_with_nested_call_backticks_and_commas() -> None:
    # FB-entrypoints-derive-boundary-annotations: prose must not become a bogus path.
    text = """- [ ] task
  - **_Boundary**: `a/b.py`,
    `c/d.py` (its fixture asserts `ContextResult.to_dict()` shape, so it gains keys),
    plain/e.py (legacy note), `f/g.py`
"""
    task = parse_boundaries(text)[0]
    assert task.values == ["a/b.py", "c/d.py", "plain/e.py", "f/g.py"]
    assert not task.extensions and not task.annotation_errors


def test_acceptance_ids_ignore_examples_and_require_bracketed_heading_ids() -> None:
    assert parse_acceptance_ids("""### [AC-01] real
```markdown
### [AC-02] example
```
<!--
### [AC-03] comment
-->
### AC-04 informal
""") == {"AC-01"}


def test_handoff_cutoff_keeps_legacy_ordinals_extensions_requirements_and_continuations() -> None:
    prefix = """- [ ] First
  - **_Boundary**: `first`
   ## Wave handoffs
<!--
## Wave handoffs
-->
```md
## Wave handoffs
```
- [x] Second
  - _Requirements: AC-02_
  - **_Boundary**: `second`,
    `extra` (scope extension: AC-02 follow-up)
"""
    tail = """## Wave handoffs
  - **_Boundary**: `unowned`
  - _Requirements: AC-09_
- [ ] Quoted incorrectly
  - **_Boundary**: `another`
"""
    expected = parse_boundaries(prefix)
    assert [(task.index, task.title) for task in expected] == [(1, "First"), (2, "Second")]
    assert expected[1].values == ["second", "extra"]
    assert expected[1].requirements == ["AC-02"]
    assert expected[1].extensions[0].reason == "AC-02 follow-up"
    assert parse_boundaries(prefix + tail) == expected


def test_wave_literals_keep_punctuation_in_scope_and_extension_evidence() -> None:
    prefix = "- [ ] Task\n  - **_Boundary**: `src/(web)/a,b` (scope extension: fixture), src/a(b).py"
    legacy = parse_boundaries(prefix)[0]
    assert legacy.values == ["src//a", "b", "src/a.py"]
    task = parse_boundaries("## Wave 1\n" + prefix)[0]
    assert task.values == ["src/(web)/a,b", "src/a(b).py"]
    assert [(e.path, e.reason) for e in task.extensions] == [("src/(web)/a,b", "fixture")]
