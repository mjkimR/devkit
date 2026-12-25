"""AC-12: boundary audit findings, the hub-only prefixes of the extensions and the task changes plan reads."""

from __future__ import annotations

import pytest

from devkit_adaptive.features.boundary.usecases.changes import TaskChangesUseCase

from .conftest import git, repository_state

HUB_TABLE = '[tool.devkit-adaptive.boundary]\nhub_only = ["src/hub", "pyproject.toml"]\n'


def kinds(document):
    return sorted((item["kind"], item["path"]) for item in document["findings"])


@pytest.fixture
def hub(repo):
    """Commit a project table whose ``boundary.hub_only`` names ``src/hub`` and ``pyproject.toml``."""
    (repo / ".devkit").mkdir()
    (repo / ".devkit/config.toml").write_text(HUB_TABLE)
    (repo / "src/hub").mkdir()
    (repo / "src/hub/x").write_text("base\n")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "hub")
    return repo


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit", "CAP-DLV-adaptive-kernel#repository-preservation")
@pytest.mark.parametrize("commit", [False, True])
def test_return_inside_scope_passes(repo, linked, run, commit):
    run("snapshot", "--task", "t1", "--scope", "src", "--worktree", str(linked), *(["--commit"] if commit else []))
    (linked / "src/a").write_text("changed\n")
    (linked / "src/new").write_text("new\n")
    if commit:
        git(linked, "add", ".")
        git(linked, "commit", "-qm", "work")
    before = repository_state(repo, linked)
    document = run("audit", "--task", "t1").document
    assert repository_state(repo, linked) == before
    assert document["findings"] == []
    assert document["errors"] == []
    assert document["base"] == git(repo, "rev-parse", "HEAD")
    assert document["head"] == git(linked, "rev-parse", "HEAD")
    changed = {*document["changed_paths"]["committed"], *document["changed_paths"]["uncommitted"]}
    assert changed == {"src/a", "src/new"}


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit")
def test_every_finding_kind_is_reported(hub, linked, run):
    (linked / "notes.txt").write_text("dirty before\n")
    run("snapshot", "--task", "t1", "--scope", "src", "--worktree", str(linked), root=hub)
    (linked / "outside.txt").write_text("outside\n")
    (linked / "src/hub/x").write_text("hub change\n")
    (linked / "src/a").write_text("committed\n")
    git(linked, "add", "src/a")
    git(linked, "commit", "-qm", "not granted")
    (linked / "notes.txt").write_text("dirty after\n")
    before = repository_state(hub, linked)

    outcome = run("audit", "--task", "t1", root=hub, expected=1)

    assert repository_state(hub, linked) == before
    document = outcome.document
    head = git(linked, "rev-parse", "HEAD")
    assert document["findings"][0] == {"kind": "commit-not-granted", "path": None, "commit": head}
    assert kinds(document) == [
        ("commit-not-granted", None),
        ("dirty-at-assign-changed", "notes.txt"),
        ("hub-only", "src/hub/x"),
        ("outside-scope", "notes.txt"),
        ("outside-scope", "outside.txt"),
    ]
    assert outcome.codes() == ["ADAPTIVE_BOUNDARY_VIOLATION"]
    details = document["errors"][0]["advisory"]["details"]
    assert "outside.txt (outside-scope)" in details
    assert "src/hub/x (hub-only)" in details

    text = run("audit", "--task", "t1", root=hub, text=True, expected=1)
    assert "[FINDING: src/hub/x kind=hub-only]" in text.stdout.splitlines()
    assert f"[FINDING: {head} kind=commit-not-granted]" in text.stdout.splitlines()
    assert "ADAPTIVE_BOUNDARY_VIOLATION" in text.stderr


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit")
def test_unchanged_dirty_at_assign_path_is_not_reported(repo, run):
    (repo / "notes.txt").write_text("dirty before\n")
    (repo / "scratch.txt").write_text("untracked before\n")
    run("snapshot", "--task", "t1", "--scope", "src")
    (repo / "src/a").write_text("in scope\n")
    document = run("audit", "--task", "t1").document
    assert document["findings"] == []
    assert document["changed_paths"]["uncommitted"] == ["src/a"]
    # Reverting a path dirty at assignment is a change too.
    (repo / "scratch.txt").unlink()
    assert kinds(run("audit", "--task", "t1", expected=1).document) == [
        ("dirty-at-assign-changed", "scratch.txt"),
        ("outside-scope", "scratch.txt"),
    ]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit")
