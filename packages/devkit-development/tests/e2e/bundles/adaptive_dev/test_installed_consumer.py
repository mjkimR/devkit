"""Real wheels: development installs both approaches, and every kernel command runs over the fixture domain bundle.

The consumer installs the workspace wheels plus a wheel of the in-repository fixture domain bundle
(`tests/support/fixture_domain`), selects `development` and `fixture-domain` and runs each `devkit adaptive` command
through the installed CLI. Every kernel invocation goes through `Consumer.adaptive`, which also asserts that the
command left HEAD, the index and the worktree status unchanged. `tests/integration/package/test_fixture_coverage.py`
reads this module's `adaptive(...)` calls and `PROJECT_EXTENSION`: keep both literal.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from distsupport import wheels as wheel_support
from spec_support.context_sources import check_links, check_spans, installed

# No conftest here provides the shared session cache fixture; expose it to this module by name.
wheel_cache = wheel_support.wheel_cache
ROOT = Path(__file__).resolve().parents[6]
# devkit-development pins the CLI and devkit-docs (hence devkit-agt, devkit-essential); workspace_wheels adds the closure.
WHEEL_PROJECTS = ("packages/devkit-development",)
FIXTURE_PROJECT = ROOT / "packages/devkit-development/tests/support/fixture_domain"
MANAGED = ".devkit/managed/fixture-domain"
KERNEL_ROLES = ["planner", "implementer", "reviewer", "documenter", "clarifier", "lead"]
KERNEL_GROUPS = {"boundary", "context", "extensions", "plan"}
REMOVED_ASSETS = {
    "swarm-planner",
    "swarm-worker",
    "swarm-verifier",
    "product-clarifier",
    "product-researcher",
    "usage-reviewer",
    "adaptive-import",
    "agent-asset-conversion",
}
# The project table the kernel scenario appends to `.devkit/config.toml`: a kernel-role overlay, a project batch check,
# a route, a heading, a hub-only prefix and `disable` of a fixture domain role (CAP-DLV-adaptive-kernel
# **Extension discovery**). The fixture coverage test counts its fields with the fixture extension's.
PROJECT_EXTENSION = """
[tool.devkit-adaptive]
disable = ["play-critic"]

[[tool.devkit-adaptive.roles]]
id = "repo-documenter"
extends = "documenter"
file = "roles/repo-documenter.md"
description = "Repository document conventions"

[[tool.devkit-adaptive.checks.batch]]
id = "complete-verification"
argv = ["python3", "-c", "print('complete verification')"]
timeout = 1800

[[tool.devkit-adaptive.entry.routes]]
when = "release preparation"
read = "notes/release.md"

[tool.devkit-adaptive.current_context]
headings = ["Release train"]

[tool.devkit-adaptive.boundary]
hub_only = ["pyproject.toml"]
"""
# Docs instructions the adaptive-dev guidance routes an adaptive consumer to without invoking SDD: `references/documents.md`
# and `adaptive/roles/documenter.md` send document work through `get-context docs` and the relevant writing instruction.
REQUIRED_DOCS_INSTRUCTIONS = {
    "knowledge-usage",
    "knowledge-writing",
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
OWNER = """---
id: CAP-CORE-engine
title: Engine
summary: "The engine simulates the game world."
area: core
status: active
entrypoints: [src/engine]
---

