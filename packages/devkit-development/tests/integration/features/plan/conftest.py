"""Real Git repositories, a project-table extension, owner documents and a runner for the ``devkit adaptive plan``
contracts."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

from devkit_adaptive.features.plan.cli.commands import plan

PACKAGE = Path(__file__).resolve().parents[4]
FIXTURE = PACKAGE / "tests/support/fixture_domain/src/fixture_domain/bundle"
KERNEL = PACKAGE / "src/devkit_spec/bundles/development/bundle"

# A project extension: three task checks in file order (src-scoped, unscoped, docs-scoped), a batch check, an
# overlay of the kernel reviewer, a gate naming the kernel reviewer and the ignored assets/ prefix.
PROJECT_TABLE = """
[tool.devkit-adaptive]

[[tool.devkit-adaptive.roles]]
id = "project-reviewer"
extends = "reviewer"
file = "roles/project-reviewer.md"

[[tool.devkit-adaptive.checks.task]]
id = "lint-src"
argv = ["ruff", "check", "src"]
paths = ["src/"]
timeout = 60

[[tool.devkit-adaptive.checks.task]]
id = "always"
argv = ["true"]

[[tool.devkit-adaptive.checks.task]]
id = "docs-links"
argv = ["devkit", "rules", "check", "docs"]
paths = ["docs/"]

[[tool.devkit-adaptive.checks.batch]]
id = "project-tests"
argv = ["just", "test"]

[tool.devkit-adaptive.gates.release]
roles = ["reviewer"]

[[tool.devkit-adaptive.gates.release.checks]]
id = "release-notes"
argv = ["true"]
paths = ["CHANGELOG.md"]

[tool.devkit-adaptive.docs]
ignore = ["assets/"]
"""

# The project table without its batch check: the batch tier then names no complete project verification.
PROJECT_TABLE_NO_BATCH = PROJECT_TABLE.replace(
    '[[tool.devkit-adaptive.checks.batch]]\nid = "project-tests"\nargv = ["just", "test"]\n', ""
)

OWNER = "---\nid: CAP-CORE-engine\nstatus: active\nentrypoints: [src/engine]\n---\n\n# Engine\n"


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout.strip()


def common_dir(root: Path) -> Path:
    return Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))


def plan_dir(root: Path) -> Path:
    return common_dir(root) / "devkit-adaptive/plan"


def repository_state(*roots: Path) -> dict[str, tuple[str, bytes, str]]:
    """Per worktree: ``git status --porcelain`` (untracked included), the index bytes and HEAD."""
    state = {}
    for root in roots:
        index = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "index"))
        state[str(root)] = (
            git(root, "status", "--porcelain", "--untracked-files=all"),
            index.read_bytes(),
            git(root, "rev-parse", "HEAD"),
        )
    return state


def write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def init_repository(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-qb", "main")
    for key, value in (("user.name", "Fixture"), ("user.email", "fixture@example.test")):
        git(root, "config", key, value)
    return root.resolve()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A committed Git project whose ``.devkit/config.toml`` holds ``PROJECT_TABLE`` and whose ``docs/`` holds
    ``CAP-CORE-engine`` covering ``src/engine``."""
    root = init_repository(tmp_path / "repo")
    write(root, ".devkit/config.toml", PROJECT_TABLE)
    write(root, "roles/project-reviewer.md", "# Project reviewer\n\nNarrows the kernel reviewer.\n")
    write(root, "docs/behavior/capabilities/core/CAP-CORE-engine.md", OWNER)
    write(root, "src/engine/physics.py", "base\n")
    write(root, "src/other.py", "base\n")
    write(root, "src/old.py", "base\n")
    write(root, "assets/sprite.png", "base\n")
    write(root, "README.md", "base\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "base")
    return root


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

    def check_ids(self) -> list[str]:
        return [check["id"] for check in self.document["checks"]]


def invoke(*args: str, expected: int | None = 0, root: Path | None = None, text: bool = False) -> Outcome:
    """Invoke the ``plan`` command (JSON unless ``text``), with ``-w root`` when ``root`` is given, and check the
    exit code (``expected=None`` skips the check)."""
    arguments = [*args, *(["-w", str(root)] if root is not None else []), *([] if text else ["--format", "json"])]
    result = CliRunner().invoke(plan, arguments, catch_exceptions=False)
    outcome = Outcome(result.exit_code, result.stdout, result.stderr)
    if expected is not None:
        assert result.exit_code == expected, result.output + repr(result.exception)
    return outcome


@pytest.fixture
def run(repo: Path) -> Callable[..., Outcome]:
    """``run(*args, expected=0, root=repo, text=False)``: ``invoke`` against ``repo`` by default."""

    def call(*args: str, expected: int | None = 0, root: Path | None = repo, text: bool = False) -> Outcome:
        return invoke(*args, expected=expected, root=root, text=text)

    return call
