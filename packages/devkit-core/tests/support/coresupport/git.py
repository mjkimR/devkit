"""Git isolation for tests: a ``git`` runner, the ``isolated_git`` environment and ``repo``/``lock`` fixtures.

A conftest activates them by importing the fixtures (``from coresupport.git import isolated_git as isolated_git``);
``isolated_git`` is autouse, so it applies to that conftest's tree only.
"""

from __future__ import annotations

import os
import subprocess
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest


def git(repo: Path, *args: str) -> str:
    """Run ``git -C repo *args`` without any inherited ``GIT_*`` variable and return its stdout."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    completed = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True, env=env)
    return completed.stdout


@pytest.fixture(autouse=True)
def isolated_git(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    """Hooks export GIT_DIR / GIT_INDEX_FILE; tests must not inherit them.

    After the strip, ``GIT_CEILING_DIRECTORIES`` is the pytest temp root, so a repository discovery that starts in a
    temporary directory never reaches an enclosing repository (a ``TMPDIR`` inside a checkout's ``.git``).
    """
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path_factory.getbasetemp().resolve()))


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = (tmp_path / "repo").resolve()
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "dev@example.com")
    git(root, "config", "user.name", "Dev")
    git(root, "config", "commit.gpgsign", "false")
    return root


@pytest.fixture
def lock() -> Iterator[Callable[[Path], None]]:
    """``lock(path)`` removes every permission from ``path`` until the test ends (skipped when run as root)."""
    if os.geteuid() == 0:
        pytest.skip("root ignores file permissions")
    locked: list[tuple[Path, int]] = []

    def apply(path: Path) -> None:
        locked.append((path, path.stat().st_mode))
        path.chmod(0)

    yield apply
    for path, mode in reversed(locked):
        path.chmod(mode)