# [CAP-CORE-engine] Engine
"""


def _clean_env() -> dict[str, str]:
    return {
        key: value for key, value in os.environ.items() if not key.startswith(("DEVKIT_", "PYTHONPATH", "VIRTUAL_ENV"))
    }


def _run(args: tuple[str, ...], cwd: Path, env: dict[str, str], expected: int = 0) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, check=False)
    assert result.returncode == expected, f"{args}\n{result.stdout}{result.stderr}"
    return result


@dataclass(frozen=True)
class Installation:
    """A virtual environment holding the real wheels and the fixture domain wheel."""

    python: str
    env: dict[str, str]


@pytest.fixture(scope="module")
def installation(tmp_path_factory: pytest.TempPathFactory, wheel_cache: Path) -> Iterator[Installation]:
    env = _clean_env()
    base = tmp_path_factory.mktemp("installed-consumer")
    wheels = base / "wheels"
    built = wheel_support.workspace_wheels(ROOT, WHEEL_PROJECTS, wheels, cache=wheel_cache, env=env)
    built.append(
        wheel_support.build_wheel(FIXTURE_PROJECT, wheels, cache=wheel_cache, builder=wheel_support.UvBuilder(env=env))
    )
    assert sorted(built) == sorted(wheels.glob("*.whl"))
    venv = base / "venv"
    _run(("uv", "venv", str(venv)), base, env)
    python = str(venv / "bin/python")
    _run(("uv", "pip", "install", "--python", python, *map(str, built)), base, env)
    yield Installation(python, env)


@dataclass
class Consumer:
    """A Git project driven through the installed `devkit` CLI."""

    root: Path
    installation: Installation

    def run(self, *args: str, expected: int = 0) -> str:
        return _run(args, self.root, self.installation.env, expected).stdout

    def git(self, *args: str) -> str:
        return self.run("git", "-C", str(self.root), *args).strip()

    def cli(self, *args: str, expected: int = 0) -> str:
        return self.run(self.installation.python, "-m", "devkit_dist", *args, "-w", str(self.root), expected=expected)

    def resolve(self, request: dict[str, Any], error: str | None = None) -> dict[str, Any]:
        before = self.state(), self.git("show-ref")
        protected = [
            self.root / name
            for name in (".devkit/config.toml", ".devkit/config.local.toml", ".devkit/adaptive-dev.md", "product.py")
        ]
        contents = {path: path.read_bytes() for path in protected if path.exists()}
        result = subprocess.run(
            [self.installation.python, "-m", "devkit_dist", "config", "task-approach"],
            cwd=self.root,
            env=self.installation.env,
            text=True,
            input=json.dumps(request),
            capture_output=True,
            check=False,
        )
        assert result.returncode == (2 if error else 0), result.stdout + result.stderr
        assert (self.state(), self.git("show-ref")) == before
        assert {path: path.read_bytes() for path in protected if path.exists()} == contents
        response: dict[str, Any] = json.loads(result.stdout)
        if error:
            assert response["error"]["code"] == error
        return response

    def state(self) -> tuple[str, str, str, bytes]:
        """HEAD, the index entries, the status (untracked included) and the index bytes. Ignored files stay out: a
        batch plan refreshes the ignored document-index cache under `.devkit/transient/`."""
        return (
            self.git("rev-parse", "HEAD"),
            self.git("ls-files", "--stage"),
            self.git("status", "--porcelain=v1", "--untracked-files=all"),
            (self.root / ".git/index").read_bytes(),
        )

    def adaptive(self, *args: str, expected: int = 0) -> dict[str, Any]:
        """Run `devkit adaptive <args> --format json`; assert the repository is unchanged and return the document."""
        before = self.state()
        result = _run(
            (
                self.installation.python,
                "-m",
                "devkit_dist",
                "adaptive",
                *args,
                "--format",
                "json",
                "-w",
                str(self.root),
            ),
            self.root,
            self.installation.env,
            expected,
        )
        assert self.state() == before, f"devkit adaptive {' '.join(args)} changed the repository"
        lines = result.stdout.splitlines()
        assert len(lines) == 1, result.stdout + result.stderr
        return json.loads(lines[0])

    def write(self, relative: str, text: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def _consumer(root: Path, installation: Installation) -> Consumer:
    root.mkdir()
    consumer = Consumer(root, installation)
    consumer.git("init", "-q", "-b", "main")
    consumer.git("config", "user.name", "Fixture")
    consumer.git("config", "user.email", "fixture@example.test")
    consumer.git("config", "commit.gpgsign", "false")
    consumer.git("commit", "--allow-empty", "-qm", "base")
    return consumer


@pytest.mark.contract("CAP-DLV-adaptive-development#approach-inspection")
@pytest.mark.parametrize("default", [None, "sdd", "adaptive-dev"])
def test_projected_task_examples(tmp_path: Path, installation: Installation, default: str | None) -> None:
    consumer = _consumer(tmp_path / "consumer", installation)
    consumer.cli("add", "development")
    config = consumer.root / ".devkit/config.toml"
    if default:
        config.write_text(config.read_text() + f'\n[development]\napproach = "{default}"\n')
    source = ".devkit/config.toml" if default else "default"
    project = {"approach": default or "sdd", "source": source}
    skill = (consumer.root / ".agents/skills/adaptive-dev/SKILL.md").read_text()
    intake, resume = [json.loads(example) for example in re.findall(r"`([{].*?[}])`", skill)]
    task = {"task_id": "build-7", "approach": "adaptive-dev", "origin": "/adaptive-dev"}
    assert consumer.resolve(intake) == {"project": project, "task": task}
    assert resume == {"mode": "continue", "task_id": "build-7", "state": "active", "evidence": [task]}
    assert consumer.resolve(resume)["task"] == task
    assert consumer.resolve({"mode": "new", "task_id": "next"}) == {
        "project": project,
        "task": {"task_id": "next", "approach": default or "sdd", "origin": source},
    }


@pytest.mark.contract("CAP-DLV-adaptive-development#inactive-entry", "CAP-DLV-adaptive-development#unreadable-policy")
def test_continuation_is_read_only_across_policy_changes(tmp_path: Path, installation: Installation) -> None:
    consumer = _consumer(tmp_path / "consumer", installation)
    consumer.cli("add", "development")
    task = consumer.resolve({"mode": "new", "task_id": "speed", "entry": "/adaptive-dev"})["task"]
    sdd = consumer.resolve({"mode": "new", "task_id": "feature"})["task"]
    consumer.write(".devkit/adaptive-dev.md", "# Current facts\n## In flight\nSpeed up tests " + json.dumps(task))
    consumer.write("product.py", "value = 1")
    config = consumer.root / ".devkit/config.toml"
    config.write_text(config.read_text() + '\n[development]\napproach = "adaptive-dev"\n')
    consumer.git("add", ".devkit/config.toml", "product.py")
    consumer.git("commit", "-qm", "other change")
    resume = {"mode": "continue", "task_id": "speed", "state": "active", "evidence": [task]}
    assert consumer.resolve(resume)["task"] == task
    assert consumer.resolve(dict(resume, task_id="feature", evidence=[sdd]))["task"]["approach"] == "sdd"
    for change in (
        {"entry": "/adaptive-dev"},
        {"state": "unknown"},
        {"state": "finished"},
        {"evidence": []},
        {"evidence": [task, dict(task, origin=".devkit/config.toml")]},
        {"task_id": "unrelated"},
    ):
        consumer.resolve(resume | change, "TASK_APPROACH_UNRESOLVED")
    for origin in ("legacy-record", "legacy-confirmed"):
        legacy = dict(task, task_id=origin, origin=origin)
        assert consumer.resolve(dict(resume, task_id=origin, evidence=[legacy]))["task"] == legacy
    consumer.resolve({"mode": "bad"}, "ARGUMENT_INVALID")
    consumer.write(".devkit/config.local.toml", '[development]\napproach = "sdd"\n')
    consumer.resolve({"mode": "bad"}, "CONFIG_LOCAL_KEY_FORBIDDEN")
    consumer.write(".devkit/config.local.toml", "")
    config.write_text(config.read_text().replace('approach = "adaptive-dev"', 'approach = "invalid"'))
    consumer.resolve({"mode": "bad"}, "DEVELOPMENT_CONFIG_INVALID")


def _codes(document: dict[str, Any], key: str = "errors") -> list[str]:
    return [item["code"] for item in document[key]]


@pytest.mark.contract(
    "CAP-DLV-adaptive-development#independent-installation",
    "CAP-DLV-adaptive-development#kernel-selection",
    "CAP-DLV-adaptive-development#context-preservation",
    "CAP-DLV-adaptive-kernel#approach-independence",
)
def test_installed_adaptive_dev_with_spec(tmp_path: Path, installation: Installation) -> None:
    consumer = _consumer(tmp_path / "consumer", installation)
    python = installation.python
    consumer.run(
        python,
        "-c",
        "from importlib.metadata import distributions; assert {'devkit-adaptive', 'devkit-spec', 'devkit-catalog'}.isdisjoint({item.metadata['Name'] for item in distributions()})",
    )
    consumer.run(
        python,
        "-c",
        "from importlib.metadata import requires, version; r=requires('devkit-development'); assert 'devkit-docs=='+version('devkit-docs') in r; assert not any('devkit-spec' in x for x in r)",
    )
    # AC-02: the installed manifest declares the pair and no removed asset or preset.
    manifest = tomllib.loads(
        consumer.run(
            python,
            "-c",
            "from importlib.resources import files; "
            "print(files('devkit_spec.bundles.development').joinpath('bundle/bundle.toml').read_text())",
        )
    )
    assert REMOVED_ASSETS.isdisjoint(asset["id"] for asset in manifest["assets"])
    assert set(manifest["presets"]) == {"core"}

    consumer.cli("sync")
    receipt = json.loads((consumer.root / ".devkit/installation.json").read_text())
    assert receipt["selection"]["presets"]["docs"] == ["core"]
    assert receipt["selection"]["presets"]["harness"] == ["core"]
    # Kernel commands need neither the development selection nor an approach value.
    assert consumer.adaptive("boundary", "list")["boundaries"] == []
    assert not (consumer.root / ".devkit/managed/development").exists()
    consumer.cli("add", "development")
    assert not (consumer.root / ".devkit/adaptive-dev.md").exists()
    for role in KERNEL_ROLES:
        assert (consumer.root / f".devkit/managed/development/adaptive/roles/{role}.md").is_file()
    context = json.loads(consumer.cli("get-context", "development"))
    rendered = installed(
        consumer.root,
        {
            "development": context["constitution"],
            "docs": json.loads(consumer.cli("get-context", "docs"))["constitution"],
        },
    )
    first_query = (
        'uv run devkit docs search "<neutral English rewrite>" --query "<distinct English alternative>" '
        "--kind knowledge --limit 5 --explain"
    )
    for key in ("docs/AGENTS.md", "development/AGENTS.md"):
        assert first_query in rendered[key] and "knowledge-usage" in rendered[key], key
        assert "prior observations or experiments in this repository alone" in rendered[key]
    # Global Scout installations have no workspace command. The project supplies it when available.
    scout = rendered["essential/subagents/scout.md"]
    assert "knowledge-usage" in scout and first_query.removeprefix("uv run devkit docs search ") in scout
    assert "repository-only assignment" in scout and "uv run devkit" not in scout
    usage = rendered["docs/instructions/knowledge-usage.md"]
    assert "uv run devkit docs resolve '<address>' MAT-example" in usage
    assert "Only when exact wording helps and disclosure is permitted" in usage
    assert "original fragment as another `--query`" in usage
    assert "knowledge-usage" in context["constitution"]
    assert "knowledge-writing" in context["constitution"]
    assert "only on explicit user request" in context["constitution"]
    assert "workflow explicitly enables automatic curation" in context["constitution"]
    method = rendered["development/context/reference-first.md"]
    for name in ("knowledge-usage", "knowledge-writing"):
        assert name in method and name in rendered["docs/AGENTS.md"]
        assert "Read before" in rendered[f"docs/instructions/{name}.md"]
    # Mutate only the consumer view. Trigger.cfg makes the corresponding
    # change to delivery while keeping obligations and the target available.
    key = "development/context/adaptive-dev.md"
    changed = rendered[key].replace("before defining success", "after defining success")
    assert "development/context/project-steering.md" in rendered
    with pytest.raises(AssertionError, match=r"adaptive-dev.md: .*before defining success.*Outcome.*Delivery.tla"):
        check_spans({**rendered, key: changed})
    missing = rendered.copy()
    del missing["development/skills/adaptive-dev/references/extensions.md"]
    with pytest.raises(AssertionError, match=r"missing reference .*extensions.md"):
        check_links(missing)
    assert "context/adaptive-dev.md" in context["constitution"]
    assert "context/sdd.md" in context["constitution"]
    assert "Adaptive Development" not in context["constitution"]
    assert "Spec-Driven Delivery" not in context["constitution"]
    assert "Adaptive Development" in (consumer.root / ".devkit/managed/development/context/adaptive-dev.md").read_text()
    assert "Spec-Driven Delivery" in (consumer.root / ".devkit/managed/development/context/sdd.md").read_text()
    assert json.loads(consumer.cli("config", "show"))["configuration"]["development"]["approach"] == "sdd"
    config = consumer.root / ".devkit/config.toml"
    config.write_text(config.read_text() + '\n[development]\napproach = "adaptive-dev"\n')
    inspected = json.loads(consumer.cli("config", "show"))
    assert inspected["configuration"]["development"]["approach"] == "adaptive-dev"
    assert inspected["sources"]["development.approach"] == ".devkit/config.toml"
    instructions = {Path(item["path"]).stem for item in json.loads(consumer.cli("get-context", "docs"))["instructions"]}
    assert instructions >= REQUIRED_DOCS_INSTRUCTIONS, REQUIRED_DOCS_INSTRUCTIONS - instructions
    assert not (consumer.root / ".devkit/managed/spec").exists()
    assert (consumer.root / ".agents/skills/spec/SKILL.md").is_file()
    assert (consumer.root / ".agents/skills/adaptive-dev/SKILL.md").is_file()
    control = consumer.root / ".agents/skills/steer/SKILL.md"
    assert "/steer converge" in control.read_text()
    assert (control.parent / "../adaptive-dev/references/steering.md").is_file()
    assert not (consumer.root / ".agents/skills/deep-research").exists()
    assert not (consumer.root / ".agents/skills/adaptive-import").exists()
    for removed in REMOVED_ASSETS:
        assert not (consumer.root / f".codex/agents/{removed}.toml").exists()
    current = consumer.root / ".devkit/adaptive-dev.md"
    current.write_bytes(b"# Current facts\nGoal: household list\nUnverified: offline merge\n")
    expected_context = current.read_bytes()
    roadmap = consumer.root / "docs/reference/materials/discovery-roadmap.md"
    roadmap.parent.mkdir(parents=True, exist_ok=True)
    roadmap.write_text("# Proposed roadmap\nInvestigate offline collaboration before implementation.\n")
    expected_roadmap = roadmap.read_bytes()
    assert "shared-backlog" in instructions
    queued = consumer.root / "docs/work/proposals/PROP-cancel/proposal.md"
    queued.parent.mkdir(parents=True)
    queued.write_text(
        "---\nid: PROP-cancel\ntitle: Cancel imports\nsummary: Allow cancellation during a long import.\n"
        "status: queued\napproach: unassigned\ncreated_at: 2026-12-22\n---\n"
        "# [PROP-cancel] Cancel imports\n\n## Request\nStop an import.\n\n## Rationale\nImports take minutes.\n"
    )
    active = consumer.root / "specs/2026-12/20261222-progress/spec.md"
    active.parent.mkdir(parents=True)
    active.write_text("---\nid: SPEC-progress\ntitle: Report progress\napproach: adaptive-dev\nstatus: active\n---\n")
    retained = {path: path.read_bytes() for path in (queued, active)}
    consumer.cli("rules", "check")
    consumer.cli("rules", "fix", str(queued), str(active))
    consumer.cli("remove", "development")
    assert {path: path.read_bytes() for path in retained} == retained
    assert not control.exists()
    assert not (consumer.root / ".agents/skills/spec/SKILL.md").exists()
    assert not (consumer.root / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert current.read_bytes() == expected_context
    assert roadmap.read_bytes() == expected_roadmap
    consumer.cli("add", "development")
    assert control.is_file()
    assert (consumer.root / ".agents/skills/spec/SKILL.md").is_file()
    assert current.read_bytes() == expected_context
    assert roadmap.read_bytes() == expected_roadmap
    assert {path: path.read_bytes() for path in retained} == retained
    work = consumer.cli("docs", "list", "proposal", "spec", "--all-namespaces", "-n", "0")
    assert "PROP-cancel" in work and "SPEC-progress" in work
    assert sorted(active.parent.iterdir()) == [active]
    assert sorted(queued.parent.iterdir()) == [queued]
    assert (consumer.root / ".agents/skills/adaptive-dev/SKILL.md").is_file()
    consumer.cli("sync", "--check")
    config.write_text(config.read_text().replace('approach = "adaptive-dev"', 'approach = "invalid"'))
    error = json.loads(consumer.cli("config", "show", "--format", "json", expected=2))
    assert error["error"]["code"] == "DEVELOPMENT_CONFIG_INVALID"
    assert current.read_bytes() == expected_context


@pytest.mark.contract(
    "CAP-DLV-adaptive-kernel#extension-discovery",
    "CAP-DLV-adaptive-kernel#extension-validation",
    "CAP-DLV-adaptive-kernel#command-resolution",
    "CAP-DLV-adaptive-kernel#resolved-plan",
    "CAP-DLV-adaptive-kernel#check-inputs",
    "CAP-DLV-adaptive-kernel#uncovered-paths",
    "CAP-DLV-adaptive-kernel#boundary-snapshot",
    "CAP-DLV-adaptive-kernel#scope-overlap",
    "CAP-DLV-adaptive-kernel#boundary-audit",
    "CAP-DLV-adaptive-kernel#boundary-listing",
    "CAP-DLV-adaptive-kernel#context-check",
    "CAP-DLV-adaptive-kernel#repository-preservation",
    "CAP-DLV-adaptive-kernel#approach-independence",
)
def test_kernel_commands_over_fixture_domain(tmp_path: Path, installation: Installation) -> None:
    consumer = _consumer(tmp_path / "consumer", installation)

    # AC-02: exactly the four kernel groups.
    help_text = consumer.run(installation.python, "-m", "devkit_dist", "adaptive", "--help")
    commands = help_text.split("Commands:", 1)[1].splitlines()
    assert {line.split()[0] for line in commands if line.startswith("  ") and line.split()} == KERNEL_GROUPS

    consumer.cli("sync")
    consumer.cli("add", "development")
    consumer.cli("add", "fixture-domain")
    # The approach stays unset (the sdd default): the kernel commands below neither read nor require it.
    config = consumer.root / ".devkit/config.toml"
    assert "development" not in tomllib.loads(config.read_text())
    config.write_text(config.read_text() + PROJECT_EXTENSION)
    consumer.write("roles/repo-documenter.md", "# Repository documenter overlay\n")
    consumer.write("notes/release.md", "# Release\n")
    consumer.write("docs/behavior/capabilities/core/CAP-CORE-engine.md", OWNER)
    for path in ("src/engine/physics.py", "src/other.py", "scenes/main.tscn", "assets/sprite.png"):
        consumer.write(path, "base\n")
    consumer.git("add", "-A")
    consumer.git("commit", "-qm", "project")
    base = consumer.git("rev-parse", "HEAD")

    # extensions check and show: kernel, fixture domain bundle and project table merged; play-critic disabled.
    checked = consumer.adaptive("extensions", "check", "--resolve-commands")
    assert checked["result"] == "pass", checked
    assert [source["name"] for source in checked["sources"] if source["kind"] != "kernel"] == [
        "fixture-domain",
        "project",
    ]
    shown = consumer.adaptive("extensions", "show")
    roles = {role["id"]: role for role in shown["roles"]}
    assert list(roles) == [
        *KERNEL_ROLES,
        "build-critic",
        "engine-planner",
        "engine-implementer",
        "engine-reviewer",
        "repo-documenter",
    ]
    assert shown["disabled"] == ["play-critic"]
    assert roles["engine-implementer"]["file"] == f"{MANAGED}/roles/engine-implementer.md"
    assert (consumer.root / roles["engine-implementer"]["file"]).is_file()
    assert roles["build-critic"]["base"] == "build-critic"
    assert [check["id"] for check in shown["checks"]["task"]] == ["engine-lint", "manual-uid-guard"]
    assert [check["id"] for check in shown["checks"]["batch"]] == ["headless-smoke", "complete-verification"]
    engine_lint = shown["checks"]["task"][0]
    assert engine_lint["argv"] == ["python3", f"{MANAGED}/scripts/engine_lint.py"]
    assert (engine_lint["paths"], engine_lint["timeout"]) == (["src", "scenes"], 120)
    gates = {gate["name"]: gate for gate in shown["gates"]}
    assert gates["playtest"]["roles"] == []
    assert gates["milestone"]["roles"] == ["build-critic"]
    assert shown["boundary"]["hub_only"] == [
        "engine.project",
        "uv.lock",
        "docs/reference/materials/*/status.md",
        "pyproject.toml",
    ]
    assert shown["docs"]["ignore"] == ["assets"]
    assert shown["entry"]["read"] == [f"{MANAGED}/references/phases.md"]
    assert [route["when"] for route in shown["entry"]["routes"]] == [
        "observation work",
        "milestone build review",
        "frame re-examination",
        "release preparation",
    ]
    assert shown["current_context"]["headings"] == ["Play evidence index", "Pilot branches", "Release train"]

    # boundary snapshot, check, list: two recorded tasks overlap until one is cleared.
    snapshot = consumer.adaptive("boundary", "snapshot", "--task", "engine-work", "--scope", "src/engine")
    assert snapshot["boundary"]["scope"] == ["src/engine"]
    assert snapshot["boundary"]["commit"] is False
    assert consumer.adaptive("boundary", "check")["overlaps"] == []
    consumer.adaptive("boundary", "snapshot", "--task", "src-work", "--scope", "src")
    overlap = consumer.adaptive("boundary", "check", expected=1)
    assert _codes(overlap) == ["ADAPTIVE_SCOPE_OVERLAP"]
    assert consumer.adaptive("boundary", "clear", "--task", "src-work")["cleared"] == "src-work"
    # A pattern scope is recorded as written (schema 2) and compared exactly: no overlap with src/engine.
    notes = consumer.adaptive(
        "boundary", "snapshot", "--task", "notes-work", "--scope", "docs/reference/materials/*/notes.md"
    )
    assert (notes["boundary"]["schema"], notes["boundary"]["scope"]) == (2, ["docs/reference/materials/*/notes.md"])
    assert consumer.adaptive("boundary", "check")["overlaps"] == []
    assert consumer.adaptive("boundary", "clear", "--task", "notes-work")["cleared"] == "notes-work"
    listed = consumer.adaptive("boundary", "list")["boundaries"]
    assert [(item["task"], item["scope"]) for item in listed] == [("engine-work", ["src/engine"])]

    # boundary audit: a return inside the scope passes; outside-scope and hub-only changes are violations.
    consumer.write("src/engine/physics.py", "changed\n")
    assert consumer.adaptive("boundary", "audit", "--task", "engine-work")["findings"] == []
    # A task sharing the worktree accounts for its own path while it is recorded.
    consumer.adaptive("boundary", "snapshot", "--task", "other-work", "--scope", "src/other.py")
    consumer.write("src/other.py", "changed\n")
    shared = consumer.adaptive("boundary", "audit", "--task", "engine-work")
    assert shared["findings"] == []
    assert shared["other_tasks"] == [{"task": "other-work", "paths": ["src/other.py"]}]
    consumer.adaptive("boundary", "clear", "--task", "other-work")
    consumer.write("engine.project", "hub\n")
    consumer.write("docs/reference/materials/m1/status.md", "host\n")
    violated = consumer.adaptive("boundary", "audit", "--task", "engine-work", expected=1)
    assert _codes(violated) == ["ADAPTIVE_BOUNDARY_VIOLATION"]
    assert {(finding["path"], finding["kind"]) for finding in violated["findings"]} >= {
        ("src/other.py", "outside-scope"),
        ("engine.project", "hub-only"),
        ("docs/reference/materials/m1/status.md", "hub-only"),
    }
    (consumer.root / "engine.project").unlink()
    (consumer.root / "docs/reference/materials/m1/status.md").unlink()
    consumer.git("checkout", "--", "src/other.py")

    # plan --tier task --task: the matching domain checks with their environment, runnable as printed.
    task_plan = consumer.adaptive("plan", "--tier", "task", "--task", "engine-work")
    assert task_plan["changed"] == ["src/engine/physics.py"]
    assert [check["id"] for check in task_plan["checks"]] == ["engine-lint", "manual-uid-guard"]
    lint = task_plan["checks"][0]
    assert lint["env"]["DEVKIT_ADAPTIVE_BASE"] == base
    assert Path(lint["env"]["DEVKIT_ADAPTIVE_CHANGED"]).read_text().split() == ["src/engine/physics.py"]
    assert task_plan["roles"] == []
    executed = subprocess.run(
        lint["argv"],
        cwd=consumer.root,
        env={**installation.env, **lint["env"]},
        text=True,
        capture_output=True,
        check=True,
    )
    assert f"DEVKIT_ADAPTIVE_BASE={base}" in executed.stdout
    consumer.adaptive("boundary", "clear", "--task", "engine-work")
    assert consumer.adaptive("boundary", "list")["boundaries"] == []

    # plan --tier task --paths: no environment and no changed-path file.
    paths_plan = consumer.adaptive("plan", "--tier", "task", "--paths", "assets/new.png")
    assert [check["id"] for check in paths_plan["checks"]] == ["manual-uid-guard"]
    assert paths_plan["checks"][0]["env"] == {}
    assert paths_plan["changed_file"] is None

    # plan --tier batch --base: batch checks, reviewer and documenter with overlays, document targets.
    consumer.write("tools/build.py", "new\n")
    consumer.write("assets/new.png", "new\n")
    batch = consumer.adaptive("plan", "--tier", "batch", "--base", base)
    assert [check["id"] for check in batch["checks"]] == ["headless-smoke", "complete-verification"]
    assert batch["checks"][1]["env"]["DEVKIT_ADAPTIVE_BASE"] == base
    assert Path(batch["checks"][1]["env"]["DEVKIT_ADAPTIVE_CHANGED"]).name == f"batch-{base}.changed"
    reviewer, documenter = batch["roles"]
    assert (reviewer["id"], [item["id"] for item in reviewer["overlays"]]) == ("reviewer", ["engine-reviewer"])
    assert (documenter["id"], [item["id"] for item in documenter["overlays"]]) == ("documenter", ["repo-documenter"])
    assert batch["documents"] == [
        {
            "path": "src/engine/physics.py",
            "owners": [{"id": "CAP-CORE-engine", "path": "docs/behavior/capabilities/core/CAP-CORE-engine.md"}],
        }
    ]
    assert batch["uncovered"] == ["tools/build.py"]
    assert _codes(batch, "notices") == []

    # plan --tier gate:<name>: the gate's roles (a disabled role leaves them) and matching checks.
    playtest = consumer.adaptive("plan", "--tier", "gate:playtest", "--paths", "scenes/main.tscn")
    assert [check["id"] for check in playtest["checks"]] == ["play-probe"]
    assert playtest["roles"] == []
    milestone = consumer.adaptive("plan", "--tier", "gate:milestone", "--paths", "src/engine/physics.py")
    assert [role["id"] for role in milestone["roles"]] == ["build-critic"]
    undeclared = consumer.adaptive("plan", "--tier", "gate:release", "--paths", "src/other.py", expected=2)
    assert undeclared["error"]["code"] == "ARGUMENT_INVALID"

    # context check: a missing record fails; the template and extension headings with a Source: line pass.
    assert _codes(consumer.adaptive("context", "check", expected=1)) == ["ADAPTIVE_CONTEXT_INVALID"]
    # The record keeps the deployed template's headings, then the extension headings `extensions show` lists.
    template = (consumer.root / ".devkit/managed/development/adaptive/templates/current-context.md").read_text()
    kernel_headings = [line.removeprefix("## ") for line in template.splitlines() if line.startswith("## ")]
    headings = [*kernel_headings, *shown["current_context"]["headings"]]
    source = consumer.git("rev-parse", "HEAD")
    sections = "".join(f"## {heading}\n\nText.\n\n" for heading in headings)
    consumer.write(".devkit/adaptive-dev.md", f"# Current context\n\nSource: {source}\n\n{sections}")
    consumer.git("add", ".devkit/adaptive-dev.md")
    consumer.git("commit", "-qm", "record context")
    passed = consumer.adaptive("context", "check")
    assert (passed["result"], passed["stale"], passed["source"]) == ("pass", False, source)
