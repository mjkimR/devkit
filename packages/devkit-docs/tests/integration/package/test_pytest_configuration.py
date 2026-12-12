"""Every pytest configuration of the workspace validates markers strictly and leaves the ``contract`` marker to the
``devkit-contract`` plugin, except ``devkit-dist`` and ``devkit-core``, which declare it for their runs without
``devkit-docs`` (``SPEC-contract-test-marker`` AC-09, ``SPEC-adaptive-kernel-followups`` AC-02)."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[5]
DIST = "packages/devkit-dist/pyproject.toml"
CORE = "libs/devkit-core/pyproject.toml"
DOCS = "packages/devkit-docs/pyproject.toml"


def _pytest_sections() -> dict[str, dict[str, Any]]:
    members = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["uv"]["workspace"]["members"]
    matched = {pattern: sorted(ROOT.glob(f"{pattern}/pyproject.toml")) for pattern in members}
    assert all(matched.values()), f"member patterns matching nothing: {[k for k, v in matched.items() if not v]}"
    files = [ROOT / "pyproject.toml", *(path for paths in matched.values() for path in paths)]
    sections: dict[str, dict[str, Any]] = {}
    for path in files:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        section = data.get("tool", {}).get("pytest", {}).get("ini_options")
        if section is not None:
            sections[path.relative_to(ROOT).as_posix()] = section
    return sections


def test_the_scan_finds_the_nine_configurations() -> None:
    assert len(_pytest_sections()) == 9
    assert {"pyproject.toml", DIST, DOCS} <= set(_pytest_sections())


@pytest.mark.contract("CAP-DOCS-contract-evidence#workspace-configuration")
def test_every_configuration_uses_strict_markers_without_required_plugins() -> None:
    for name, section in _pytest_sections().items():
        assert "--strict-markers" in section.get("addopts", []), name
        assert "required_plugins" not in section, name


@pytest.mark.contract("CAP-DOCS-contract-evidence#workspace-configuration")
def test_only_the_packages_run_without_devkit_docs_declare_the_contract_marker() -> None:
    declaring = {
        name
        for name, section in _pytest_sections().items()
        if any(line.split("(")[0].split(":")[0].strip() == "contract" for line in section.get("markers", []))
    }
    assert declaring == {DIST, CORE}


@pytest.mark.contract("CAP-DOCS-contract-evidence#plugin")
def test_devkit_docs_registers_the_plugin_entry_point() -> None:
    data = tomllib.loads((ROOT / DOCS).read_text(encoding="utf-8"))
    assert data["project"]["entry-points"]["pytest11"] == {"devkit-contract": "devkit_docs.adapters.pytest_plugin"}
