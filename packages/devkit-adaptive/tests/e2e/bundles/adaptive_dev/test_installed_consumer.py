"""Real docs/adaptive wheels expose adaptive-dev assets and shared policy without SDD."""

from __future__ import annotations

import json
import os
import subprocess
import tomllib
from pathlib import Path

import pytest
from distsupport import wheels as wheel_support

# No conftest here provides the shared session cache fixture; expose it to this module by name.
wheel_cache = wheel_support.wheel_cache
ROOT = Path(__file__).resolve().parents[6]
WHEEL_PROJECTS = (
    "packages/devkit-advisory",
    "packages/devkit-cli",
    "packages/devkit-core",
    "packages/devkit-dist",
    "packages/devkit",  # devkit-agt
    "packages/devkit-docs",
    "packages/devkit-adaptive",
)
# Docs instructions the adaptive-dev guidance routes an adaptive consumer to without SDD: `references/documents.md`
# and `roles/documenter.md` send document work through `get-context docs` and the relevant writing instruction.
REQUIRED_DOCS_INSTRUCTIONS = {
    # Base conventions for any project document the adaptive Host or documenter writes.
    "document-writing",
    # Owner of retirement, archiving, moves, split and reclassification that `references/documents.md` points to.
    "living-spec-writing",
    # Retained behavior is recorded in a capability (planned rules included) or a use case.
    "capability-writing",
    "usecase-writing",
    # Retained structure and boundaries go to architecture; a retained choice with a reopening condition to a decision,
    # and `decision-writing` owns supersession.
    "architecture-writing",
    "decision-writing",
    # Formal responsibility assessment of design, domain and operations reads the core role instructions.
    "design-writing",
    "domain-writing",
    "operations-writing",
}


