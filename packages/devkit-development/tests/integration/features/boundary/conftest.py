"""Real Git repositories, linked worktrees and runners for the ``devkit adaptive boundary`` contracts."""

from __future__ import annotations

import hashlib
import json
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

from devkit_adaptive.features.boundary.cli.commands import boundary


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout.strip()


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def records_dir(root: Path) -> Path:
    return Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "devkit-adaptive/boundary"


def repository_state(*roots: Path) -> dict[str, tuple[str, bytes, str]]:
    """Per worktree: ``git status --porcelain`` (untracked included), the index bytes and HEAD.

    The index bytes are read first and the status runs with ``--no-optional-locks``, so this helper never refreshes
    the index it compares: an index write by the command under test stays visible."""
    state = {}
    for root in roots:
        index = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "index")).read_bytes()
        status = git(root, "--no-optional-locks", "status", "--porcelain", "--untracked-files=all")
        state[str(root)] = (status, index, git(root, "rev-parse", "HEAD"))
    return state


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-qb", "main")
    for key, value in (("user.name", "Fixture"), ("user.email", "fixture@example.test")):
        git(root, "config", key, value)
    (root / "src").mkdir()
    (root / "src/a").write_text("base\n")
    (root / "src/ab").write_text("base\n")
    (root / "notes.txt").write_text("base\n")
    (root / "top.txt").write_text("base\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "base")
    return root.resolve()


@pytest.fixture
def linked(repo: Path, tmp_path: Path) -> Path:
    path = tmp_path / "linked"
    git(repo, "worktree", "add", "-qb", "task", str(path))
    return path.resolve()


@dataclass
class Outcome:
    exit_code: int
    stdout: str
    stderr: str

    @property
    def document(self) -> dict[str, Any]:
        lines = self.stdout.splitlines()
        assert len(lines) == 1, self.stdout
        return json.loads(lines[0])

    def codes(self) -> list[str]:
        document = self.document
        if "error" in document:
            return [document["error"]["code"]]
        return [error["code"] for error in document.get("errors", [])]

    def notice_codes(self) -> list[str]:
        return [notice["code"] for notice in self.document.get("notices", [])]


@pytest.fixture
def run(repo: Path) -> Callable[..., Outcome]:
    """``run(*args, expected=0, root=repo, text=False)``: invoke the ``boundary`` group with ``-w root`` (JSON unless
    ``text``) and check the exit code (``expected=None`` skips the check)."""

    def invoke(*args: str, expected: int | None = 0, root: Path = repo, text: bool = False) -> Outcome:
        result = CliRunner().invoke(
            boundary, [*args, "-w", str(root), *([] if text else ["--format", "json"])], catch_exceptions=False
        )
        outcome = Outcome(result.exit_code, result.stdout, result.stderr)
        if expected is not None:
            assert result.exit_code == expected, result.output + repr(result.exception)
        return outcome

    return invoke
