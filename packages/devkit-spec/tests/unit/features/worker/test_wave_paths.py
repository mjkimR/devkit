"""The wave checker compares canonical components, in stable validation order."""

from pathlib import Path

import pytest

from devkit_spec.base.errors import WaveOverlapError, WavePathEscapeError, WaveReservedOutputError
from devkit_spec.features.worker.services.wave_paths import check_wave_paths

UNIT = Path("specs/current")


@pytest.mark.parametrize("path", [".", "specs", "specs/current", "specs/current/tasks.md", "specs/current/envelopes/"])
def test_unit_and_enclosing_directories_are_reserved(tmp_path: Path, path: str) -> None:
    with pytest.raises(WaveReservedOutputError) as caught:
        check_wave_paths(tmp_path, UNIT, [(1, "T-01", path)])
    assert path in caught.value.message
    assert "T-01" in caught.value.message
    assert caught.value.code == "SPEC_WAVE_RESERVED_OUTPUT"
    assert int(caught.value.exit_code) == 1
    assert caught.value.fix and "orchestrator" in caught.value.fix


@pytest.mark.parametrize("name", [".devkit", ".claude", ".codex", ".agents", "AGENTS.md", "CLAUDE.md"])
def test_reserved_roots_and_descendants(tmp_path: Path, name: str) -> None:
    if name.endswith(".md"):
        (tmp_path / name).touch()
    for path in (name, f"{name}/child"):
        with pytest.raises(WaveReservedOutputError) as caught:
            check_wave_paths(tmp_path, UNIT, [(2, "T-02", path)])
        assert name in caught.value.message


@pytest.mark.parametrize("reverse", [True, False])
@pytest.mark.parametrize("child", ["src/api", "src/api/reader.py"])
def test_equal_and_nested_assignments_in_either_order(tmp_path: Path, child: str, reverse: bool) -> None:
    paths = [(1, "T-01", "src/api"), (1, "T-02", child)]
    with pytest.raises(WaveOverlapError) as caught:
        check_wave_paths(tmp_path, UNIT, reversed(paths) if reverse else paths)
    for label in ("T-01", "T-02", "src/api", child):
        assert label in caught.value.message
    assert caught.value.code == "SPEC_WAVE_OVERLAP"
    assert int(caught.value.exit_code) == 1
    assert caught.value.fix and "dependency" in caught.value.fix


def test_sibling_prefixes_same_task_and_different_waves(tmp_path: Path) -> None:
    check_wave_paths(
        tmp_path,
        UNIT,
        [(1, "T-01", "src/api"), (1, "T-01", "src/api/read"), (1, "T-02", "src/api2"), (2, "T-03", "src/")],
    )


def test_symlinked_existing_ancestor_of_uncreated_paths(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "alias").symlink_to("src", target_is_directory=True)
    with pytest.raises(WaveOverlapError) as caught:
        check_wave_paths(tmp_path, UNIT, [(1, "T-01", "alias/new/sub.py"), (1, "T-02", "src/new")])
    assert "src/new/sub.py" in caught.value.message


def test_alias_into_reservation_and_reserved_directory_symlink(tmp_path: Path) -> None:
    (tmp_path / UNIT).mkdir(parents=True)
    (tmp_path / "alias").symlink_to(UNIT, target_is_directory=True)
    (tmp_path / "state").mkdir()
    (tmp_path / ".devkit").symlink_to("state", target_is_directory=True)
    for path, reservation in (("alias/new", "specs/current"), ("state/new", ".devkit")):
        with pytest.raises(WaveReservedOutputError) as caught:
            check_wave_paths(tmp_path, tmp_path / UNIT, [(1, "T-01", path)])
        assert reservation in caught.value.message


@pytest.mark.parametrize(
    "path", ["../outside", "/absolute", "C:/drive", "glob/*", "file?.py", "src/[ab]", "a\\b", "nul\x00byte", ""]
)
def test_refuse_escaping_or_ambiguous_declarations(tmp_path: Path, path: str) -> None:
    with pytest.raises(WavePathEscapeError) as caught:
        check_wave_paths(tmp_path, UNIT, [(1, "T-02", path)])
    assert "T-02" in caught.value.message and repr(path) in caught.value.message
    assert caught.value.code == "SPEC_WAVE_PATH_ESCAPE"
    assert int(caught.value.exit_code) == 1
    assert caught.value.fix and "resolvable literal path" in caught.value.fix


def test_refuse_unresolvable_existing_ancestors(tmp_path: Path) -> None:
    (tmp_path / "file").touch()
    (tmp_path / "outside").symlink_to(tmp_path.parent, target_is_directory=True)
    (tmp_path / "loop").symlink_to("loop")
    (tmp_path / "broken").symlink_to("absent")
    for path in ("file/new", "outside/new", "loop/new", "broken/new"):
        with pytest.raises(WavePathEscapeError, match="T-01"):
            check_wave_paths(tmp_path, UNIT, [(1, "T-01", path)])


