"""The graph opts in as a whole and validates tasks before checking destinations."""

import pytest

from devkit_spec.base.errors import WaveGraphInvalidError
from devkit_spec.features.worker.services.wave_graph import wave_declarations

FIRST = """- [ ] [T-01] Interface
  - **_Boundary**: `src/interface`,
    `tests/interface` (scope extension: verify interface)
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: check interface_
  - _Exit-Check: check consumers_
"""
SECOND = """- [x] [T-02] Consumer
  - **_Boundary**: `src/consumer`
  - _Requirements: AC-02_
  - _Depends-On: T-01_
  - _Exit-Check: check consumer_
"""
GRAPH = "## Wave 1\n" + FIRST + "## Wave 2\n" + SECOND


def test_declarations_follow_task_and_path_order() -> None:
    assert wave_declarations(GRAPH) == [
        (1, "T-01", "src/interface"),
        (1, "T-01", "tests/interface"),
        (2, "T-02", "src/consumer"),
    ]


def test_graph_admits_the_actual_quoted_path() -> None:
    declarations = wave_declarations(GRAPH.replace("`src/interface`", "`src/(web)/foo,bar`"))
    assert declarations is not None and declarations[0] == (1, "T-01", "src/(web)/foo,bar")


@pytest.mark.parametrize(
    ("fields", "first"),
    [
        ("  - _Depends-On: T-99_\n  - **_Boundary**: file,", "T-99"),
        ("  - **_Boundary**: file,\n  - _Depends-On: T-99_", "boundary"),
    ],
)
def test_first_invalid_field_follows_source_order(fields: str, first: str) -> None:
    text = "## Wave 1\n- [ ] [T-01] Task\n  - **_Boundary**: valid\n" + fields
    with pytest.raises(WaveGraphInvalidError) as error:
        wave_declarations(text)
    assert error.value.code == "SPEC_WAVE_GRAPH_INVALID"
    assert "line 4" in error.value.message and first in error.value.message


@pytest.mark.parametrize(
    "text",
    [
        "- [x] legacy\n",
        "---\nexample: |\n  ## Wave 5\n---\n- [ ] legacy\n",
        "- [ ] legacy\n```md\n## Wave 2\n- [ ] [T-01] demo\n```",
        "<!--\n## Wave 3\n  - _Depends-On: T-99_\n-->",
        "- [ ] legacy\n  - _Requirements: AC-01_\n  - **_Boundary**: .devkit",
    ],
)
def test_unmarked_lists_remain_sequential(text: str) -> None:
    assert wave_declarations(text) is None


@pytest.mark.parametrize(
    "text",
    [
        FIRST,
        "## Wave 1\n",
        "## Wave 1\n## Wave 2\n" + SECOND.replace("T-01_", "none_"),
        "- [ ] legacy\n" + GRAPH,
        "- [ ] partial\n  - _Exit-Check: check_",
        "- [ ] partial\n  - _Depends-On: none_",
        GRAPH.replace("Wave 2", "Wave 3"),
        GRAPH.replace("Wave 1", "Wave first"),
        GRAPH.replace("[T-01]", "[T-1]"),
        GRAPH.replace("[T-01]", "[T-01] [T-03]"),
        GRAPH.replace("[T-02]", "[T-01]"),
        GRAPH.replace("## Wave 2", "## Other section"),
        GRAPH.replace("  - _Requirements: AC-01, AC-02_", "    - _Requirements: AC-01_"),
        GRAPH.replace("AC-01, AC-02_", "AC-01, unknown_"),
        GRAPH.replace("AC-01, AC-02_", "AC-01"),
        GRAPH.replace("  - _Depends-On: none_\n", ""),
        GRAPH.replace("  - _Depends-On: none_", "Detached prose\n  - _Depends-On: none_"),
        GRAPH.replace("  - _Depends-On: none_", "  - _Depends-On: none_\n  - _Depends-On: none_"),
        GRAPH.replace("  - _Exit-Check: check consumer_", "  - _Exit-Check: _"),
        GRAPH.replace("**_Boundary**: `src/consumer`", "**_Boundary**: "),
        GRAPH.replace("  - _Depends-On: T-01_", "  - _Boundary `extra`\n  - _Depends-On: T-01_"),
        GRAPH.replace("T-01_\n", "T-99_\n"),
        GRAPH.replace("T-01_\n", "T-01, T-01_\n"),
        GRAPH.replace("T-01_\n", "T-02_\n"),
        GRAPH.replace("none_\n", "T-02_\n"),  # cycle through the later consumer
        GRAPH.replace("## Wave 2\n", ""),  # same-wave dependency
        GRAPH + "## Wave handoffs\n- [ ] injected",
    ],
)
def test_partial_or_invalid_graph_is_refused(text: str) -> None:
    with pytest.raises(WaveGraphInvalidError):
        wave_declarations(text)


RED = "  - _Expected-Red: `tests/test_reader.py::test_old_api` until T-02_\n"
CLEARS_LATER = GRAPH.replace("  - _Depends-On: none_\n", "  - _Depends-On: none_\n" + RED)


@pytest.mark.parametrize(
    "text",
    [
        CLEARS_LATER,
        CLEARS_LATER.replace("`tests/test_reader.py::test_old_api`", "`tests/a.py::test_a`, `tests/b.py::test_b`"),
    ],
)
def test_expected_red_cleared_by_a_later_wave_task_is_admitted(text: str) -> None:
    assert wave_declarations(text) == wave_declarations(GRAPH)


@pytest.mark.parametrize(
    "text",
    [
        CLEARS_LATER.replace("until T-02_", "until T-99_"),  # undeclared clearing task
        CLEARS_LATER.replace("until T-02_", "until T-01_"),  # same wave
        CLEARS_LATER.replace("## Wave 2\n", "").replace("T-01_\n", "none_\n"),  # clearing task in the same wave
        GRAPH + RED.replace("T-02", "T-01"),  # clearing task in an earlier wave
        CLEARS_LATER.replace(RED, RED + RED),  # duplicate
        CLEARS_LATER.replace("`tests/test_reader.py::test_old_api`", "tests/test_reader.py::test_old_api"),
        CLEARS_LATER.replace("`tests/test_reader.py::test_old_api` until", "until"),
        CLEARS_LATER.replace(" until T-02_", "_"),
        CLEARS_LATER.replace("`tests/test_reader.py::test_old_api` until T-02", ""),
        CLEARS_LATER.replace("until T-02_", "until T-02"),
        CLEARS_LATER.replace(RED, "  " + RED),  # not a direct child
        "- [ ] legacy\n" + RED,  # the field opts a checklist into wave validation
    ],
)
def test_invalid_expected_red_is_refused(text: str) -> None:
    with pytest.raises(WaveGraphInvalidError) as error:
        wave_declarations(text)
    assert error.value.code == "SPEC_WAVE_GRAPH_INVALID"