@pytest.mark.contract(
    "CAP-DLV-adaptive-assignments#independent-installation",
    "CAP-DLV-adaptive-assignments#approach-independence",
    "CAP-DLV-adaptive-development#independent-installation",
    "CAP-DLV-adaptive-development#context-preservation",
)
def test_installed_adaptive_dev_without_spec(tmp_path: Path, wheel_cache: Path) -> None:
    env = {
        key: value for key, value in os.environ.items() if not key.startswith(("DEVKIT_", "PYTHONPATH", "VIRTUAL_ENV"))
    }

    def run(*args: str, cwd: Path = tmp_path, expected: int = 0) -> str:
        result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, check=False)
        assert result.returncode == expected, result.stdout + result.stderr
        return result.stdout

    wheels = tmp_path / "wheels"
    built = wheel_support.workspace_wheels(ROOT, WHEEL_PROJECTS, wheels, cache=wheel_cache, env=env)
    assert sorted(built) == sorted(wheels.glob("*.whl"))
    venv = tmp_path / "venv"
    run("uv", "venv", str(venv))
    python = str(venv / "bin/python")
    run("uv", "pip", "install", "--python", python, *map(str, wheels.glob("*.whl")))
    run(
        python,
        "-c",
        "from importlib.metadata import distributions; assert {'devkit-spec', 'devkit-catalog'}.isdisjoint({item.metadata['Name'] for item in distributions()})",
    )
    consumer = tmp_path / "consumer"
    consumer.mkdir()
    run("git", "init", "-q", str(consumer))
    run(
        "git",
        "-C",
        str(consumer),
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.test",
        "commit",
        "--allow-empty",
        "-qm",
        "base",
    )
    run(
        python,
        "-c",
        "from importlib.metadata import requires, version; r=requires('devkit-adaptive'); assert 'devkit-docs=='+version('devkit-docs') in r; assert not any('devkit-spec' in x for x in r)",
    )

    def cli(*args: str, expected: int = 0) -> str:
        return run(python, "-m", "devkit_dist", *args, "-w", str(consumer), cwd=consumer, expected=expected)

    cli("sync")
    receipt = json.loads((consumer / ".devkit/installation.json").read_text())
    assert receipt["selection"]["presets"]["docs"] == ["core"]
    assert receipt["selection"]["presets"]["harness"] == ["core"]
    assert json.loads(cli("adaptive", "assignment", "list", "--format", "json"))["assignments"] == []
    missing = json.loads(
        cli(
            "adaptive",
            "assignment",
            "new",
            "--owner",
            "o",
            "--goal",
            "g",
            "--governing",
            "CAP-NOPE-missing",
            "--format",
            "json",
            expected=2,
        )
    )
    assert missing["error"]["code"] == "ADAPTIVE_GOVERNING_UNRESOLVED"
    assert not (consumer / ".devkit/managed/adaptive-dev").exists()
    cli("add", "adaptive-dev")
    assert not (consumer / ".devkit/adaptive-dev.md").exists()
    context = json.loads(cli("get-context", "adaptive-dev"))
    assert "Adaptive Development" in context["constitution"]
    assert json.loads(cli("config", "show"))["configuration"]["development"]["approach"] == "sdd"
    config = consumer / ".devkit/config.toml"
    config.write_text(config.read_text() + '\n[development]\napproach = "adaptive-dev"\n')
    inspected = json.loads(cli("config", "show"))
    assert inspected["configuration"]["development"]["approach"] == "adaptive-dev"
    assert inspected["sources"]["development.approach"] == ".devkit/config.toml"
    instructions = {Path(item["path"]).stem for item in json.loads(cli("get-context", "docs"))["instructions"]}
    assert instructions >= REQUIRED_DOCS_INSTRUCTIONS, REQUIRED_DOCS_INSTRUCTIONS - instructions
    assert not (consumer / ".devkit/managed/spec").exists()
    assert not (consumer / ".agents/skills/spec").exists()
    assert (consumer / ".agents/skills/adaptive-dev/SKILL.md").is_file()
    assert not (consumer / ".agents/skills/deep-research").exists()
    assert (consumer / ".agents/skills/adaptive-import/SKILL.md").is_file()
    assert "disable-model-invocation: true" in (consumer / ".claude/skills/adaptive-import/SKILL.md").read_text()
    conversion = json.loads(cli("playbook", "get", "adaptive-dev/agent-asset-conversion"))
    assert conversion["id"] == "agent-asset-conversion"
    assert Path(conversion["source"]["path"]).is_file()
    for role in (
        "product-clarifier",
        "product-researcher",
        "usage-reviewer",
        "swarm-planner",
        "swarm-worker",
        "swarm-verifier",
    ):
        assert (consumer / f".codex/agents/{role}.toml").is_file()
    assert not (consumer / ".codex/agents/direction-explorer.toml").exists()
    agents_consumer = tmp_path / "sdd-agents-consumer"
    agents_consumer.mkdir()
    run("git", "init", "-q", str(agents_consumer))
    run(python, "-m", "devkit_dist", "sync", "-w", str(agents_consumer), cwd=agents_consumer)
    run(python, "-m", "devkit_dist", "add", "adaptive-dev:agents", "-w", str(agents_consumer), cwd=agents_consumer)
    assert {p.stem for p in (agents_consumer / ".codex/agents").glob("swarm-*.toml")} == {
        "swarm-planner",
        "swarm-worker",
        "swarm-verifier",
    }
    inspected_agents = json.loads(
        run(python, "-m", "devkit_dist", "config", "show", "-w", str(agents_consumer), cwd=agents_consumer)
    )
    assert inspected_agents["configuration"]["development"]["approach"] == "sdd"
    assert not (agents_consumer / ".agents/skills/adaptive-dev").exists()
    assert not (agents_consumer / ".agents/skills/adaptive-import").exists()
    assert not (agents_consumer / ".devkit/managed/adaptive-dev/templates").exists()
    assert not (agents_consumer / ".devkit/adaptive-dev.md").exists()
    assert "`/adaptive-dev`" not in (agents_consumer / "AGENTS.md").read_text()
    worker_projection = tomllib.loads((agents_consumer / ".codex/agents/swarm-worker.toml").read_text())
    assert "model" not in worker_projection
    assert "model_reasoning_effort" not in worker_projection
    run(python, "-m", "devkit_dist", "add", "adaptive-dev:import", "-w", str(agents_consumer), cwd=agents_consumer)
    assert (agents_consumer / ".agents/skills/adaptive-import/SKILL.md").is_file()
    assert (agents_consumer / ".devkit/managed/adaptive-dev/playbooks/agent-asset-conversion/SKILL.md").is_file()
    assert (agents_consumer / ".codex/agents/swarm-worker.toml").is_file()
    assert not (agents_consumer / ".agents/skills/adaptive-dev").exists()
    assert not (agents_consumer / ".devkit/managed/adaptive-dev/templates").exists()
    assert "`/adaptive-dev`" not in (agents_consumer / "AGENTS.md").read_text()
    reinspected = json.loads(
        run(python, "-m", "devkit_dist", "config", "show", "-w", str(agents_consumer), cwd=agents_consumer)
    )
    assert reinspected["configuration"]["development"]["approach"] == "sdd"
    current = consumer / ".devkit/adaptive-dev.md"
    current.write_bytes(b"# Current facts\nGoal: household list\nUnverified: offline merge\n")
    expected_context = current.read_bytes()
    roadmap = consumer / "docs/materials/discovery-roadmap.md"
    roadmap.parent.mkdir(parents=True, exist_ok=True)
    roadmap.write_text("# Proposed roadmap\nInvestigate offline collaboration before implementation.\n")
    expected_roadmap = roadmap.read_bytes()
    cli("rules", "check")
    cli("remove", "adaptive-dev")
    assert not (consumer / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert current.read_bytes() == expected_context
    assert roadmap.read_bytes() == expected_roadmap
    cli("add", "adaptive-dev")
    assert current.read_bytes() == expected_context
    assert roadmap.read_bytes() == expected_roadmap
    assert (consumer / ".agents/skills/adaptive-dev/SKILL.md").is_file()
    cli("sync", "--check")
    config.write_text(config.read_text().replace('approach = "adaptive-dev"', 'approach = "invalid"'))
    error = json.loads(cli("config", "show", "--format", "json", expected=2))
    assert error["error"]["code"] == "DEVELOPMENT_CONFIG_INVALID"
    assert current.read_bytes() == expected_context
