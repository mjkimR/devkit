"""AC-07: the resolved task plan from --paths, --base and --task; check inputs, input errors, corrupt records,
repository preservation and approach independence."""

from __future__ import annotations

from pathlib import Path

import pytest

from devkit_adaptive.features.boundary.usecases.snapshot import SnapshotBoundaryUseCase

from .conftest import PROJECT_TABLE, common_dir, git, init_repository, invoke, plan_dir, repository_state, write


@pytest.mark.contract("CAP-DLV-adaptive-kernel#resolved-plan", "CAP-DLV-adaptive-kernel#check-inputs")
def test_paths_select_covering_checks_in_merge_order_without_inputs(repo, run):
    before = repository_state(repo)

    src = run("--tier", "task", "--paths", "src/engine/physics.py").document
    docs = run("--tier", "task", "--paths", "docs/x.md", "--paths", "src/a.py").document
    neither = run("--tier", "task", "--paths", "srcx/a.py").document

    assert [check["id"] for check in src["checks"]] == ["lint-src", "always"]
    # Merge (file) order, not the order the paths were given in.
    assert [check["id"] for check in docs["checks"]] == ["lint-src", "always", "docs-links"]
    # Whole-segment prefixes: src/ does not cover srcx/a.py; the unscoped check always applies.
    assert [check["id"] for check in neither["checks"]] == ["always"]
    assert src["checks"][0] == {
        "argv": ["ruff", "check", "src"],
        "env": {},
        "id": "lint-src",
        "paths": ["src"],
        "source": "project",
        "tier": "task",
        "timeout": 60,
    }
    assert src["checks"][1]["timeout"] == 600
    for document in (src, docs, neither):
        assert document["input"] == "paths"
        assert document["base"] is None
        assert document["changed_file"] is None
        assert document["roles"] == []
        assert "documents" not in document
        assert all(check["env"] == {} for check in document["checks"])
    assert docs["changed"] == ["docs/x.md", "src/a.py"]
    assert not plan_dir(repo).exists()
    assert repository_state(repo) == before


@pytest.mark.contract("CAP-DLV-adaptive-kernel#resolved-plan")
def test_text_output_names_each_check_and_the_plan(repo, run):
    outcome = run("--tier", "task", "--paths", "src/engine/physics.py", text=True)

    lines = outcome.stdout.splitlines()
    assert lines[0] == '[CHECK: lint-src tier=task source=project paths=src timeout=60 argv="ruff check src"]'
    assert lines[1] == "[CHECK: always tier=task source=project paths=- timeout=600 argv=true]"
    assert lines[-1] == ("[PLAN: tier=task input=paths task=- base=- head=- changed=1 changed_file=- checks=2 roles=0]")
    assert not any(line.startswith("[ENV:") for line in lines)


@pytest.mark.contract("CAP-DLV-adaptive-kernel#check-inputs", "CAP-DLV-adaptive-kernel#repository-preservation")
def test_base_writes_the_changed_file_and_prints_the_environment(repo, run):
    base = git(repo, "rev-parse", "HEAD")
    write(repo, "src/engine/physics.py", "committed change\n")
    git(repo, "mv", "src/old.py", "src/new.py")
    git(repo, "commit", "-qam", "work")
    write(repo, "README.md", "uncommitted\n")
    write(repo, "notes/untracked.txt", "untracked\n")
    before = repository_state(repo)

    document = run("--tier", "task", "--base", "HEAD~1").document

    assert repository_state(repo) == before
    changed = ["README.md", "notes/untracked.txt", "src/engine/physics.py", "src/new.py", "src/old.py"]
    target = plan_dir(repo) / f"batch-{base}.changed"
    assert target.read_bytes() == "".join(f"{path}\n" for path in changed).encode()
    assert document["base"] == base
    assert document["head"] == git(repo, "rev-parse", "HEAD")
    assert document["input"] == "base"
    assert document["changed"] == changed
    assert document["changed_file"] == str(target)
    assert Path(document["changed_file"]).is_absolute()
    assert [check["id"] for check in document["checks"]] == ["lint-src", "always"]
    for check in document["checks"]:
        assert check["env"] == {"DEVKIT_ADAPTIVE_BASE": base, "DEVKIT_ADAPTIVE_CHANGED": str(target)}

    text = run("--tier", "task", "--base", base[:10], text=True).stdout.splitlines()
    assert text[1] == f"[ENV: lint-src DEVKIT_ADAPTIVE_BASE={base} DEVKIT_ADAPTIVE_CHANGED={target}]"
    assert text[-1] == (
        f"[PLAN: tier=task input=base task=- base={base} head={git(repo, 'rev-parse', 'HEAD')} changed=5 "
        f"changed_file={target} checks=2 roles=0]"
    )
    # Rewritten in place by each run with the same key: one file, no temporary left behind.
    assert sorted(path.name for path in plan_dir(repo).iterdir()) == [target.name]
    assert repository_state(repo) == before


