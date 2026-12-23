"""Graph and restart readers share the checklist scanner's active Markdown."""

import pytest

from devkit_spec.base.errors import WaveGraphInvalidError
from devkit_spec.features.entrypoints.repositories.bundle import parse_wave_handoffs, task_prose


def test_task_prefix_and_handoffs_ignore_inactive_markers() -> None:
    prefix = """---
example: |
  ## Wave handoffs
---
```md
## Wave handoffs
```
<!--
## Wave handoffs
-->
## Wave 1
- [ ] [T-01] Edit
"""
    first = """### Wave 1 / attempt 1 — held
1. Code needs repair.
```md
- [x] [T-01] Example
## Wave handoffs
### Wave 1 / attempt 2 — green
```
<!--
### Wave 1 / attempt 2 — green
-->"""
    second = "### Wave 1 / attempt 2 — green\n1. Checks passed."
    parent = prefix + "## Wave handoffs\n" + first + "\n"
    text = parent + "\n" + second + "\n"
    assert [line.text for line in task_prose(text) if line.text.strip()] == ["## Wave 1", "- [ ] [T-01] Edit"]
    entries = parse_wave_handoffs(text, {1})
    assert [(entry.wave, entry.attempt, entry.status) for entry in entries] == [(1, 1, "held"), (1, 2, "green")]
    assert [entry.content for entry in entries] == [first, second]
    assert parse_wave_handoffs(parent, {1}) == entries[:1]


@pytest.mark.parametrize(
    "tail",
    [
        "- [ ] task",
        "1. Changes\n   * [X] nested task",
        "## Wave 2",
        "## Wave handoffs",
        "### Wave 1 / attempt 1 — pending",
        " ### Wave 1 / attempt 1 — green",
        "### Wave 1 / attempt 0 — held",
        "### Wave 0 / attempt 1 — held",
        "### Wave 3 / attempt 1 — held",
        "### Wave 1 / attempt 1 — held\n### Wave 1 / attempt 1 — green",
        "### Wave 1 / attempt 3 — green\n### Wave 1 / attempt 2 — green",
    ],
)
def test_invalid_tail_refused(tail: str) -> None:
    with pytest.raises(WaveGraphInvalidError):
        parse_wave_handoffs("## Wave handoffs\n" + tail, {1, 2})


def test_sequential_handoff_section_validates_through_eof() -> None:
    prefix = "- [ ] legacy\n## Wave handoffs\n"
    assert parse_wave_handoffs(prefix + "```\n- [ ] quoted\n```\n", set()) == ()
    for active in ["- [ ] unquoted", "### Wave 1 / attempt 1 — green"]:
        with pytest.raises(WaveGraphInvalidError):
            parse_wave_handoffs(prefix + active, set())


@pytest.mark.parametrize(("prefix", "waves"), [("- [ ] legacy", set()), ("## Wave 1\n- [ ] [T-01] task", {1})])
@pytest.mark.parametrize("heading", [" ## Wave 2", "  ## Wave handoffs", "   ## Wave 2"])
def test_active_indented_wave_heading_after_handoffs_is_refused(prefix: str, waves: set[int], heading: str) -> None:
    with pytest.raises(WaveGraphInvalidError) as error:
        parse_wave_handoffs(f"{prefix}\n## Wave handoffs\n{heading}", waves)
    assert error.value.code == "SPEC_WAVE_GRAPH_INVALID"


def test_indented_handoff_delimiter_and_code_examples_do_not_open_sections() -> None:
    text = """   ## Wave handoffs
- [ ] legacy
## Wave handoffs

    ## Wave 2
```md
   ## Wave handoffs
```
<!--
  ## Wave 3
-->
"""
    assert [line.task.title for line in task_prose(text) if line.task] == ["legacy"]
    assert parse_wave_handoffs(text, set()) == ()


def test_attempt_order_is_per_wave() -> None:
    text = """## Wave handoffs
### Wave 1 / attempt 2 — green
### Wave 2 / attempt 1 — green
### Wave 1 / attempt 3 — green
"""
    assert [entry.wave for entry in parse_wave_handoffs(text, {1, 2})] == [1, 2, 1]


def test_red_attempt_before_the_final_wave_is_read() -> None:
    text = "## Wave handoffs\n### Wave 1 / attempt 1 — red\n4. `tests/test_reader.py::test_old_api` until T-02.\n"
    assert [(entry.wave, entry.attempt, entry.status) for entry in parse_wave_handoffs(text, {1, 2})] == [(1, 1, "red")]


@pytest.mark.parametrize(("waves", "final"), [({1, 2}, 2), ({1}, 1)])
def test_red_attempt_on_the_final_declared_wave_is_refused(waves: set[int], final: int) -> None:
    text = f"## Wave handoffs\n### Wave {final} / attempt 1 — red\n"
    with pytest.raises(WaveGraphInvalidError) as error:
        parse_wave_handoffs(text, waves)
    assert error.value.code == "SPEC_WAVE_GRAPH_INVALID"
    assert "line 2: red attempt on the final declared wave" in error.value.message
