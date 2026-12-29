"""AC-14 and AC-15: ``devkit adaptive context check`` structure, staleness and repository preservation."""

from __future__ import annotations

from pathlib import Path

import pytest
from coresupport.git import git

from devkit_adaptive.features.context.models.headings import KERNEL_HEADINGS

from .conftest import RECORD, commit_all, record_text, snapshot

CHECK = "uv run devkit adaptive context check"


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check", "CAP-DLV-adaptive-kernel#context-staleness")
def test_valid_record_passes(project, run):
    root, source = project
    document = run(root).document
    assert document["result"] == "pass"
    assert document["stale"] is False
    assert document["source"] == source
    assert document["path"] == RECORD
    assert document["headings"] == list(KERNEL_HEADINGS)
    assert document["errors"] == [] and document["notices"] == []

    text = run(root, text=True)
    assert text.stdout.splitlines() == [f"[CONTEXT: path={RECORD} source={source} result=pass stale=no]"]
    assert text.stderr == ""


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
@pytest.mark.parametrize("heading", KERNEL_HEADINGS)
def test_each_missing_kernel_heading(project, run, heading):
    root, source = project
    (root / RECORD).write_text(record_text(source, tuple(item for item in KERNEL_HEADINGS if item != heading)))
    outcome = run(root, expected=1)
    document = outcome.document
    assert document["result"] == "fail"
    assert document["missing"] == [heading]
    assert outcome.codes() == ["ADAPTIVE_CONTEXT_INVALID"]
    error = document["errors"][0]
    assert heading in error["message"]
    for name in KERNEL_HEADINGS:
        assert name in error["advisory"]["fix"]
    assert CHECK in error["advisory"]["fix"]
    assert "<" not in error["advisory"]["fix"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
def test_every_problem_is_one_finding(project, run):
    root, _ = project
    (root / RECORD).write_text("Some notes\n\n## Documents\n")
    outcome = run(root, expected=1)
    messages = [error["message"] for error in outcome.document["errors"]]
    assert outcome.codes() == ["ADAPTIVE_CONTEXT_INVALID"] * (2 + len(KERNEL_HEADINGS) - 1)
    assert any("H1 title" in message for message in messages)
    assert any("Source:" in message for message in messages)
    assert outcome.document["stale"] is None

    text = run(root, expected=1, text=True)
    assert text.stdout.splitlines() == [f"[CONTEXT: path={RECORD} source=- result=fail stale=-]"]
    assert text.stderr.count("ADAPTIVE_CONTEXT_INVALID") == 2 + len(KERNEL_HEADINGS) - 1


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
@pytest.mark.parametrize("line", [None, "Source:", "Notes first"])
def test_missing_source_line(project, run, line):
    root, _ = project
    text = record_text(None)
    if line is not None:
        text = text.replace("# Current context\n", f"# Current context\n\n{line}\n", 1)
    (root / RECORD).write_text(text)
    outcome = run(root, expected=1)
    assert outcome.codes() == ["ADAPTIVE_CONTEXT_INVALID"]
    assert "Source:" in outcome.document["errors"][0]["message"]
    assert outcome.document["source"] is None


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
def test_missing_file(repo, run):
    (repo / "README.md").write_text("readme\n")
    commit_all(repo, "init")
    outcome = run(repo, expected=1)
    assert outcome.codes() == ["ADAPTIVE_CONTEXT_INVALID"]
    assert "does not exist" in outcome.document["errors"][0]["message"]
    assert outcome.document["errors"][0]["advisory"]["target_files"] == [RECORD]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
def test_custom_path(project, run):
    root, _ = project
    head = git(root, "rev-parse", "HEAD").strip()
    (root / "notes").mkdir()
    (root / "notes/context.md").write_text(record_text(head))
    git(root, "rm", "-q", RECORD)
    commit_all(root, "move record")
    # The commit after Source removed the default record, a path other than notes/context.md.
    assert run(root, "--path", "notes/context.md").document["stale"] is True
    (root / "notes/context.md").write_text(record_text(git(root, "rev-parse", "HEAD").strip()))
    document = run(root, "--path", "notes/context.md").document
    assert document["path"] == "notes/context.md"
    assert document["stale"] is False
    assert run(root, expected=1).codes() == ["ADAPTIVE_CONTEXT_INVALID"]
    assert run(root, "--path", "../outside.md", expected=2).document["error"]["code"] == "ARGUMENT_INVALID"


PROJECT_HEADINGS = """[tool.devkit-adaptive.current_context]
headings = ["Release train", "Playtest notes"]
"""


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
def test_extension_headings_from_project_table(project, run):
    root, source = project
    (root / ".devkit/config.toml").write_text(PROJECT_HEADINGS)
    (root / RECORD).write_text(record_text(source, (*KERNEL_HEADINGS, "Release train")))
    commit_all(root, "configure headings")
    outcome = run(root, expected=1)
    assert outcome.document["headings"] == [*KERNEL_HEADINGS, "Release train", "Playtest notes"]
    assert outcome.document["missing"] == ["Playtest notes"]
    error = outcome.document["errors"][0]
    assert "Playtest notes" in error["message"]
    assert "Release train" in error["advisory"]["fix"] and "Playtest notes" in error["advisory"]["fix"]

    (root / RECORD).write_text(record_text(source, (*KERNEL_HEADINGS, "Playtest notes", "Release train")))
    assert run(root).document["result"] == "pass"


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
def test_invalid_extension_is_reported(project, run):
    root, _ = project
    (root / ".devkit/config.toml").write_text("[tool.devkit-adaptive]\nunknown_key = 1\n")
    outcome = run(root, expected=1)
    assert "ADAPTIVE_EXTENSION_INVALID" in outcome.codes()


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-staleness")
def test_later_commit_makes_record_stale(project, run):
    root, source = project
    (root / "src/app.py").write_text("print('changed')\n")
    first = commit_all(root, "change app")
    (root / "src/other.py").write_text("x = 1\n")
    newest = commit_all(root, "add other")
    (root / RECORD).write_text(record_text(source) + "\nMore.\n")
    commit_all(root, "touch record only")

    outcome = run(root)
    document = outcome.document
    assert document["result"] == "pass"
    assert document["stale"] is True
    assert document["commit"] == newest
    assert outcome.codes("notices") == ["ADAPTIVE_CONTEXT_STALE"]
    notice = document["notices"][0]
    assert newest in notice["advisory"]["fix"] and CHECK in notice["advisory"]["fix"]
    assert "<" not in notice["advisory"]["fix"]
    details = " ".join(notice["advisory"]["details"])
    assert newest[:12] in details and first[:12] in details

    text = run(root, text=True)
    assert text.stdout.splitlines() == [f"[CONTEXT: path={RECORD} source={source} result=pass stale=yes]"]
    assert "ADAPTIVE_CONTEXT_STALE" in text.stderr
    assert run(root, "--strict", expected=1).codes("notices") == ["ADAPTIVE_CONTEXT_STALE"]

    (root / RECORD).write_text(record_text(newest))
    assert run(root).document["stale"] is False


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-staleness")
def test_record_only_changes_are_not_stale(project, run):
    root, source = project
    for index in range(2):
        (root / RECORD).write_text(record_text(source) + f"\nRevision {index}.\n")
        commit_all(root, f"record {index}")
    (root / "src/dirty.py").write_text("uncommitted\n")
    document = run(root, "--strict").document
    assert document["stale"] is False
    assert document["notices"] == []


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-staleness")
def test_unborn_head_is_stale_without_a_commit_to_record(repo, run):
    (repo / RECORD).parent.mkdir(parents=True)
    (repo / RECORD).write_text(record_text("0" * 40))
    outcome = run(repo)
    assert outcome.document["stale"] is True
    assert outcome.document["commit"] is None
    assert outcome.codes("notices") == ["ADAPTIVE_CONTEXT_STALE"]
    assert "HEAD has no commit yet" in outcome.document["notices"][0]["message"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-staleness")
@pytest.mark.parametrize("kind", ["unresolvable", "not-ancestor"])
def test_unusable_source_is_stale(project, run, kind):
    root, _ = project
    if kind == "unresolvable":
        source = "0" * 40
    else:
        git(root, "checkout", "-q", "-b", "side")
        (root / "side.txt").write_text("side\n")
        source = commit_all(root, "side work")
        git(root, "checkout", "-q", "main")
    head_work = git(root, "log", "-1", "--format=%H", "--", "src").strip()
    (root / RECORD).write_text(record_text(source))
    outcome = run(root)
    assert outcome.document["stale"] is True
    assert outcome.document["source"] == source
    assert outcome.document["commit"] == head_work
    notice = outcome.document["notices"][0]
    assert notice["code"] == "ADAPTIVE_CONTEXT_STALE"
    assert ("names no commit" if kind == "unresolvable" else "not an ancestor") in notice["message"]
    assert head_work in notice["advisory"]["fix"]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-check")
@pytest.mark.parametrize("source", ["HEAD", "main", "HEAD~1"])
def test_symbolic_source_is_invalid(project, run, source):
    root, _ = project
    (root / RECORD).write_text(record_text(source))
    head_work = git(root, "log", "-1", "--format=%H", "--", "src").strip()
    outcome = run(root, expected=1)
    document = outcome.document
    assert outcome.codes() == ["ADAPTIVE_CONTEXT_INVALID"]
    assert document["source"] == source
    assert document["stale"] is None
    assert document["commit"] == head_work
    assert document["notices"] == []
    error = document["errors"][0]
    assert f"Source: {source} is no hexadecimal commit ID" in error["message"]
    assert head_work in error["advisory"]["fix"] and CHECK in error["advisory"]["fix"]
    assert "<" not in error["advisory"]["fix"]
    assert error["advisory"]["target_files"] == [RECORD]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#context-staleness")
@pytest.mark.parametrize("length", [7, 12])
def test_abbreviated_source_resolves(project, run, length):
    root, source = project
    (root / RECORD).write_text(record_text(source[:length]))
    document = run(root).document
    assert document["stale"] is False
    assert document["source"] == source[:length]

    (root / "src/app.py").write_text("print('changed')\n")
    newest = commit_all(root, "change app")
    document = run(root).document
    assert document["stale"] is True
    assert document["commit"] == newest


@pytest.mark.contract(
    "CAP-DLV-adaptive-kernel#repository-preservation", "CAP-DLV-adaptive-kernel#approach-independence"
)
@pytest.mark.parametrize("approach", [None, "sdd", "invalid-approach"])
def test_repository_unchanged_and_approach_unread(project, run, approach):
    root, _ = project
    if approach is not None:
        (root / ".devkit/config.toml").write_text(f'[development]\napproach = "{approach}"\n')
    (root / "src/app.py").write_text("print('dirty')\n")
    (root / "untracked.txt").write_text("u\n")
    (root / "src/staged.py").write_text("s\n")
    git(root, "add", "src/staged.py")
    before = snapshot(root)
    files = _files(root)

    run(root)
    run(root, text=True)
    assert snapshot(root) == before
    assert _files(root) == files

    (root / RECORD).write_text("broken\n")
    before, files = snapshot(root), _files(root)
    run(root, expected=1)
    run(root, expected=1, text=True)
    assert snapshot(root) == before
    assert _files(root) == files


def _files(root: Path) -> dict[Path, bytes]:
    return {path: path.read_bytes() for path in root.rglob("*") if path.is_file() and ".git" not in path.parts}


def test_not_a_git_worktree(tmp_path: Path, run):
    outside = tmp_path / "plain"
    outside.mkdir()
    outcome = run(outside, expected=2)
    assert outcome.document["error"]["code"] == "ADAPTIVE_REPOSITORY_UNSUPPORTED"