@pytest.mark.contract("CAP-DLV-adaptive-kernel#check-inputs")
def test_base_with_no_changes_writes_an_empty_file(repo, run):
    document = run("--tier", "task", "--base", "HEAD").document
    assert document["changed"] == []
    assert Path(document["changed_file"]).read_bytes() == b""
    assert [check["id"] for check in document["checks"]] == ["always"]


@pytest.mark.parametrize("revision", ["no-such-revision", "^HEAD", "--all"])
def test_unresolvable_base_is_a_revision_error(repo, run, revision):
    outcome = run("--tier", "task", "--base", revision, expected=2)
    assert outcome.codes() == ["ADAPTIVE_REVISION_UNRESOLVED"]
    assert not plan_dir(repo).exists()


def test_unborn_head_is_a_revision_error(tmp_path):
    root = init_repository(tmp_path / "unborn")
    outcome = invoke("--tier", "task", "--base", "HEAD", root=root, expected=2)
    assert outcome.codes() == ["ADAPTIVE_REVISION_UNRESOLVED"]


def test_base_outside_git_is_unsupported(tmp_path):
    root = tmp_path / "plain"
    root.mkdir()
    outcome = invoke("--tier", "task", "--base", "HEAD", root=root, expected=2)
    assert outcome.codes() == ["ADAPTIVE_REPOSITORY_UNSUPPORTED"]


@pytest.fixture
def task_worktree(repo, tmp_path):
    """A linked worktree with a recorded boundary (task ``engine``) and committed, uncommitted and untracked work."""
    path = tmp_path / "linked"
    git(repo, "worktree", "add", "-qb", "engine", str(path))
    linked = path.resolve()
    SnapshotBoundaryUseCase().execute(repo, "engine", ["src/engine"], commit=True, worktree=str(linked))
    write(linked, "src/engine/physics.py", "committed\n")
    git(linked, "commit", "-qam", "engine work")
    write(linked, "src/engine/new.py", "untracked\n")
    write(linked, "docs/notes.md", "uncommitted\n")
    return linked


@pytest.mark.contract(
    "CAP-DLV-adaptive-kernel#check-inputs",
    "CAP-DLV-adaptive-kernel#resolved-plan",
    "CAP-DLV-adaptive-kernel#repository-preservation",
)
def test_task_reads_the_boundary_record(repo, task_worktree, run):
    recorded = git(repo, "rev-parse", "HEAD")
    before = repository_state(repo, task_worktree)

    document = run("--tier", "task", "--task", "engine").document

    assert repository_state(repo, task_worktree) == before
    target = plan_dir(repo) / "engine.changed"
    changed = ["docs/notes.md", "src/engine/new.py", "src/engine/physics.py"]
    assert target.read_text() == "".join(f"{path}\n" for path in changed)
    assert document["input"] == "task"
    assert document["task"] == "engine"
    assert document["base"] == recorded
    assert document["head"] == git(task_worktree, "rev-parse", "HEAD")
    assert document["changed"] == changed
    assert [check["id"] for check in document["checks"]] == ["lint-src", "always", "docs-links"]
    assert {check["env"]["DEVKIT_ADAPTIVE_BASE"] for check in document["checks"]} == {recorded}
    assert {check["env"]["DEVKIT_ADAPTIVE_CHANGED"] for check in document["checks"]} == {str(target)}
    assert document["notices"] == []
    # Every worktree shares the one changed-path file under the common Git directory.
    assert invoke("--tier", "task", "--task", "engine", root=task_worktree).document["changed_file"] == str(target)


@pytest.mark.contract("CAP-DLV-adaptive-kernel#shared-worktree-attribution")
def test_task_plan_leaves_out_what_another_task_of_the_worktree_changed(repo, run):
    SnapshotBoundaryUseCase().execute(repo, "engine", ["src/engine"])
    SnapshotBoundaryUseCase().execute(repo, "notes", ["docs"])
    write(repo, "src/engine/physics.py", "engine\n")
    write(repo, "docs/notes.md", "notes\n")

    engine = run("--tier", "task", "--task", "engine").document
    notes = run("--tier", "task", "--task", "notes").document

    assert (engine["changed"], notes["changed"]) == (["src/engine/physics.py"], ["docs/notes.md"])
    assert [check["id"] for check in engine["checks"]] == ["lint-src", "always"]
    assert (plan_dir(repo) / "engine.changed").read_text() == "src/engine/physics.py\n"


