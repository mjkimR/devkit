"""Run the shipped wave recovery instructions on first-parent activity history."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
from spec_support.bundle_text import raw
from spec_support.scope import SPEC, git, write

from devkit_spec.features.worker.usecases.inspect import InspectWorkerUseCase

TASKS = f"{SPEC}/tasks.md"
PROCEDURE = raw("skills/spec-orchestrate/references/recovery.md")
REPLAY = PROCEDURE.split("```python\n", 1)[1].split("\n```", 1)[0]
ANCESTRY, INSPECTION = re.findall(r"```sh\n(.*?)\n```", PROCEDURE, re.S)


def commit(repo: Path) -> str:
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "fixture")
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-qb", "main")
    write(tmp_path, "src/input", "input")
    commit(tmp_path)
    tasks = "".join(
        f"## Wave {n}\n- [ ] [T-{n:02}] Build\n  - **_Boundary**: src/{n}\n  - _Requirements: AC-01_\n"
        f"  - _Depends-On: {'none' if n == 1 else f'T-{n - 1:02}'}_\n  - _Exit-Check: true_\n"
        for n in range(1, 4)
    )
    write(tmp_path, TASKS, tasks + "\n## Wave handoffs\n")
    commit(tmp_path)
    return tmp_path


def attempt(repo: Path, wave: int, number: int, status: str, *, quoted: str = "") -> str:
    start = git(repo, "rev-parse", "HEAD")
    task = f"T-{wave:02}"
    entry = (
        f"\n### Wave {wave} / attempt {number} — {status}\n"
        f"Starting HEAD: {start}\nObserved base: {start}\nTask IDs: {task}\n"
        f"1. {task} changed src/{wave}.\n2. No deviations.\n3. Combined check passed.\n"
        f"4. {'Waiting for writer.' if status == 'held' else 'None.'}\n5. {status}.\n{quoted}"
    )
    with (repo / TASKS).open("a", encoding="utf-8") as stream:
        stream.write(entry)
    write(repo, f"src/{wave}", f"attempt {number}\n")
    return commit(repo)


def replay(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-", TASKS], cwd=repo, input=REPLAY, text=True, capture_output=True, check=False
    )


def shell(repo: Path, snippet: str, **variables: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["sh", "-ec", snippet], cwd=repo, env={**os.environ, **variables}, text=True, capture_output=True, check=False
    )


def test_context_reset_replays_each_wave_and_verifies_its_introduction(repo: Path) -> None:
    first = attempt(repo, 1, 1, "green")
    attempt(repo, 2, 1, "held", quoted="```markdown\n### Wave 2 / attempt 2 — green\n```\n")
    second = attempt(repo, 2, 2, "green")
    attempt(repo, 3, 1, "held")
    repair = attempt(repo, 1, 2, "green")
    result = replay(repo)
    assert result.returncode == 0, result.stderr
    *entries, summary = map(json.loads, result.stdout.splitlines())
    assert summary == {"head": repair, "waves": {"1": "green", "2": "stale", "3": "held"}}
    assert [entry["commit"] for entry in entries] == [first, second, repair]
    for entry in entries:
        start = entry["entry"].split("Starting HEAD: ")[1].splitlines()[0]
        assert shell(repo, ANCESTRY, start=start, G=entry["commit"]).returncode == 0
    assert shell(repo, ANCESTRY, start=repair, G=first).returncode != 0
    attempt(repo, 2, 3, "green")
    assert json.loads(replay(repo).stdout.splitlines()[-1])["waves"] == {"1": "green", "2": "green", "3": "held"}
    attempt(repo, 3, 2, "green")
    assert json.loads(replay(repo).stdout.splitlines()[-1])["waves"] == {"1": "green", "2": "green", "3": "green"}


def journal_hold(commit: str, _corrupted_text: str) -> tuple[str, str]:
    """The replay's own comparison rejects the rewritten entry and names the corrupting commit."""
    reason = f"Hold: journal changed at {commit}"
    return reason, reason


def invalid_entry_hold(_commit: str, corrupted_text: str) -> tuple[str, str]:
    """Parsing the corrupted snapshot rejects the repeated entry heading on its line."""
    lines = corrupted_text.splitlines()
    return (
        "Traceback (most recent call last):",
        "devkit_spec.base.errors.WaveGraphInvalidError: "
        f"line {len(lines)}: undeclared wave or non-increasing attempt: {lines[-1]}",
    )


def failed_git_hold(commit: str, _corrupted_text: str) -> tuple[str, str]:
    """Reading the task file at the deletion commit fails in `git show`."""
    return (
        f"fatal: path '{TASKS}' exists on disk, but not in '{commit}'",
        f"subprocess.CalledProcessError: Command '['git', 'show', '{commit}:{TASKS}']' "
        "returned non-zero exit status 128.",
    )


