"""AC-03: extension discovery in a synced project through the installation receipt and the project table."""

from __future__ import annotations

import subprocess
from pathlib import Path

from devkit_adaptive.features.extensions.usecases.resolve import ResolveExtensionsUseCase

MANAGED = ".devkit/managed/fixture-domain"
KERNEL_ROLES = ["planner", "implementer", "reviewer", "documenter", "clarifier", "lead"]
PROJECT_TABLE = """[tool.devkit-adaptive]
disable = ["play-critic"]

[[tool.devkit-adaptive.roles]]
id = "repo-documenter"
extends = "documenter"
file = "docs/roles/repo-documenter.md"

[[tool.devkit-adaptive.checks.batch]]
id = "complete-verification"
argv = ["just", "verify"]
timeout = 1800

[[tool.devkit-adaptive.entry.routes]]
when = "release preparation"
read = "docs/release.md"

[tool.devkit-adaptive.current_context]
headings = ["Release train"]

[tool.devkit-adaptive.boundary]
hub_only = ["pyproject.toml"]
"""


def status(root: Path) -> str:
    return subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True).stdout


def project_files(root: Path) -> None:
    (root / "docs/roles").mkdir(parents=True)
    (root / "docs/roles/repo-documenter.md").write_text("# Repository documenter overlay\n")
    (root / "docs/release.md").write_text("# Release\n")


def test_show_merges_kernel_fixture_and_project(make_project, run):
    project = make_project()
    project_files(project.root)
    project.configure(PROJECT_TABLE)
    before = status(project.root)

    document = run("show", "-w", str(project.root)).document

    roles = {role["id"]: role for role in document["roles"]}
    assert [role["id"] for role in document["roles"]] == [
        *KERNEL_ROLES,
        "build-critic",
        "engine-planner",
        "engine-implementer",
        "engine-reviewer",
        "repo-documenter",
    ]
    for role, base in zip(
        KERNEL_ROLES,
        ["role-worker", "implementer", "reviewer", "implementer", "role-worker", "role-worker"],
        strict=True,
    ):
        assert roles[role] == {
            "id": role,
            "source": "kernel",
            "base": base,
            "extends": None,
            "file": f".devkit/managed/development/adaptive/roles/{role}.md",
            "description": None,
        }
    assert roles["engine-implementer"]["file"] == f"{MANAGED}/roles/engine-implementer.md"
    assert roles["engine-implementer"]["base"] == "implementer"
    assert roles["build-critic"] == {
        "id": "build-critic",
        "source": "fixture-domain",
        "base": "build-critic",
        "extends": None,
        "file": f"{MANAGED}/roles/build-critic.md",
        "description": "Reviews a milestone build against its paired probes",
    }
    assert roles["repo-documenter"]["file"] == "docs/roles/repo-documenter.md"
    assert roles["repo-documenter"]["source"] == "project"

    task = document["checks"]["task"]
    assert [check["id"] for check in task] == ["engine-lint", "manual-uid-guard"]
    assert task[0]["argv"] == ["python3", f"{MANAGED}/scripts/engine_lint.py"]
    assert task[0]["paths"] == ["src", "scenes"]
    assert task[0]["timeout"] == 120
    assert task[1]["paths"] == [] and task[1]["timeout"] == 600
    batch = document["checks"]["batch"]
    assert [(check["id"], check["source"]) for check in batch] == [
        ("headless-smoke", "fixture-domain"),
        ("complete-verification", "project"),
    ]
    assert batch[1]["argv"] == ["just", "verify"]

    gates = {gate["name"]: gate for gate in document["gates"]}
    assert gates["playtest"]["roles"] == []  # play-critic is disabled
    assert gates["playtest"]["checks"][0]["argv"] == ["python3", f"{MANAGED}/scripts/play_probe.py"]
    assert gates["playtest"]["checks"][0]["tier"] == "gate:playtest"
    assert gates["milestone"]["roles"] == ["build-critic"]

    assert document["boundary"]["hub_only"] == [
        "engine.project",
        "uv.lock",
        "docs/decisions/materials/*/status.md",
        "pyproject.toml",
    ]
    assert document["docs"]["ignore"] == ["assets"]
    assert document["entry"]["read"] == [f"{MANAGED}/references/phases.md"]
    assert [(route["when"], route["read"], route["skill"]) for route in document["entry"]["routes"]] == [
        ("observation work", f"{MANAGED}/references/play-evidence.md", None),
        ("milestone build review", f"{MANAGED}/references/build-evidence.md", None),
        ("frame re-examination", None, "frame-review"),
        ("release preparation", "docs/release.md", None),
    ]
    assert document["current_context"]["headings"] == ["Play evidence index", "Pilot branches", "Release train"]
    assert document["disabled"] == ["play-critic"]
    assert document["sources"] == [
        {"name": "fixture-domain", "kind": "bundle", "path": f"{MANAGED}/adaptive/extension.toml"},
        {"name": "project", "kind": "project", "path": ".devkit/config.toml"},
    ]
    assert status(project.root) == before


