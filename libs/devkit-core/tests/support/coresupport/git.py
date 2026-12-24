"""Git isolation for tests: a ``git`` runner, the ``isolated_git`` environments and ``repo``/``lock`` fixtures.

A conftest activates them by importing the fixtures (``from coresupport.git import isolated_git as isolated_git`` and
``from coresupport.git import isolated_git_session as isolated_git_session``); both are autouse, so they apply to that
conftest's tree only. ``isolated_git_session`` covers session- and module-scoped fixtures (template repositories),
which are built before the function-scoped ``isolated_git`` runs; ``isolated_git`` re-applies the same environment per
test so a test's own ``monkeypatch`` changes stay undone at teardown.
"""

from __future__ import annotations

import os
import subprocess
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

# ``git commit`` starts a detached ``git maintenance run --auto``, whose lock file appears and vanishes under ``.git/``
# while tests compare whole trees.
NO_BACKGROUND_MAINTENANCE = {
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "maintenance.auto",
    "GIT_CONFIG_VALUE_0": "false",
}


def git(repo: Path, *args: str) -> str:
    """Run ``git -C repo *args`` without inherited ``GIT_*`` variables or background maintenance; return its stdout."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")} | NO_BACKGROUND_MAINTENANCE
    completed = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True, env=env)
    return completed.stdout


def _isolate(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    for key, value in NO_BACKGROUND_MAINTENANCE.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path_factory.getbasetemp().resolve()))


@pytest.fixture(scope="session", autouse=True)
def isolated_git_session(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """``isolated_git`` for the whole session, so session/module fixtures that run git never inherit ``GIT_*``.

    Session fixtures cannot use the function ``monkeypatch``; a ``MonkeyPatch.context()`` restores the environment at
    session end. The ceiling is the same per-process pytest temp root as ``isolated_git``.
    """
    with pytest.MonkeyPatch.context() as monkeypatch:
        _isolate(monkeypatch, tmp_path_factory)
        yield


@pytest.fixture(autouse=True)
def isolated_git(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    """Hooks export GIT_DIR / GIT_INDEX_FILE; tests must not inherit them.

    After the strip, ``GIT_CEILING_DIRECTORIES`` is the pytest temp root, so a repository discovery that starts in a
    temporary directory never reaches an enclosing repository (a ``TMPDIR`` inside a checkout's ``.git``). Git also starts no
    background maintenance.
    """
    _isolate(monkeypatch, tmp_path_factory)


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