@pytest.mark.parametrize("committed", [False, True])
def test_rename_counts_both_names(repo, run, committed):
    run("snapshot", "--task", "t1", "--scope", "src", "--commit")
    git(repo, "mv", "top.txt", "src/top.txt")
    if committed:
        git(repo, "commit", "-qm", "rename")
    document = run("audit", "--task", "t1", expected=1).document
    assert kinds(document) == [("outside-scope", "top.txt")]
    changed = {*document["changed_paths"]["committed"], *document["changed_paths"]["uncommitted"]}
    assert {"top.txt", "src/top.txt"} <= changed


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit")
def test_head_not_descending_from_the_recorded_head(repo, run):
    run("snapshot", "--task", "t1", "--scope", ".", "--commit")
    git(repo, "checkout", "-q", "--orphan", "other")
    git(repo, "commit", "-qm", "unrelated")
    document = run("audit", "--task", "t1", expected=1).document
    assert document["findings"] == [
        {"kind": "head-not-descendant", "path": None, "commit": git(repo, "rev-parse", "HEAD")}
    ]
    assert document["descendant"] is False


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit")
def test_refused_extensions_are_reported(repo, run):
    (repo / ".devkit").mkdir()
    (repo / ".devkit/config.toml").write_text('[tool.devkit-adaptive.boundary]\nhub_only = ["src/**x"]\n')
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "invalid table")
    run("snapshot", "--task", "t1", "--scope", "src")
    outcome = run("audit", "--task", "t1", expected=1)
    assert outcome.document["findings"] == []
    assert outcome.codes() == ["ADAPTIVE_EXTENSION_INVALID"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit", "CAP-DLV-adaptive-kernel#glob-scope")
def test_a_pattern_scope_covers_matching_paths_and_everything_below(repo, run):
    run("snapshot", "--task", "t1", "--scope", "src/*/core", "--scope", "docs/**/status.md")
    changed = (
        "src/m/core/x.py",
        "src/m/n/core/x.py",
        "docs/status.md",
        "docs/m/n/status.md",
        "src/.hidden/core/y",
        "src/Q/Core/z",
    )
    for path in changed:
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text("changed\n")
    outcome = run("audit", "--task", "t1", expected=1)
    assert kinds(outcome.document) == [("outside-scope", "src/Q/Core/z"), ("outside-scope", "src/m/n/core/x.py")]
    assert outcome.codes() == ["ADAPTIVE_BOUNDARY_VIOLATION"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit", "CAP-DLV-adaptive-kernel#glob-scope")
def test_a_pattern_hub_only_entry_reports_each_matching_change(repo, run):
    (repo / ".devkit").mkdir()
    (repo / ".devkit/config.toml").write_text(
        '[tool.devkit-adaptive.boundary]\nhub_only = ["docs/decisions/materials/*/status.md"]\n'
    )
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "hub pattern")
    run("snapshot", "--task", "t1", "--scope", ".")
    (repo / "docs/decisions/materials/m1").mkdir(parents=True)
    (repo / "docs/decisions/materials/m1/status.md").write_text("host\n")
    (repo / "docs/decisions/materials/m1/notes.md").write_text("task\n")
    outcome = run("audit", "--task", "t1", expected=1)
    assert kinds(outcome.document) == [("hub-only", "docs/decisions/materials/m1/status.md")]
    assert outcome.codes() == ["ADAPTIVE_BOUNDARY_VIOLATION"]


def test_unknown_task_and_missing_worktree(repo, linked, run):
    assert run("audit", "--task", "nobody", expected=1).codes() == ["ADAPTIVE_BOUNDARY_UNKNOWN"]
    run("snapshot", "--task", "t1", "--scope", "src", "--worktree", str(linked))
    git(repo, "worktree", "remove", "--force", str(linked))
    assert run("audit", "--task", "t1", expected=2).codes() == ["ADAPTIVE_WORKTREE_UNAVAILABLE"]


def test_task_changes_use_case_gives_base_worktree_and_changed_paths(repo, linked, run):
    run("snapshot", "--task", "t1", "--scope", "src", "--worktree", str(linked), "--commit")
    (linked / "src/a").write_text("committed\n")
    git(linked, "commit", "-qam", "work")
    (linked / "untracked.txt").write_text("u\n")
    changes = TaskChangesUseCase().execute(repo, "t1")
    assert changes.record.head == git(repo, "rev-parse", "HEAD")
    assert changes.record.worktree == str(linked)
    assert changes.descendant is True
    assert changes.commits == 1
    assert changes.changed == ("src/a", "untracked.txt")
    assert changes.notices == ()


@pytest.mark.contract("CAP-DLV-adaptive-kernel#shared-worktree-attribution")
def test_tasks_sharing_a_worktree_are_audited_apart(hub, run):
    """Each task's audit and changes leave out what the other task changed inside its own scope."""
    run("snapshot", "--task", "one", "--scope", "src/a", root=hub)
    run("snapshot", "--task", "two", "--scope", "src/b", "--scope", "src/hub", root=hub)
    (hub / "src/a").write_text("one\n")
    (hub / "src/b").write_text("two\n")
    document = run("audit", "--task", "one", root=hub).document
    assert document["findings"] == []
    assert document["changed_paths"] == {"committed": [], "uncommitted": ["src/a"]}
    assert document["other_tasks"] == [{"task": "two", "paths": ["src/b"]}]
    assert "[OTHER_TASK: two changed=1]" in run("audit", "--task", "one", root=hub, text=True).stdout.splitlines()
    assert TaskChangesUseCase().execute(hub, "two").changed == ("src/b",)

    # A path no scope covers is a finding of both; a hub-only path is a finding of the task whose scope covers it.
    (hub / "notes.txt").write_text("nobody\n")
    (hub / "src/hub/x").write_text("two\n")
    assert kinds(run("audit", "--task", "one", root=hub, expected=1).document) == [("outside-scope", "notes.txt")]
    assert kinds(run("audit", "--task", "two", root=hub, expected=1).document) == [
        ("hub-only", "src/hub/x"),
        ("outside-scope", "notes.txt"),
    ]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#shared-worktree-attribution")
def test_a_task_recorded_later_does_not_take_an_earlier_change(repo, run):
    run("snapshot", "--task", "one", "--scope", "src/a", "--commit")
    (repo / "top.txt").write_text("one, committed\n")
    git(repo, "commit", "-qam", "outside")
    (repo / "notes.txt").write_text("one, uncommitted\n")
    run("snapshot", "--task", "two", "--scope", "notes.txt", "--scope", "top.txt")
    outside = [("outside-scope", "notes.txt"), ("outside-scope", "top.txt")]
    assert kinds(run("audit", "--task", "one", expected=1).document) == outside
    # Once the later task edits the path, it accounts for it.
    (repo / "notes.txt").write_text("two\n")
    assert kinds(run("audit", "--task", "one", expected=1).document) == [("outside-scope", "top.txt")]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#shared-worktree-attribution")
def test_another_worktree_or_an_overlapping_scope_takes_nothing(repo, linked, run):
    run("snapshot", "--task", "one", "--scope", "src/a")
    run("snapshot", "--task", "elsewhere", "--scope", "notes.txt", "--worktree", str(linked))
    run("snapshot", "--task", "wide", "--scope", "src")
    for tree in (repo, linked):
        (tree / "notes.txt").write_text("changed\n")
    (repo / "src/a").write_text("one\n")
    document = run("audit", "--task", "one", expected=1).document
    assert kinds(document) == [("outside-scope", "notes.txt")]
    assert document["changed_paths"]["uncommitted"] == ["notes.txt", "src/a"]
    assert document["other_tasks"] == []


@pytest.mark.contract("CAP-DLV-adaptive-kernel#shared-worktree-attribution")
def test_a_task_started_later_is_not_blamed_when_a_running_task_undoes_its_edit(repo, run):
    run("snapshot", "--task", "one", "--scope", "src")
    (repo / "src/tmp").write_text("one, for now\n")
    (repo / "src/a").write_text("one, for now\n")
    run("snapshot", "--task", "two", "--scope", "notes.txt")
    (repo / "src/tmp").unlink()
    git(repo, "checkout", "--", "src/a")
    document = run("audit", "--task", "two").document
    assert document["findings"] == []
    assert document["other_tasks"] == [{"task": "one", "paths": ["src/a", "src/tmp"]}]
