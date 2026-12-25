"""AC-10: boundary snapshot records, refusals and repository preservation."""

from __future__ import annotations

import json

import pytest

from .conftest import git, records_dir, repository_state, sha256


@pytest.mark.contract(
    "CAP-DLV-adaptive-kernel#boundary-snapshot",
    "CAP-DLV-adaptive-kernel#repository-preservation",
    "CAP-DLV-adaptive-kernel#literal-scope",
)
def test_snapshot_records_the_worktree_boundary(repo, linked, run):
    (linked / "notes.txt").write_text("dirty\n")
    (linked / "untracked.txt").write_text("new\n")
    (linked / "top.txt").unlink()
    git(linked, "add", "-N", "untracked.txt")
    before = repository_state(repo, linked)

    document = run(
        "snapshot",
        "--task",
        "engine",
        "--scope",
        "src/",
        "--scope",
        "src/a",
        "--scope",
        "src",
        "--commit",
        "--worktree",
        str(linked),
    ).document

    assert repository_state(repo, linked) == before
    record = json.loads((records_dir(repo) / "engine.json").read_text())
    assert document["boundary"] == record
    assert set(record) == {"schema", "task", "worktree", "head", "scope", "commit", "dirty_at_assign", "recorded_at"}
    assert record["schema"] == 1
    assert record["task"] == "engine"
    assert record["worktree"] == str(linked)
    assert record["head"] == git(linked, "rev-parse", "HEAD")
    assert record["scope"] == ["src", "src/a"]
    assert record["commit"] is True
    assert record["dirty_at_assign"] == {
        "notes.txt": sha256("dirty\n"),
        "top.txt": None,
        "untracked.txt": sha256("new\n"),
    }
    assert record["recorded_at"].endswith("Z")
    # Shared by every worktree: the main worktree sees the same record directory.
    assert records_dir(linked) == records_dir(repo)
    assert [path.name for path in records_dir(repo).iterdir()] == ["engine.json"]