def test_first_defect_by_phase_then_declaration(tmp_path: Path) -> None:
    overlap = [(1, "T-01", "a"), (1, "T-02", "a/b"), (1, "T-03", "a/b/c")]
    reserved = [(2, "T-04", ".codex"), (2, "T-05", ".agents")]
    invalid = [(3, "T-06", "../escape"), (3, "T-07", "../another")]
    with pytest.raises(WavePathEscapeError, match="T-06"):
        check_wave_paths(tmp_path, UNIT, overlap + reserved + invalid)
    with pytest.raises(WaveReservedOutputError, match="T-04"):
        check_wave_paths(tmp_path, UNIT, overlap + reserved)
    with pytest.raises(WaveOverlapError) as caught:
        check_wave_paths(tmp_path, UNIT, overlap)
    assert "T-01" in caught.value.message and "T-02" in caught.value.message and "T-03" not in caught.value.message


def test_new_destinations_follow_workspace_case_semantics(tmp_path: Path) -> None:
    unit = tmp_path / UNIT
    unit.mkdir(parents=True)
    (unit / "tasks.md").touch()
    paths = [(1, "T-01", "src/consumer"), (1, "T-02", "src/CONSUMER/new")]
    if (unit / "TASKS.MD").exists():
        with pytest.raises(WaveOverlapError):
            check_wave_paths(tmp_path, unit, paths)
        with pytest.raises(WaveReservedOutputError):
            check_wave_paths(tmp_path, unit, [(1, "T-01", ".DEVKIT/new")])
    else:
        check_wave_paths(tmp_path, unit, paths)
        check_wave_paths(tmp_path, unit, [(1, "T-01", ".DEVKIT/new")])


@pytest.mark.parametrize("record", [UNIT / "tasks.md", UNIT / "reconcile.md"])
def test_backing_file_of_reserved_unit_record_is_reserved(tmp_path: Path, record: Path) -> None:
    backing = tmp_path / "storage" / "record"
    backing.parent.mkdir()
    backing.write_text("retained", encoding="utf-8")
    link = tmp_path / record
    link.parent.mkdir(parents=True)
    link.symlink_to(backing)
    for boundary in ("storage/record", "storage", record.as_posix()):
        with pytest.raises(WaveReservedOutputError) as caught:
            check_wave_paths(tmp_path, UNIT, [(1, "T-01", boundary)])
        assert boundary in caught.value.message
    check_wave_paths(tmp_path, UNIT, [(1, "T-01", "storage/other")])


def test_backing_directory_of_unit_envelopes_is_reserved(tmp_path: Path) -> None:
    unit = tmp_path / UNIT
    unit.mkdir(parents=True)
    (tmp_path / "journal").mkdir()
    (unit / "envelopes").symlink_to(tmp_path / "journal", target_is_directory=True)
    with pytest.raises(WaveReservedOutputError, match="envelopes"):
        check_wave_paths(tmp_path, UNIT, [(1, "T-01", "journal/new")])
    check_wave_paths(tmp_path, UNIT, [(1, "T-01", "ordinary")])


def test_literal_inside_managed_tree_stays_reserved_when_link_points_out(tmp_path: Path) -> None:
    (tmp_path / ".agents").mkdir()
    (tmp_path / "src").mkdir()
    (tmp_path / ".agents/exported").symlink_to(tmp_path / "src", target_is_directory=True)
    with pytest.raises(WaveReservedOutputError, match=r"\.agents"):
        check_wave_paths(tmp_path, UNIT, [(1, "T-01", ".agents/exported/foo")])


@pytest.mark.parametrize("record", [UNIT / "reconcile.md", UNIT / "envelopes", Path(".agents")])
def test_unresolvable_optional_reservation_only_blocks_affected_declarations(tmp_path: Path, record: Path) -> None:
    unit = tmp_path / UNIT
    unit.mkdir(parents=True)
    (unit / "tasks.md").touch()
    (tmp_path / record).symlink_to(record.name)
    check_wave_paths(tmp_path, UNIT, [(1, "T-01", "src/valid")])
    crossing = (1, "T-02", (record / "child").as_posix())
    escaping = (1, "T-03", "../escape")
    for declarations in ([crossing, escaping], [escaping, crossing]):
        with pytest.raises(WavePathEscapeError) as caught:
            check_wave_paths(tmp_path, UNIT, declarations)
        assert declarations[0][1] in caught.value.message
        assert declarations[0][2] in caught.value.message


@pytest.mark.parametrize("first_component", ["regular", "missing"])
def test_invalid_link_traversal_cannot_reserve_normalized_destination(tmp_path: Path, first_component: str) -> None:
    unit = tmp_path / UNIT
    unit.mkdir(parents=True)
    (unit / "tasks.md").touch()
    (tmp_path / "regular").touch()
    (tmp_path / "packages").mkdir()
    broken = tmp_path / "broken"
    broken.symlink_to(f"{first_component}/../packages")
    (unit / "reconcile.md").symlink_to(broken)
    with pytest.raises((FileNotFoundError, NotADirectoryError)):
        broken.stat()

    check_wave_paths(tmp_path, UNIT, [(1, "T-01", "packages/new")])
    for literal in ("broken", "broken/new", (UNIT / "reconcile.md").as_posix()):
        with pytest.raises(WavePathEscapeError) as caught:
            check_wave_paths(tmp_path, UNIT, [(1, "T-01", literal), (1, "T-02", "../escape")])
        assert "T-01" in caught.value.message and literal in caught.value.message
