"""Real-Git repositories and a runner for the ``devkit adaptive context check`` contracts."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from coresupport.git import git
from coresupport.git import repo as repo

from devkit_adaptive.features.context.cli.commands import context
from devkit_adaptive.features.context.models.headings import KERNEL_HEADINGS

RECORD = ".devkit/adaptive-dev.md"


def record_text(source: str | None, headings: tuple[str, ...] = KERNEL_HEADINGS, title: str = "Current context") -> str:
    lines = [f"# {title}", ""]
    if source is not None:
        lines += [f"Source: {source}", ""]
    for heading in headings:
        lines += [f"## {heading}", "", "Text.", ""]
    return "\n".join(lines)


def commit_all(root: Path, message: str) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-qm", message)
    return git(root, "rev-parse", "HEAD").strip()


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

    def codes(self, key: str = "errors") -> list[str]:
        return [item["code"] for item in self.document[key]]


def _run(root: Path, *args: str, expected: int | None = 0, text: bool = False) -> Outcome:
    arguments = ["check", "-w", str(root), *args, *([] if text else ["--format", "json"])]
    result = CliRunner().invoke(context, arguments)
    if expected is not None:
        assert result.exit_code == expected, result.output + repr(result.exception)
    return Outcome(result.exit_code, result.stdout, result.stderr)


@pytest.fixture
def run() -> Callable[..., Outcome]:
    """``run(root, *args, expected=0, text=False)``: invoke ``context check`` on ``root`` (JSON unless ``text``)."""
    return _run


@pytest.fixture
def project(repo: Path) -> tuple[Path, str]:
    """``repo`` with one committed source file and a committed valid record whose Source is that commit."""
    (repo / "src").mkdir()
    (repo / "src/app.py").write_text("print('app')\n")
    source = commit_all(repo, "app")
    (repo / RECORD).parent.mkdir(parents=True)
    (repo / RECORD).write_text(record_text(source))
    commit_all(repo, "record context")
    return repo, source


def snapshot(root: Path) -> tuple[str, str, str, bytes]:
    """HEAD, the index entries, the full status and the index file's bytes."""
    status = git(root, "status", "--porcelain=v1", "--untracked-files=all", "--ignored")
    return (
        git(root, "rev-parse", "HEAD"),
        git(root, "ls-files", "--stage"),
        status,
        (root / ".git/index").read_bytes(),
    )
