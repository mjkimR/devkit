"""Shared installed-bundle delivery fixtures and Git helpers."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli as devkit_cli

from spec_support.scope import git, write


def _devkit(*args: str) -> subprocess.CompletedProcess[str]:
    env = {key: value for key, value in os.environ.items() if not key.startswith("DEVKIT_")}
    return subprocess.run(
        [sys.executable, "-m", "devkit_dist", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


def _cli(root: Path, *args: str) -> str:
    res = CliRunner().invoke(devkit_cli, [*args, "-w", str(root)])
    assert res.exit_code == 0, res.stdout + (res.stderr if hasattr(res, "stderr") else "")
    return res.stdout


@pytest.fixture(scope="session")
def synced_template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A Git repository after ``devkit add development``, built once per session; read it or copy it, never write into it."""
    root = tmp_path_factory.mktemp("synced-integration")
    subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
    res = _devkit("add", "development", "-w", str(root))
    assert res.returncode == 0, res.stderr
    return root


@pytest.fixture(scope="session")
def committed_synced_template(tmp_path_factory: pytest.TempPathFactory, synced_template: Path) -> Path:
    """A synced repository whose ``main`` commits its complete synchronized state; copy it with ``_copy_repo``."""
    repo = _make_synced_repo(tmp_path_factory.mktemp("committed-synced"), synced_template)
    _cli(repo, "sync")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "track complete synchronized projections")
    return repo


def _copy_repo(template: Path, tmp_path: Path) -> Path:
    """Copy a template repository without linked worktrees to ``tmp_path / "repo"``; its Git metadata needs no repair."""
    repo = tmp_path / "repo"
    shutil.copytree(template, repo, symlinks=True)
    return repo


def _make_synced_repo(tmp_path: Path, template: Path, *, extra_config: str = "") -> Path:
    repo = tmp_path / "repo"
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "t@example.com")
    git(repo, "config", "user.name", "t")
    git(repo, "config", "commit.gpgsign", "false")
    shutil.copytree(template / ".devkit", repo / ".devkit", ignore=shutil.ignore_patterns("transient"))
    shutil.copytree(template / "docs", repo / "docs")
    write(repo, ".gitignore", ".devkit/managed/\n")
    config_path = repo / ".devkit/config.toml"
    config_text = config_path.read_text(encoding="utf-8") if config_path.exists() else ""
    if extra_config:
        config_text += "\n" + extra_config.strip() + "\n"
    config_path.write_text(config_text.lstrip(), encoding="utf-8")
    write(
        repo,
        "docs/behavior/capabilities/delivery/CAP-DLV-sample.md",
        "---\nid: CAP-DLV-sample\ntitle: Sample\nsummary: Sample capability.\nstatus: active\narea: delivery\ncreated: 2026-10-01\nupdated: 2026-10-01\n---\n\n# [CAP-DLV-sample] Sample\n\n## 1. Overview\nSample capability.\n",
    )
    write(repo, "src/app.py", "VALUE = 1\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "initial")
    return repo


def _start_worktree(repo: Path, branch: str, path: Path) -> Path:
    git(repo, "worktree", "add", "-q", "-b", branch, str(path), "main")
    git(repo, "config", f"branch.{branch}.devkitWorktree", "true")
    git(repo, "config", f"branch.{branch}.devkitBase", "main")
    shutil.copytree(repo / ".devkit/managed", path / ".devkit/managed", dirs_exist_ok=True)
    return path


def _complete_proposal(wt: Path, slug: str = "idea") -> str:
    """Create, accept and commit proposal ``slug`` with its completed Planning records in the Planning worktree."""
    unit = f"docs/work/proposals/PROP-{slug}"
    _cli(wt, "spec", "proposal", "new", slug, "--title", "Idea", "--summary", "Proposal summary.")
    _cli(
        wt,
        "workflow",
        "envelope",
        "new",
        "--unit",
        unit,
        "--kind",
        "feedback",
        "--stage",
        "collect-feedback",
        "--summary",
        "Sweep complete.",
        "--check",
        "swept=PASS 0 items",
    )
    prop_file = wt / unit / "proposal.md"
    prop_file.write_text(
        prop_file.read_text(encoding="utf-8").replace("status: draft", "status: accepted"),
        encoding="utf-8",
    )
    _cli(
        wt, "workflow", "answer", "--unit", unit, "--request", "gate:plan-accept", "--action", "accept", "--by", "user"
    )
    git(wt, "add", "-A")
    git(wt, "commit", "-q", "-m", "docs(proposal): accept proposal")
    return unit
