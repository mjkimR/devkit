"""Real dist/catalog wheels deploy pilot-debrief without agt/docs/spec (SPEC-pilot-debrief AC-10)."""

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


@pytest.mark.contract(
    "CAP-DLV-pilot-debrief#opt-in-entry",
    "CAP-DLV-pilot-debrief#ignored-log-place",
    "CAP-DLV-pilot-debrief#independent-lifecycle",
)
def test_installed_pilot_debrief_without_delivery_packages(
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
    skill = consumer / ".agents/skills/pilot-debrief"
    assert not skill.exists()
    before = json.loads(cli("config", "show"))["configuration"]["development"]["approach"]
    cli("add", "pilot-debrief")
    assert json.loads(cli("config", "show"))["configuration"]["development"]["approach"] == before
    assert yaml.safe_load((skill / "agents/openai.yaml").read_text())["policy"]["allow_implicit_invocation"] is False
    for absent in (
        "docs",
        "specs",
        ".devkit/managed/development",
        ".devkit/adaptive-dev.md",
        ".devkit/transient/pilot-debrief",
    ):
        assert not (consumer / absent).exists()
    start = (skill / "references/start-mode.md").read_text()
    assert_rule(start, "git check-ignore --no-index --", "git ls-files --")
    assert_rule(start, "only when `git check-ignore` prints the path", "conversation")
    # The log place the start mode writes is ignored in a synced consumer before the run directory exists.
    log = consumer / ".devkit/transient/pilot-debrief/run-abc123/observations.md"
    assert run("git", "check-ignore", "--no-index", "--", str(log.relative_to(consumer)), cwd=consumer).strip()
    cli("add", "command-design")
    other = consumer / ".devkit/managed/command-design"
    assert other.is_dir()
    log.parent.mkdir(parents=True)
    log.write_text("Entries:\n- correction: turn 3 - scope narrowed\n")
    cli("remove", "pilot-debrief")
    assert not skill.exists()
    assert other.is_dir()
    assert log.read_text() == "Entries:\n- correction: turn 3 - scope narrowed\n"
    cli("add", "pilot-debrief")
    assert (skill / "SKILL.md").is_file()
    assert log.read_text() == "Entries:\n- correction: turn 3 - scope narrowed\n"
    assert not run("git", "status", "--porcelain", "--", ".devkit/transient", cwd=consumer).strip()
    cli("sync", "--check")