@pytest.mark.parametrize(
    ("corruption", "expected_stderr"),
    [("rewrite", journal_hold), ("repeated", invalid_entry_hold), ("delete_and_recreate", failed_git_hold)],
)
def test_broken_historical_evidence_holds_even_after_restoration(
    repo: Path, corruption: str, expected_stderr: Callable[[str, str], tuple[str, str]]
) -> None:
    attempt(repo, 1, 1, "green")
    task_file = repo / TASKS
    original = task_file.read_text()
    if corruption == "rewrite":
        task_file.write_text(original.replace("Combined check passed.", "Combined check failed."))
    elif corruption == "repeated":
        task_file.write_text(original + "\n### Wave 1 / attempt 1 — green\n")
    else:
        task_file.unlink()
    corrupted_text = task_file.read_text() if task_file.exists() else ""
    corrupted = commit(repo)
    task_file.write_text(original)
    commit(repo)
    result = replay(repo)
    # Only the rewrite case prints a Hold naming the corrupting commit. The repeated and delete_and_recreate cases pin
    # the replay script's current traceback until FB-wave-replay-traceback-on-corrupt-history is fixed.
    first, last = expected_stderr(corrupted, corrupted_text)
    lines = result.stderr.strip().splitlines()
    assert (result.returncode, result.stdout, lines[0], lines[-1]) == (1, "", first, last), result.stderr


def test_inspection_exposes_intermediate_renames_index_dirt_and_untracked_files(repo: Path) -> None:
    green = attempt(repo, 1, 1, "green")
    git(repo, "mv", "src/input", "outside")
    commit(repo)
    git(repo, "mv", "outside", "src/input")
    commit(repo)
    write(repo, "src/input", "staged\n")
    git(repo, "add", "src/input")
    write(repo, "src/input", "unstaged\n")
    write(repo, "untracked", "preserve")
    output = shell(repo, INSPECTION, G=green)
    assert output.returncode == 0, output.stderr
    for evidence in ("D\tsrc/input", "A\toutside", "D\toutside", "+staged", "+unstaged", "?? untracked"):
        assert evidence in output.stdout
    assert git(repo, "diff", green, "HEAD") == ""
    before = git(repo, "status", "--porcelain")
    inspector = InspectWorkerUseCase()

    def inspect() -> set[str]:
        result = inspector.execute(
            repo,
            unit=SPEC,
            base=green,
            rules_base=green,
            head=git(repo, "rev-parse", "HEAD"),
            scope=["src", SPEC],
            runner=lambda *_: {"status": "pass"},
        )
        return {e["code"] for e in result["errors"]}

    assert inspect() == {"SPEC_WORKER_WORKTREE_DIRTY"}
    assert git(repo, "status", "--porcelain") == before
    commit(repo)
    assert inspect() == {"SPEC_WORKER_SCOPE_OUTSIDE"}


def test_merged_green_is_introduced_at_first_parent_merge(repo: Path) -> None:
    git(repo, "checkout", "-qb", "side")
    side = attempt(repo, 1, 1, "green")
    git(repo, "checkout", "-q", "main")
    git(repo, "merge", "--no-ff", "-qm", "merge fixture", "side")
    merge = git(repo, "rev-parse", "HEAD")
    assert merge != side
    result = replay(repo)
    assert result.returncode == 0, result.stderr
    introduction, summary = map(json.loads, result.stdout.splitlines())
    assert introduction["commit"] == merge
    assert summary["waves"] == {"1": "green", "2": "absent", "3": "absent"}


def test_red_entries_release_like_green_and_go_stale_after_a_lower_wave_repair(repo: Path) -> None:
    first = attempt(repo, 1, 1, "red")
    second = attempt(repo, 2, 1, "red")
    result = replay(repo)
    assert result.returncode == 0, result.stderr
    *entries, summary = map(json.loads, result.stdout.splitlines())
    assert [(entry["commit"], entry["wave"]) for entry in entries] == [(first, 1), (second, 2)]
    assert entries[0]["entry"].startswith("### Wave 1 / attempt 1 — red\n")
    assert summary["waves"] == {"1": "red", "2": "red", "3": "absent"}
    repair = attempt(repo, 1, 2, "red")
    *entries, summary = map(json.loads, replay(repo).stdout.splitlines())
    assert [entry["commit"] for entry in entries] == [first, second, repair]
    assert summary == {"head": repair, "waves": {"1": "red", "2": "stale", "3": "absent"}}


def test_red_entry_on_the_final_wave_holds_the_replay(repo: Path) -> None:
    attempt(repo, 3, 1, "red")
    result = replay(repo)
    assert result.returncode != 0
    assert "red attempt on the final declared wave" in result.stderr
