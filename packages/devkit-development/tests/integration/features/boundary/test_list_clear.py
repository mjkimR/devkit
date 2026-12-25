"""AC-13: listing, clearing and corrupt records; AC-15: approach independence."""

from __future__ import annotations

import pytest

from .conftest import git, records_dir, repository_state


@pytest.fixture
def recorded(repo, linked, run):
    """Two valid records (``main`` in the main worktree, ``linked`` in the linked one) and an unparseable ``broken``."""
    (repo / "notes.txt").write_text("dirty before\n")
    run("snapshot", "--task", "main", "--scope", "src/a")
    run("snapshot", "--task", "linked", "--scope", "src/ab", "--worktree", str(linked), "--commit")
    (records_dir(repo) / "broken.json").write_text("{not json")
    return repo


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-listing", "CAP-DLV-adaptive-kernel#corrupt-record")
def test_list_prints_each_valid_record_and_reports_the_corrupt_one(recorded, linked, run):
    (linked / "src/ab").write_text("changed\n")
    git(linked, "commit", "-qam", "work")
    (linked / "untracked.txt").write_text("u\n")
    before = repository_state(recorded, linked)

    outcome = run("list")

    assert repository_state(recorded, linked) == before
    document = outcome.document
    rows = {item["task"]: item for item in document["boundaries"]}
    assert sorted(rows) == ["linked", "main"]
    assert rows["linked"]["observed"] == {
        "worktree_state": "present",
        "current_head": git(linked, "rev-parse", "HEAD"),
        "commits": 1,
        "dirty": 1,
    }
    # notes.txt was dirty at assignment and is unchanged: not counted.
    assert rows["main"]["observed"]["dirty"] == 0
    assert rows["main"]["observed"]["commits"] == 0
    assert outcome.notice_codes() == ["ADAPTIVE_BOUNDARY_RECORD_INVALID"]
    assert "broken" in document["notices"][0]["message"]

    text = run("list", text=True)
    lines = text.stdout.splitlines()
    assert lines[-1] == "[SUMMARY: boundaries=2]"
    assert lines[0].startswith("[BOUNDARY: linked scope=src/ab ")
    assert "worktree_state=present" in lines[0]
    assert "ADAPTIVE_BOUNDARY_RECORD_INVALID" in text.stderr
    assert not any(word in text.stdout for word in ("alive", "running", "idle", "active"))
    run("list", "--strict", expected=1)


@pytest.mark.contract("CAP-DLV-adaptive-kernel#corrupt-record", "CAP-DLV-adaptive-kernel#glob-scope")
def test_list_reads_both_schemas_and_skips_a_schema_that_does_not_match_its_scope(repo, run):
    run("snapshot", "--task", "literal", "--scope", "src/a")
    run("snapshot", "--task", "pattern", "--scope", "src/*")
    directory = records_dir(repo)
    template = (directory / "literal.json").read_text()
    for task, schema, scope in (("glob-in-one", 1, "src/*"), ("literal-in-two", 2, "src/a"), ("future", 3, "src/a")):
        content = template.replace('"task": "literal"', f'"task": "{task}"').replace(
            '"schema": 1', f'"schema": {schema}'
        )
        (directory / f"{task}.json").write_text(content.replace('"scope": ["src/a"]', f'"scope": ["{scope}"]'))
    outcome = run("list")
    assert sorted(item["task"] for item in outcome.document["boundaries"]) == ["literal", "pattern"]
    assert outcome.notice_codes() == ["ADAPTIVE_BOUNDARY_RECORD_INVALID"] * 3


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-listing")
def test_list_reports_a_missing_worktree(repo, linked, run):
    run("snapshot", "--task", "t1", "--scope", "src", "--worktree", str(linked))
    git(repo, "worktree", "remove", "--force", str(linked))
    row = run("list").document["boundaries"][0]
    assert row["observed"] == {"worktree_state": "missing", "current_head": None, "commits": None, "dirty": None}