def test_snapshot_text_line_and_default_worktree(repo, run):
    out = run("snapshot", "--task", "t1", "--scope", ".", text=True).stdout
    head = git(repo, "rev-parse", "HEAD")
    assert out.splitlines() == [f"[BOUNDARY: t1 scope=. worktree={repo} head={head} commit=no dirty_at_assign=0]"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-snapshot")
def test_second_snapshot_needs_replace(repo, run):
    run("snapshot", "--task", "t1", "--scope", "src")
    path = records_dir(repo) / "t1.json"
    before = path.read_bytes()
    assert run("snapshot", "--task", "t1", "--scope", "top.txt", expected=1).codes() == ["ADAPTIVE_BOUNDARY_EXISTS"]
    assert path.read_bytes() == before
    assert run("snapshot", "--task", "t1", "--scope", "top.txt", "--replace").document["boundary"]["scope"] == [
        "top.txt"
    ]
    assert json.loads(path.read_text())["scope"] == ["top.txt"]
    assert sorted(item.name for item in path.parent.iterdir()) == ["t1.json"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-replace")
def test_replace_keeps_the_fields_the_call_does_not_restate(repo, linked, run):
    """AC-01 regression: a replace run from the main worktree keeps the task worktree and commit authority."""
    (linked / "notes.txt").write_text("dirty\n")
    first = run("snapshot", "--task", "t1", "--scope", "src", "--commit", "--worktree", str(linked)).document
    (linked / "src/a").write_text("task\n")
    git(linked, "commit", "-qam", "task work")

    record = run("snapshot", "--task", "t1", "--scope", "src", "--replace").document["boundary"]

    assert record["worktree"] == str(linked)
    assert record["commit"] is True
    assert record["scope"] == ["src"]
    assert record["head"] == git(linked, "rev-parse", "HEAD")
    assert record["dirty_at_assign"] == first["boundary"]["dirty_at_assign"] == {"notes.txt": sha256("dirty\n")}
    assert json.loads((records_dir(repo) / "t1.json").read_text()) == record


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-replace")
def test_replace_alone_re_records_head_and_keeps_the_rest(repo, linked, run):
    """AC-01: ``--replace`` with no other flag after a commit in the task worktree."""
    (linked / "notes.txt").write_text("dirty\n")
    first = run("snapshot", "--task", "t1", "--scope", "src", "--commit", "--worktree", str(linked)).document
    (linked / "src/a").write_text("task\n")
    git(linked, "commit", "-qm", "task work", "--", "src/a")
    # Uncommitted task work after assignment stays a change: the replace keeps the digests taken at assignment.
    (linked / "notes.txt").write_text("task edit\n")
    (linked / "src/later.txt").write_text("task\n")
    path = records_dir(repo) / "t1.json"
    stale = json.loads(path.read_text())
    stale["recorded_at"] = "2000-01-01T00:00:00Z"
    path.write_text(json.dumps(stale))

    record = run("snapshot", "--task", "t1", "--replace").document["boundary"]

    expected = {**first["boundary"], "head": git(linked, "rev-parse", "HEAD"), "recorded_at": record["recorded_at"]}
    assert record == expected
    assert record["head"] != first["boundary"]["head"]
    assert record["recorded_at"] != "2000-01-01T00:00:00Z"
    assert record["dirty_at_assign"] == {"notes.txt": sha256("dirty\n")}
    assert json.loads(path.read_text()) == record


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-replace")
def test_an_explicit_flag_overrides_the_kept_value(repo, linked, run):
    """AC-02: a restated scope or ``--no-commit`` replaces only that field; ``--worktree`` only the worktree."""
    run("snapshot", "--task", "t1", "--scope", "src", "--commit", "--worktree", str(linked))
    record = run("snapshot", "--task", "t1", "--replace", "--scope", "top.txt", "--no-commit").document["boundary"]
    assert (record["worktree"], record["scope"], record["commit"]) == (str(linked), ["top.txt"], False)

    record = run("snapshot", "--task", "t1", "--replace", "--worktree", str(repo)).document["boundary"]
    assert (record["worktree"], record["scope"], record["commit"]) == (str(repo), ["top.txt"], False)
    assert record["head"] == git(repo, "rev-parse", "HEAD")


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-snapshot", "CAP-DLV-adaptive-kernel#boundary-replace")
@pytest.mark.parametrize("flags", [(), ("--replace",)])
def test_a_first_snapshot_needs_a_scope(repo, run, flags):
    """AC-03: nothing to keep, so a missing scope is an input error and no record is written."""
    assert run("snapshot", "--task", "t1", *flags, expected=2).codes() == ["ARGUMENT_INVALID"]
    assert not records_dir(repo).exists()


@pytest.mark.contract("CAP-DLV-adaptive-kernel#corrupt-record-replace")
def test_replace_of_an_unparseable_record_keeps_nothing_and_warns(repo, linked, run):
    """AC-05: the record is written from the arguments alone, with a warning; without a scope it is refused."""
    directory = records_dir(repo)
    directory.mkdir(parents=True)
    (directory / "t1.json").write_text("{not json")

    refused = run("snapshot", "--task", "t1", "--replace", expected=2)
    assert refused.codes() == ["ARGUMENT_INVALID"]
    assert (directory / "t1.json").read_text() == "{not json"

    outcome = run("snapshot", "--task", "t1", "--replace", "--scope", "src")
    record = outcome.document["boundary"]
    assert (record["worktree"], record["scope"], record["commit"]) == (str(repo), ["src"], False)
    assert outcome.notice_codes() == ["ADAPTIVE_BOUNDARY_RECORD_INVALID"]
    assert "no field was kept" in outcome.document["notices"][0]["message"]
    assert json.loads((directory / "t1.json").read_text()) == record


@pytest.mark.contract("CAP-DLV-adaptive-kernel#literal-scope")
@pytest.mark.parametrize("scope", ["", "  ", "../outside", "/elsewhere"])
def test_empty_or_outside_scope_is_an_input_error(repo, run, scope):
    outcome = run("snapshot", "--task", "t1", "--scope", "src", "--scope", scope, expected=2)
    assert outcome.codes() == ["ARGUMENT_INVALID"]
    assert not records_dir(repo).exists()


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-snapshot", "CAP-DLV-adaptive-kernel#glob-scope")
def test_a_pattern_scope_is_recorded_as_written_in_schema_2(repo, run):
    document = run(
        "snapshot", "--task", "docs-work", "--scope", "docs/decisions/materials/*/status.md", "--scope", "src/"
    ).document
    assert document["boundary"]["scope"] == ["docs/decisions/materials/*/status.md", "src"]
    record = json.loads((records_dir(repo) / "docs-work.json").read_text())
    assert record == document["boundary"]
    assert record["schema"] == 2


@pytest.mark.contract("CAP-DLV-adaptive-kernel#literal-scope")
def test_a_literal_scope_is_recorded_unchanged_in_schema_1(repo, run):
    record = run("snapshot", "--task", "src-work", "--scope", "src/", "--scope", "./lib/a/../b").document["boundary"]
    assert record["scope"] == ["src", "lib/b"]
    assert record["schema"] == 1
    assert set(record) == {"schema", "task", "worktree", "head", "scope", "commit", "dirty_at_assign", "recorded_at"}


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
@pytest.mark.parametrize("scope", ["src/**x", "/abs/*", "../*", "src/./*", "src//*", "src\\*", "a:*", "src/[ab"])
def test_an_invalid_pattern_scope_is_an_input_error(repo, run, scope):
    outcome = run("snapshot", "--task", "t1", "--scope", "src", "--scope", scope, expected=2)
    assert outcome.codes() == ["ARGUMENT_INVALID"]
    assert repr(scope) in outcome.document["error"]["message"]
    assert not records_dir(repo).exists()


@pytest.mark.parametrize("task", ["Upper", "-lead", "a" * 41, "a_b", ""])
def test_malformed_task_id_is_an_input_error(repo, run, task):
    assert run("snapshot", "--task", task, "--scope", "src", expected=2).codes() == ["ARGUMENT_INVALID"]
    assert not records_dir(repo).exists()


def test_worktree_must_be_a_present_worktree_of_the_repository(repo, run, tmp_path):
    other = tmp_path / "plain"
    other.mkdir()
    outcome = run("snapshot", "--task", "t1", "--scope", "src", "--worktree", str(other), expected=2)
    assert outcome.codes() == ["ADAPTIVE_WORKTREE_UNAVAILABLE"]


def test_workspace_outside_git_is_unsupported(run, tmp_path):
    plain = tmp_path / "plain"
    plain.mkdir()
    outcome = run("snapshot", "--task", "t1", "--scope", "src", root=plain, expected=2)
    assert outcome.codes() == ["ADAPTIVE_REPOSITORY_UNSUPPORTED"]
