"""The viewer frontend recipes name the missing install instead of failing inside npm; ``contract-index`` exits ``69``
(unavailable) without ``node`` or ``node_modules``; removed actions are unknown."""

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
    (tmp_path / "packages/devkit-viewer/frontend").mkdir(parents=True)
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
    (tmp_path / "packages/devkit-viewer/frontend/node_modules").mkdir()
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
    (tmp_path / "packages/devkit-viewer/frontend/node_modules").mkdir()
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