@pytest.mark.contract("CAP-DLV-adaptive-kernel#corrupt-record", "CAP-DLV-adaptive-kernel#scope-overlap")
def test_check_and_audit_continue_past_the_corrupt_record(recorded, run):
    run("snapshot", "--task", "whole", "--scope", ".")
    outcome = run("check", expected=1)
    assert outcome.codes() == ["ADAPTIVE_SCOPE_OVERLAP"]
    assert outcome.notice_codes() == ["ADAPTIVE_BOUNDARY_RECORD_INVALID"]
    audit = run("audit", "--task", "main")
    assert audit.document["findings"] == []
    assert audit.notice_codes() == ["ADAPTIVE_BOUNDARY_RECORD_INVALID"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#corrupt-record")
@pytest.mark.parametrize(
    "content",
    [
        "{not json",
        "[]",
        '{"schema": 2}',
        '{"schema": 1, "task": "other", "worktree": "/w", "head": "' + "1" * 40 + '", "scope": ["."], '
        '"commit": false, "dirty_at_assign": {}, "recorded_at": "2026-12-10T09:00:00Z"}',
    ],
)
def test_audit_of_the_corrupt_task_itself_exits_1(repo, run, content):
    records_dir(repo).mkdir(parents=True)
    (records_dir(repo) / "broken.json").write_text(content)
    outcome = run("audit", "--task", "broken", expected=1)
    assert outcome.codes() == ["ADAPTIVE_BOUNDARY_RECORD_INVALID"]
    assert "broken" in outcome.document["error"]["message"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-listing", "CAP-DLV-adaptive-kernel#corrupt-record")
def test_clear_removes_exactly_one_record(recorded, linked, run):
    before = repository_state(recorded, linked)
    assert run("clear", "--task", "main").document["cleared"] == "main"
    assert sorted(path.name for path in records_dir(recorded).iterdir()) == ["broken.json", "linked.json"]
    assert run("clear", "--task", "main", expected=1).codes() == ["ADAPTIVE_BOUNDARY_UNKNOWN"]
    cleared = run("clear", "--task", "broken")
    assert cleared.notice_codes() == ["ADAPTIVE_BOUNDARY_RECORD_INVALID"]
    assert sorted(path.name for path in records_dir(recorded).iterdir()) == ["linked.json"]
    assert run("clear", "--task", "linked", text=True).stdout.splitlines() == ["[CLEARED: linked]"]
    assert repository_state(recorded, linked) == before


@pytest.mark.contract(
    "CAP-DLV-adaptive-kernel#approach-independence", "CAP-DLV-adaptive-kernel#repository-preservation"
)
@pytest.mark.parametrize("approach", [None, "sdd", "invalid-approach"])
def test_commands_neither_read_the_approach_nor_change_the_repository(repo, linked, run, approach):
    if approach is not None:
        (repo / ".devkit").mkdir()
        (repo / ".devkit/config.toml").write_text(f'[development]\napproach = "{approach}"\n')
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "config")
    (repo / "src/a").write_text("dirty\n")
    (repo / "staged.txt").write_text("s\n")
    git(repo, "add", "staged.txt")
    (repo / "untracked.txt").write_text("u\n")
    before = repository_state(repo, linked)
    run("snapshot", "--task", "t1", "--scope", "src")
    run("snapshot", "--task", "t2", "--scope", "src", "--worktree", str(linked))
    run("snapshot", "--task", "t3", "--scope", "src")
    run("check", expected=1)
    # Every path was dirty at assignment and is unchanged: nothing to report.
    assert run("audit", "--task", "t1").document["findings"] == []
    assert run("audit", "--task", "t2").document["findings"] == []
    run("list")
    run("clear", "--task", "t1")
    assert repository_state(repo, linked) == before


@pytest.mark.contract("CAP-DLV-adaptive-kernel#corrupt-record")
def test_a_record_named_by_no_task_id_is_fixed_by_removing_its_file(recorded, run):
    bad = records_dir(recorded) / "Bad.json"
    bad.write_text("{}\n")
    notices = {notice["message"]: notice for notice in run("list").document["notices"]}
    (notice,) = (value for message, value in notices.items() if "Bad" in message)
    assert notice["code"] == "ADAPTIVE_BOUNDARY_RECORD_INVALID"
    assert str(bad) in notice["advisory"]["fix"]
    assert "clear --task" not in notice["advisory"]["fix"]
    (broken,) = (value for message, value in notices.items() if "broken" in message)
    assert "clear --task broken" in broken["advisory"]["fix"]