def test_text_output_uses_sentinel_lines(make_project, run):
    project = make_project()
    project_files(project.root)
    project.configure(PROJECT_TABLE)

    lines = run("show", "-w", str(project.root), text=True).stdout.splitlines()

    assert (
        "[ROLE: planner source=kernel base=role-worker extends=- file=.devkit/managed/development/adaptive/roles/planner.md]"
        in lines
    )
    assert (
        f"[ROLE: engine-reviewer source=fixture-domain base=reviewer extends=reviewer file={MANAGED}/roles/engine-reviewer.md]"
        in lines
    )
    assert (
        f'[CHECK: engine-lint tier=task source=fixture-domain paths=src,scenes timeout=120 argv="python3 {MANAGED}/scripts/engine_lint.py"]'
        in lines
    )
    assert '[CHECK: complete-verification tier=batch source=project paths=- timeout=1800 argv="just verify"]' in lines
    assert "[GATE: milestone source=fixture-domain roles=build-critic]" in lines
    assert '[ROUTE: when="frame re-examination" skill=frame-review source=fixture-domain]' in lines
    assert f'[ROUTE: when="observation work" read={MANAGED}/references/play-evidence.md source=fixture-domain]' in lines
    assert '[HEADING: "Play evidence index"]' in lines
    assert "[HUB_ONLY: uv.lock]" in lines
    assert "[DOCS_IGNORE: assets]" in lines
    assert f"[ENTRY_READ: {MANAGED}/references/phases.md]" in lines
    assert "[DISABLED: play-critic]" in lines
    assert not any(line.startswith("[ROLE: play-critic") for line in lines)


def test_overrides_take_effect(make_project, run):
    project = make_project()
    project.override("fixture-domain:extension")
    project.override("fixture-domain:roles")
    extension = project.root / ".devkit/overrides/fixture-domain/adaptive/extension.toml"
    extension.write_text(extension.read_text().replace('"Pilot branches"', '"Pilot branches", "Override notes"'))
    (project.root / ".devkit/overrides/fixture-domain/roles/engine-planner.md").write_text("# Local planner overlay\n")
    project.sync()

    document = run("show", "-w", str(project.root)).document

    assert document["sources"][0]["path"] == ".devkit/overrides/fixture-domain/adaptive/extension.toml"
    assert document["current_context"]["headings"] == ["Play evidence index", "Pilot branches", "Override notes"]
    roles = {role["id"]: role["file"] for role in document["roles"]}
    assert roles["engine-planner"] == ".devkit/overrides/fixture-domain/roles/engine-planner.md"
    assert document["checks"]["task"][0]["argv"][1] == f"{MANAGED}/scripts/engine_lint.py"


def test_implementer_uses_only_the_adaptive_role_override(make_project, run):
    project = make_project(fixture=False)
    project.override("development:roles")
    project.override("development:adaptive-roles")
    adaptive = ".devkit/overrides/development/adaptive/roles/implementer.md"
    sdd = ".devkit/overrides/development/roles/implementer.md"
    assert (project.root / adaptive).read_bytes() != (project.root / sdd).read_bytes()
    project.sync()
    roles = run("show", "-w", str(project.root)).document["roles"]
    assert next(role["file"] for role in roles if role["id"] == "implementer") == adaptive


def test_public_use_case_matches_show(make_project, run):
    project = make_project()
    resolved = ResolveExtensionsUseCase().execute(project.root)
    document = run("show", "-w", str(project.root)).document
    assert {key: value for key, value in document.items() if key != "notices"} == resolved.to_dict()
    assert [check.source for check in resolved.task_checks] == ["fixture-domain", "fixture-domain"]
    assert [role.id for role in resolved.overlays("reviewer")] == ["engine-reviewer"]
    assert [check.id for check in resolved.checks("gate:playtest")] == ["play-probe"]
    assert resolved.checks("gate:unknown") == ()


def test_selected_bundle_without_extension_contributes_nothing(make_project, run, write_source):
    plain = write_source("plain", None, {"notes.md": "# Notes\n"})
    project = make_project(plain, fixture=False)
    document = run("show", "-w", str(project.root)).document
    assert [role["id"] for role in document["roles"]] == KERNEL_ROLES
    assert document["sources"] == []
    assert document["checks"] == {"task": [], "batch": []}


def test_non_project_root_lists_kernel_roles(tmp_path, run):
    root = tmp_path / "plain"
    root.mkdir()
    document = run("show", "-w", str(root)).document
    assert [role["id"] for role in document["roles"]] == KERNEL_ROLES
    assert document["sources"] == [] and document["gates"] == []


def test_project_table_without_receipt(tmp_path, run):
    root = tmp_path / "unsynced"
    (root / ".devkit").mkdir(parents=True)
    (root / ".devkit/config.toml").write_text(
        '[tool.devkit-adaptive]\n[[tool.devkit-adaptive.checks.task]]\nid = "unit"\nargv = ["pytest", "-q"]\n'
        'paths = ["src/"]\n'
    )
    document = run("show", "-w", str(root)).document
    assert document["checks"]["task"] == [
        {"id": "unit", "source": "project", "tier": "task", "argv": ["pytest", "-q"], "paths": ["src"], "timeout": 600}
    ]
    assert document["sources"] == [{"name": "project", "kind": "project", "path": ".devkit/config.toml"}]


def test_receipt_kernel_role_paths_follow_overrides(tmp_path, run):
    root = tmp_path / "receipt"
    (root / ".devkit").mkdir(parents=True)
    (root / ".devkit/installation.json").write_text(
        '{"schema":1,"packages":[],"selection":{"agents":[],"presets":{"development":["core"]}},'
        '"assets":[{"bundle":"development","id":"adaptive-roles","kind":"document","paths":'
        '[".devkit/overrides/development/adaptive/roles/reviewer.md",".devkit/managed/development/adaptive/roles/planner.md"]}],'
        '"files":{}}'
    )
    roles = {role["id"]: role["file"] for role in run("show", "-w", str(root)).document["roles"]}
    assert roles["reviewer"] == ".devkit/overrides/development/adaptive/roles/reviewer.md"
    assert roles["planner"] == ".devkit/managed/development/adaptive/roles/planner.md"
    assert roles["clarifier"] == ".devkit/managed/development/adaptive/roles/clarifier.md"
