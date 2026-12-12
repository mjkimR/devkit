"""The viewer frontend recipes name the missing install instead of failing inside npm; ``contract-index`` exits ``69``
(unavailable) without ``node`` or ``node_modules``; removed actions are unknown. In a task worktree the actions link
the primary checkout's ``node_modules``, which the ignore rule matches, and ``install`` never writes through a link."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[5]


def _copy_script(tmp_path: Path) -> Path:
    (tmp_path / "scripts").mkdir()
    shutil.copy(ROOT / "scripts/viewer.sh", tmp_path / "scripts/viewer.sh")
    (tmp_path / "extensions/devkit-viewer/frontend").mkdir(parents=True)
    return tmp_path / "scripts/viewer.sh"


@pytest.mark.parametrize("action", ["lint", "check", "test", "build"])
def test_action_without_dependencies_names_the_install(tmp_path: Path, action: str) -> None:
    script = _copy_script(tmp_path)
    result = subprocess.run(["bash", str(script), action], capture_output=True, text=True, check=False)
    assert result.returncode == 2
    assert "`just viewer install`" in result.stderr
    assert result.stdout == ""


def test_pack_is_an_unknown_action(tmp_path: Path) -> None:
    script = _copy_script(tmp_path)
    (tmp_path / "extensions/devkit-viewer/frontend/node_modules").mkdir()
    result = subprocess.run(["bash", str(script), "pack"], capture_output=True, text=True, check=False)
    assert result.returncode == 2
    assert "Unknown action: pack" in result.stderr
    assert result.stdout == ""


@pytest.mark.contract("CAP-VIEW-repository-viewer#unavailable-frontend-source")
def test_contract_index_without_dependencies_is_unavailable(tmp_path: Path) -> None:
    script = _copy_script(tmp_path)
    index = tmp_path / "index.json"
    result = subprocess.run(
        ["bash", str(script), "contract-index"],
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "DEVKIT_CONTRACT_INDEX": str(index)},
    )
    assert result.returncode == 69
    assert "node_modules" in result.stderr
    assert "`just viewer install`" in result.stderr
    assert result.stdout == ""
    assert not index.exists()


@pytest.mark.contract("CAP-VIEW-repository-viewer#unavailable-frontend-source")
def test_contract_index_without_node_is_unavailable(tmp_path: Path) -> None:
    script = _copy_script(tmp_path)
    (tmp_path / "extensions/devkit-viewer/frontend/node_modules").mkdir()
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for tool in ("bash", "dirname"):
        found = shutil.which(tool)
        assert found is not None
        (bin_dir / tool).symlink_to(found)
    index = tmp_path / "index.json"
    result = subprocess.run(
        [str(bin_dir / "bash"), str(script), "contract-index"],
        capture_output=True,
        text=True,
        check=False,
        env={"PATH": str(bin_dir), "DEVKIT_CONTRACT_INDEX": str(index)},
    )
    assert result.returncode == 69
    assert "node is not on PATH" in result.stderr
    assert "`just viewer install`" in result.stderr
    assert not index.exists()


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        env=_clean_env(),
    )


def _clean_env() -> dict[str, str]:
    """The environment without Git's repository variables, so the temporary repository is the one Git sees."""
    return {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}


def _worktree(tmp_path: Path, *, primary_dependencies: bool) -> tuple[Path, Path]:
    """A primary checkout holding the script and the ignore rules, and a linked worktree of it without
    node_modules; the primary has node_modules when ``primary_dependencies``."""
    primary = tmp_path / "primary"
    (primary / "scripts").mkdir(parents=True)
    shutil.copy(ROOT / "scripts/viewer.sh", primary / "scripts/viewer.sh")
    shutil.copy(ROOT / ".gitignore", primary / ".gitignore")
    (primary / "extensions/devkit-viewer/frontend").mkdir(parents=True)
    (primary / "extensions/devkit-viewer/frontend/package.json").write_text("{}\n")
    _git(primary, "init", "-q", "-b", "main")
    _git(primary, "add", ".")
    _git(primary, "commit", "-q", "-m", "init")
    _git(primary, "worktree", "add", "-q", "-b", "task", str(tmp_path / "task"))
    if primary_dependencies:
        (primary / "extensions/devkit-viewer/frontend/node_modules").mkdir()
    return primary, tmp_path / "task"


def _fake_tool(tmp_path: Path, name: str, body: str) -> Path:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    tool = bin_dir / name
    tool.write_text(f"#!/bin/sh\n{body}\n")
    tool.chmod(0o755)
    return bin_dir


def test_contract_index_in_a_worktree_links_the_primary_dependencies(tmp_path: Path) -> None:
    primary, task = _worktree(tmp_path, primary_dependencies=True)
    bin_dir = _fake_tool(tmp_path, "node", 'echo "{}" > "$DEVKIT_CONTRACT_INDEX"')
    index = tmp_path / "index.json"
    result = subprocess.run(
        ["bash", str(task / "scripts/viewer.sh"), "contract-index"],
        capture_output=True,
        text=True,
        check=False,
        env={**_clean_env(), "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "DEVKIT_CONTRACT_INDEX": str(index)},
    )
    assert result.returncode == 0, result.stderr
    link = task / "extensions/devkit-viewer/frontend/node_modules"
    assert link.is_symlink()
    assert link.resolve() == (primary / "extensions/devkit-viewer/frontend/node_modules").resolve()
    assert index.exists()
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=task, capture_output=True, text=True, check=True, env=_clean_env()
    )
    assert status.stdout == ""


@pytest.mark.contract("CAP-VIEW-repository-viewer#unavailable-frontend-source")
def test_contract_index_in_a_worktree_without_dependencies_anywhere_is_unavailable(tmp_path: Path) -> None:
    _, task = _worktree(tmp_path, primary_dependencies=False)
    index = tmp_path / "index.json"
    result = subprocess.run(
        ["bash", str(task / "scripts/viewer.sh"), "contract-index"],
        capture_output=True,
        text=True,
        check=False,
        env={**_clean_env(), "DEVKIT_CONTRACT_INDEX": str(index)},
    )
    assert result.returncode == 69
    assert "node_modules" in result.stderr
    assert "`just viewer install`" in result.stderr
    assert not (task / "extensions/devkit-viewer/frontend/node_modules").is_symlink()
    assert not index.exists()


def test_install_removes_a_link_before_npm_ci(tmp_path: Path) -> None:
    primary, task = _worktree(tmp_path, primary_dependencies=True)
    shared = primary / "extensions/devkit-viewer/frontend/node_modules"
    (shared / "kept").write_text("primary\n")
    link = task / "extensions/devkit-viewer/frontend/node_modules"
    link.symlink_to(shared)
    # The fake npm fails if it still sees the link, and installs into a directory of its own otherwise.
    bin_dir = _fake_tool(tmp_path, "npm", "[ -L node_modules ] && exit 3\nmkdir node_modules")
    result = subprocess.run(
        ["bash", str(task / "scripts/viewer.sh"), "install"],
        capture_output=True,
        text=True,
        check=False,
        env={**_clean_env(), "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"},
    )
    assert result.returncode == 0, result.stderr
    assert not link.is_symlink() and link.is_dir()
    assert (shared / "kept").read_text() == "primary\n"


def test_the_ignore_rule_matches_a_linked_node_modules() -> None:
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "-q", "extensions/devkit-viewer/frontend/node_modules"],
        cwd=ROOT,
        check=False,
        env=_clean_env(),
    )
    assert result.returncode == 0
