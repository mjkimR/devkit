"""Real dist/catalog wheels deploy app-uiux-improve without agt/docs/spec (SPEC-uiux-improve-ooux-impeccable AC-08, AC-11)."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml
from distsupport.guidance import assert_rule
from distsupport.wheels import session_cache_dir, workspace_wheels

ROOT = Path(__file__).resolve().parents[6]
# The owning package and the CLI the test runs; workspace_wheels adds their runtime closure (devkit-essential, ...).
PACKAGES = ("packages/devkit-dist", "bundles/devkit-catalog")
ROLES = ("designer", "unconventional-designer", "reference-researcher", "critic")


@pytest.mark.contract(
    "CAP-DLV-uiux-improvement#independent-installation", "CAP-DLV-uiux-improvement#artifact-preservation"
)
def test_installed_app_uiux_improve_without_delivery_packages(
    tmp_path: Path, tmp_path_factory: pytest.TempPathFactory
) -> None:
    env = {
        key: value for key, value in os.environ.items() if not key.startswith(("DEVKIT_", "PYTHONPATH", "VIRTUAL_ENV"))
    }

    def run(*args: str, cwd: Path = tmp_path) -> str:
        result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, check=False)
        assert result.returncode == 0, result.stdout + result.stderr
        return result.stdout

    wheels = workspace_wheels(ROOT, PACKAGES, tmp_path / "wheels", cache=session_cache_dir(tmp_path_factory), env=env)
    venv = tmp_path / "venv"
    run("uv", "venv", str(venv))
    python = str(venv / "bin/python")
    run("uv", "pip", "install", "--python", python, *map(str, wheels))
    run(
        python,
        "-c",
        "from importlib.metadata import distributions; "
        "assert not {'devkit-agt','devkit-docs','devkit-development'} & {d.metadata['Name'] for d in distributions()}",
    )
    consumer = tmp_path / "consumer"
    consumer.mkdir()
    run("git", "init", "-q", str(consumer))

    def cli(*args: str) -> str:
        return run(python, "-m", "devkit_dist", *args, "-w", str(consumer), cwd=consumer)

    cli("sync")
    skill = consumer / ".agents/skills/app-uiux-improve"
    assert not skill.exists()
    before = json.loads(cli("config", "show"))["configuration"]["development"]["approach"]
    cli("add", "app-uiux-improve")
    assert json.loads(cli("config", "show"))["configuration"]["development"]["approach"] == before
    assert yaml.safe_load((skill / "agents/openai.yaml").read_text())["policy"]["allow_implicit_invocation"] is False
    # The isolated wheel ships the task route without requiring a delivery package or record.
    entry = (skill / "SKILL.md").read_text()
    assert_rule(
        entry,
        "runs outside the repository's development workflow",
        "explicit approval for this task",
        "before product edits or write-capable delegation",
        "silence selects no route",
    )
    assert_rule(entry, "before git effects", "ask once", "route approval alone grants none")
    for role in ROLES:
        assert (skill / f"roles/{role}.md").is_file()
        assert not (consumer / f".codex/agents/{role}.toml").exists()
    for absent in (
        "docs",
        "specs",
        ".devkit/managed/development",
        ".devkit/managed/deep-research",
        ".devkit/adaptive-dev.md",
    ):
        assert not (consumer / absent).exists()
    for relative in (
        "references/design-guidance.md",
        "references/orchestration.md",
        "references/impeccable-limits.md",
    ):
        assert (skill / relative).is_file()
    limits = (skill / "references/impeccable-limits.md").read_text()
    assert_rule(limits, "hasVisualImplementation=false", "detector result as advisory")
    assert_rule(limits, "AUTONOMY_DIRECTIVE_CHECK", "report that unavailable probe", "stop")
    assert_rule(limits, "audit-storage write", "unsupported", "do not invent or retry")
    assert_rule(entry, "read `references/impeccable-limits.md` when", "impeccable brief")
    # The human usage guide lives outside the bundle; no README reaches managed or projected files.
    assert not list((consumer / ".devkit/managed/app-uiux-improve").rglob("README.md"))
    assert not list(skill.rglob("README.md"))
    artifact = consumer / "design.md"
    artifact.write_text("User-owned design notes.\n")
    cli("remove", "app-uiux-improve")
    assert not skill.exists()
    assert artifact.read_text() == "User-owned design notes.\n"
    cli("add", "app-uiux-improve")
    assert (skill / "SKILL.md").is_file()
    assert artifact.read_text() == "User-owned design notes.\n"
    cli("sync", "--check")
