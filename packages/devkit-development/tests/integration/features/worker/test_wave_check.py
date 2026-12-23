"""Public CLI contract from a subdirectory, before reconciliation exists."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from devkit_spec.cli import cli

UNIT = "specs/unit"
GRAPH = """## Wave 1
- [ ] [T-01] First
  - **_Boundary**: `src/api`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: check first_
- [ ] [T-02] Second
  - **_Boundary**: `src/reader`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: check second_
"""


@pytest.fixture
def root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / ".devkit").mkdir()
    (tmp_path / UNIT).mkdir(parents=True)
    subdir = tmp_path / "work"
    subdir.mkdir()
    monkeypatch.chdir(subdir)
    return tmp_path


@pytest.mark.parametrize(("text", "expected"), [(GRAPH, "valid"), ("- [ ] Old checklist", "sequential")])
@pytest.mark.parametrize("explicit", [True, False])
def test_mounted_cli_uses_workspace_relative_unit(root: Path, text: str, expected: str, explicit: bool) -> None:
    (root / UNIT / "tasks.md").write_text(text)
    args = ["wave", "check", "--unit", UNIT]
    if explicit:
        args += ["-w", str(root)]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    assert result.stdout == f"[WAVE_CHECK: {expected}]\n" and result.stderr == ""
    result = CliRunner().invoke(cli, [*args, "--format", "json"])
    assert result.exit_code == 0, result.output
    assert result.stdout == f'{{"status":"{expected}"}}\n' and result.stderr == ""


TWO_WAVES = GRAPH.replace("- [ ] [T-02]", "## Wave 2\n- [ ] [T-02]").replace(
    "  - _Exit-Check: check first_\n",
    "  - _Exit-Check: check first_\n  - _Expected-Red: `tests/test_api.py::test_old_api` until T-02_\n",
)


def test_red_handoff_before_the_final_wave_is_valid(root: Path) -> None:
    (root / UNIT / "tasks.md").write_text(TWO_WAVES + "\n## Wave handoffs\n### Wave 1 / attempt 1 — red\n")
    result = CliRunner().invoke(cli, ["wave", "check", "--unit", UNIT])
    assert result.exit_code == 0, result.output
    assert result.stdout == "[WAVE_CHECK: valid]\n" and result.stderr == ""


@pytest.mark.parametrize(
    ("body", "code", "exit_code"),
    [
        (None, "SPEC_WAVE_UNIT_UNREADABLE", 2),
        (b"\xff", "SPEC_WAVE_UNIT_UNREADABLE", 2),
        (b"## Wave 1\n- [ ] partial", "SPEC_WAVE_GRAPH_INVALID", 1),
        (GRAPH.replace("src/api", "../escape").encode(), "SPEC_WAVE_PATH_ESCAPE", 1),
        (GRAPH.replace("src/api", ".devkit").encode(), "SPEC_WAVE_RESERVED_OUTPUT", 1),
        (GRAPH.replace("src/reader", "src/api/reader").encode(), "SPEC_WAVE_OVERLAP", 1),
        # An invalid tail takes precedence over path admission in either execution mode.
        ((GRAPH.replace("src/api", ".devkit") + "## Wave handoffs\n- [ ] bad").encode(), "SPEC_WAVE_GRAPH_INVALID", 1),
        (b"- [ ] legacy\n## Wave handoffs\n## Wave 2", "SPEC_WAVE_GRAPH_INVALID", 1),
        ((TWO_WAVES + "## Wave handoffs\n### Wave 2 / attempt 1 — red\n").encode(), "SPEC_WAVE_GRAPH_INVALID", 1),
        ((GRAPH + "## Wave handoffs\n### Wave 1 / attempt 1 — red\n").encode(), "SPEC_WAVE_GRAPH_INVALID", 1),
        (TWO_WAVES.replace("until T-02_", "until T-01_").encode(), "SPEC_WAVE_GRAPH_INVALID", 1),
    ],
)
def test_cli_failure_routes_one_advisory(root: Path, body: bytes | None, code: str, exit_code: int) -> None:
    if body is not None:
        (root / UNIT / "tasks.md").write_bytes(body)
    args = ["wave", "check", "--unit", UNIT, "--workspace-root", str(root)]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == exit_code
    assert result.stdout == "" and code in result.stderr and "[ACTION]" in result.stderr
    result = CliRunner().invoke(cli, [*args, "--format", "json"])
    assert result.exit_code == exit_code and result.stderr == ""
    payload = json.loads(result.stdout)
    assert list(payload) == ["error"]
    assert payload["error"]["code"] == code
    assert payload["error"]["exit_code"] == exit_code
    assert payload["error"]["advisory"]["fix"]
    assert str(root) not in result.stdout