@pytest.mark.contract("CAP-DLV-adaptive-kernel#corrupt-record")
def test_task_reports_another_corrupt_record_and_continues(repo, task_worktree, run):
    (common_dir(repo) / "devkit-adaptive/boundary/broken.json").write_text("{not json")

    outcome = run("--tier", "task", "--task", "engine")

    assert outcome.notice_codes() == ["ADAPTIVE_BOUNDARY_RECORD_INVALID"]
    assert "broken" in outcome.document["notices"][0]["message"]
    assert outcome.document["changed"] == ["docs/notes.md", "src/engine/new.py", "src/engine/physics.py"]
    text = run("--tier", "task", "--task", "engine", text=True)
    assert "ADAPTIVE_BOUNDARY_RECORD_INVALID" in text.stderr
    run("--tier", "task", "--task", "engine", "--strict", expected=1)


@pytest.mark.contract("CAP-DLV-adaptive-kernel#check-inputs")
def test_task_head_not_descending_from_the_record_warns(repo, task_worktree, run):
    recorded = git(repo, "rev-parse", "HEAD")
    # Replace the task history with an unrelated root commit: the committed paths since the record are unknown.
    git(task_worktree, "checkout", "-q", "--orphan", "rewritten")
    git(task_worktree, "commit", "-qm", "rewritten")
    head = git(task_worktree, "rev-parse", "HEAD")

    outcome = run("--tier", "task", "--task", "engine")

    assert outcome.notice_codes() == ["ADAPTIVE_BOUNDARY_VIOLATION"]
    notice = outcome.document["notices"][0]
    assert notice["level"] == "WARNING"
    assert notice["message"] == (
        f"task engine: HEAD {head} does not descend from the recorded HEAD {recorded}; the plan does not include "
        "the task's committed paths"
    )
    assert "adaptive boundary audit --task engine" in notice["advisory"]["fix"]
    # Output otherwise unchanged: only the worktree changes, the recorded base and the present HEAD.
    assert outcome.document["changed"] == ["docs/notes.md", "src/engine/new.py"]
    assert outcome.document["base"] == recorded
    assert outcome.document["head"] == head
    assert "ADAPTIVE_BOUNDARY_VIOLATION" in run("--tier", "task", "--task", "engine", text=True).stderr


def test_task_without_record_is_unknown(repo, run):
    outcome = run("--tier", "task", "--task", "missing", expected=1)
    assert outcome.codes() == ["ADAPTIVE_BOUNDARY_UNKNOWN"]
    assert not plan_dir(repo).exists()


@pytest.mark.parametrize(
    "arguments",
    [
        ["--tier", "task"],
        ["--tier", "task", "--paths", "src/a.py", "--base", "HEAD"],
        ["--tier", "task", "--base", "HEAD", "--task", "engine"],
        ["--tier", "nightly", "--paths", "src/a.py"],
        ["--tier", "gate:", "--paths", "src/a.py"],
        ["--tier", "task", "--paths", "src/*.py"],
        ["--tier", "task", "--paths", "../outside.py"],
        ["--tier", "task", "--paths", "/abs/path.py"],
        ["--tier", "task", "--task", "Bad_ID"],
    ],
)
def test_input_errors_exit_two(repo, run, arguments):
    outcome = run(*arguments, expected=2)
    assert outcome.codes() == ["ARGUMENT_INVALID"]
    assert not plan_dir(repo).exists()


def test_invalid_extension_is_refused(repo, run):
    write(repo, ".devkit/config.toml", PROJECT_TABLE + "\n[tool.devkit-adaptive.unknown]\nkey = 1\n")
    outcome = run("--tier", "task", "--paths", "src/a.py", expected=1)
    assert outcome.codes() == ["ADAPTIVE_EXTENSION_INVALID"]
    assert "checks" not in outcome.document


@pytest.mark.contract("CAP-DLV-adaptive-kernel#approach-independence")
def test_paths_need_no_git_and_no_approach(tmp_path):
    root = tmp_path / "plain"
    write(root, ".devkit/config.toml", PROJECT_TABLE)
    write(root, "roles/project-reviewer.md", "# Project reviewer\n")
    # No Git repository and no configuration.development.approach value.
    document = invoke("--tier", "task", "--paths", "src/a.py", root=root).document
    assert [check["id"] for check in document["checks"]] == ["lint-src", "always"]
    assert not (root / ".git").exists()
