"""Rehearse the install guide in disposable consumers, including both old asset layouts.

The legacy wheels are small stand-ins for the retired releases. Each has a real bundle
registration, old preset policy, skill and workflow role files. Never install one in
the paired wheel's environment. The migration decisions here belong to the operator.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path

import pytest
from devkit_agt.features.workflow import discover_roles
from devkit_dist.features.project.repositories.receipt import load_receipt
from distsupport import wheels

wheel_cache = wheels.wheel_cache
ROOT = Path(__file__).resolve().parents[5]
LEGACY = {"spec": "devkit-spec", "adaptive-dev": "devkit-adaptive"}
CONFIG = ".devkit/config.toml"
RECEIPT = ".devkit/installation.json"
DEFAULT = '[development]\napproach = "adaptive-dev"\n'
WORK = {
    "specs/2026-12/20261201-current/spec.md": "---\nstatus: active\n---\n",
    "specs/2026-12/20261202-experiment/context.md": "experiment\n",
    ".devkit/adaptive-dev.md": "checkpoint\n",
    "docs/notes.md": "user notes\n",
    ".devkit/config.local.toml": "# local settings\n",
}
SKILLS = ("spec", "adaptive-dev", "steer")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def _legacy_wheel(base: Path, cache: Path, name: str) -> Path:
    module = LEGACY[name].replace("-", "_")
    project = base / name
    _write(
        project / "pyproject.toml",
        f"""[project]
name = "{LEGACY[name]}"
version = "0.1.0"
[project.entry-points."devkit.bundles"]
{name} = "{module}"
[build-system]
requires = ["hatchling==1.27.0"]
build-backend = "hatchling.build"
""",
    )
    source = project / "src" / module
    _write(source / "__init__.py", "")
    bundle = source / "bundle"
    template_asset = template_selection = ""
    if name == "adaptive-dev":
        template_asset = """[[assets]]
id = "current-context-template"
kind = "document"
source = "templates/current-context.md"
"""
        template_selection = ', "current-context-template"'
        _write(bundle / "templates/current-context.md", "# Legacy checkpoint\n")
    _write(
        bundle / "bundle.toml",
        f"""schema = 1
name = "{name}"
version = "0.1.0"
default_preset = "core"
auto_select = {str(name == "spec").lower()}
[[assets]]
id = "{name}"
kind = "skill"
source = "skills/{name}"
[[assets]]
id = "roles"
kind = "document"
source = "roles"
{template_asset}[presets.core]
assets = ["{name}", "roles"{template_selection}]
""",
    )
    _write(bundle / f"skills/{name}/SKILL.md", f"---\nname: {name}\ndescription: Legacy entry\n---\n")
    roles = {"implementer": "implementer"}
    if name == "adaptive-dev":
        roles["planner"] = "role-worker"
    for role, carrier in roles.items():
        _write(
            bundle / f"roles/{role}.md",
            f"---\nrole: {role}\nsubagent: {carrier}\nskill: {name}\n---\nFollow the {name} {role} contract.\n",
        )
    return wheels.build_wheel(project, base / "wheels", cache=cache)


@dataclass(frozen=True)
class Runtime:
    python: Path
    lock: str

    def owned_files(self, package: str) -> set[str]:
        return set(
            subprocess.check_output(
                [
                    self.python,
                    "-c",
                    "from importlib.metadata import files; import sys; print(*files(sys.argv[1]))",
                    package,
                ],
                text=True,
            ).split()
        )

    def run(self, root: Path, *args: str, expected: int = 0) -> str:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("DEVKIT_", "PYTHONPATH", "VIRTUAL_ENV"))}
        result = subprocess.run(
            [self.python, "-m", "devkit_dist", *args, "-w", root],
            cwd=root,
            env={**env, "HOME": str(self.python.parents[1])},
            text=True,
            capture_output=True,
            check=False,
        )
        assert result.returncode == expected, (args, result.stdout, result.stderr)
        return result.stdout


def _runtime(base: Path, *artifacts: Path | str) -> Runtime:
    python = base / "bin/python"
    subprocess.run(["uv", "venv", base], check=True)
    subprocess.run(["uv", "pip", "install", "--python", python, *artifacts], check=True)
    lock = subprocess.check_output(["uv", "pip", "freeze", "--python", python], text=True)
    return Runtime(python, lock)


@pytest.fixture(scope="module")
def runtimes(tmp_path_factory: pytest.TempPathFactory, wheel_cache: Path) -> dict[str, Runtime]:
    base = tmp_path_factory.mktemp("runtimes")
    built = wheels.workspace_wheels(ROOT, ("packages/devkit-development",), base / "wheels", cache=wheel_cache)
    common = [p for p in built if not p.name.startswith("devkit_development-")]
    spec, adaptive = (_legacy_wheel(base, wheel_cache, key) for key in LEGACY)
    return {
        "none": _runtime(base / "docs-only", *common),
        "spec": _runtime(base / "sdd", *common, spec),
        "adaptive-dev": _runtime(base / "adaptive", *common, adaptive),
        "both": _runtime(base / "both", *common, spec, adaptive),
        "paired": _runtime(base / "paired", *built),
    }


def _consumer(root: Path, runtime: Runtime, presets: str = "") -> Path:
    _write(root / CONFIG, DEFAULT + "[presets]\n" + presets)
    _write(root / "requirements.lock", runtime.lock)
    for path, content in WORK.items():
        _write(root / path, content)
    (root / ".devkit/config.local.toml").chmod(0o600)
    runtime.run(root, "sync")
    return root


def _snapshot(root: Path) -> dict[Path, tuple[int, bytes]]:
    return {p.relative_to(root): (p.stat().st_mode, p.read_bytes()) for p in root.rglob("*") if p.is_file()}


def _selected(root: Path) -> set[str]:
    return set(json.loads((root / RECEIPT).read_text())["selection"]["presets"])


def _adopt(root: Path, old: Runtime, paired: Runtime) -> None:
    old.run(root, "sync", "--check")
    selected = _selected(root).intersection(LEGACY)
    assert selected
    assert False not in tomllib.loads((root / CONFIG).read_text())["presets"].values()
    old.run(root, "remove", *sorted(selected))
    # These fixtures have only the retired preset keys. Preserve the separate approach choice.
    (root / CONFIG).write_text(DEFAULT + "[presets]\n")
    (root / "requirements.lock").write_text(paired.lock)
    paired.run(root, "add", "development")
    paired.run(root, "sync", "--check")
    assert _selected(root).intersection({*LEGACY, "development"}) == {"development"}
    assert all((root / f".agents/skills/{skill}/SKILL.md").is_file() for skill in SKILLS)
    assert tomllib.loads((root / CONFIG).read_text())["development"]["approach"] == "adaptive-dev"
    assert all((root / path).read_text() == content for path, content in WORK.items())


@pytest.mark.parametrize("start", ["spec", "adaptive-dev", "both"])
def test_preview_and_replay(tmp_path: Path, runtimes: dict[str, Runtime], start: str) -> None:
    old, paired = runtimes[start], runtimes["paired"]
    presets = "" if start == "spec" else 'adaptive-dev = "core"\n'
    live = _consumer(tmp_path / "live", old, presets)
    original = _snapshot(live)
    assert _selected(live).intersection(LEGACY) == (set(LEGACY) if start == "both" else {start})
    preview = shutil.copytree(live, tmp_path / "preview")
    _adopt(preview, old, paired)
    changes = _snapshot(preview)
    assert original[Path("requirements.lock")] != changes[Path("requirements.lock")]
    assert original == _snapshot(live)
    _adopt(live, old, paired)
    assert _snapshot(live) == changes


def test_absence_and_objections_before_replay(tmp_path: Path, runtimes: dict[str, Runtime]) -> None:
    for name, presets in [("none", ""), ("adaptive-dev", ""), ("both", 'spec = false\nadaptive-dev = "core"\n')]:
        runtime = runtimes[name]
        root = _consumer(tmp_path / name, runtime, presets)
        before = _snapshot(root)
        installed = json.loads(runtime.run(root, "status", "--bundles"))["installed"]
        entries = {i["bundle"]: i for i in installed if i["bundle"] in LEGACY}
        if name == "both":
            assert entries["spec"]["opted_out"] and entries["adaptive-dev"]["selected"] == ["core"]
            # Rehearse the explicit opt-out path. Adopting would undo a recorded refusal.
            assert not (root / ".agents/skills/spec/SKILL.md").exists()
            assert (root / ".agents/skills/adaptive-dev/SKILL.md").is_file()
        else:
            assert set(entries) == (set() if name == "none" else {"adaptive-dev"})
            assert _selected(root).isdisjoint({*LEGACY, "development"})
        assert json.loads(runtime.run(root, "get-context", "docs"))["instructions"]
        assert _snapshot(root) == before


def test_mixed_pins_and_unowned_destination_stop_replay(tmp_path: Path, runtimes: dict[str, Runtime]) -> None:
    old, paired = runtimes["both"], runtimes["paired"]
    live = _consumer(tmp_path / "live", old, 'adaptive-dev = "core"\n')
    collision = ".agents/skills/steer/SKILL.md"
    _write(live / collision, "project instructions\n")
    original = _snapshot(live)
    # Read the proposed distributions' RECORDs separately. Installing them together would overwrite both packages.
    owned = paired.owned_files("devkit-development")
    for package in LEGACY.values():
        assert f"{package.replace('-', '_')}/__init__.py" in old.owned_files(package) & owned
    preview = shutil.copytree(live, tmp_path / "preview")
    old.run(preview, "remove", *LEGACY)
    (preview / CONFIG).write_text(DEFAULT + "[presets]\n")
    before = _snapshot(preview)
    error = json.loads(paired.run(preview, "add", "development", "--format", "json", expected=2))["error"]
    assert error["code"] == "SYNC_CONFLICT" and collision in error["advisory"]["target_files"]
    assert _snapshot(preview) == before
    assert _snapshot(live) == original


def test_override_rehearsal_and_failed_verification_restore(tmp_path: Path, runtimes: dict[str, Runtime]) -> None:
    old, paired = runtimes["adaptive-dev"], runtimes["paired"]
    root = _consumer(tmp_path / "live", old, 'adaptive-dev = "core"\n')
    old.run(root, "override", "create", "adaptive-dev:roles")
    overrides = root / ".devkit/overrides"
    source = Path("adaptive-dev/roles/implementer.md")
    delta = "Run the project smoke check.\n"
    original = (overrides / ".baseline" / source).read_text()
    (overrides / source).write_text(original + delta)
    old.run(root, "override", "create", "adaptive-dev:current-context-template")
    old_template = overrides / "adaptive-dev/templates/current-context.md"
    local_note = "Record the build profile.\n"
    old_template.write_text(old_template.read_text() + local_note)
    old.run(root, "sync")
    saved = shutil.copytree(root, tmp_path / "saved")
    before = _snapshot(root)
    _adopt(root, old, paired)
    paired.run(root, "override", "create", "development:adaptive-roles")
    target = Path("development/adaptive/roles/implementer.md")
    upstream = (overrides / ".baseline" / target).read_text()
    assert upstream != original
    assert (overrides / source).read_text() == original + delta
    (overrides / target).write_text(upstream + delta)
    paired.run(root, "override", "create", "development:current-context-template")
    template = overrides / "development/adaptive/templates/current-context.md"
    assert old_template.read_text() == "# Legacy checkpoint\n" + local_note
    template.write_text(template.read_text() + local_note)
    paired.run(root, "sync")
    paired.run(root, "sync", "--check")
    report = json.loads(paired.run(root, "adaptive", "extensions", "show", "--format", "json"))
    (role,) = [r for r in report["roles"] if r["id"] == "implementer"]
    assert root / role["file"] == overrides / target
    assets = json.loads(paired.run(root, "status", "--bundles"))["synchronized_assets"]
    (checkpoint,) = [a for a in assets if a["bundle"] == "development" and a["id"] == "current-context-template"]
    (selected,) = checkpoint["paths"]
    assert root / selected == template
    assert template.read_text().endswith(local_note)
    instructions = (root / ".agents/skills/adaptive-dev/references/current-context.md").read_text()
    assert selected in instructions and "synchronized_assets" in instructions
    # Inject a failed postcondition. Keep the failed tree for diagnosis and restore even absent paths.
    (root / ".agents/skills/spec/SKILL.md").write_text("unexpected projection")
    assert json.loads(paired.run(root, "status", expected=1))["errors"]
    root.rename(tmp_path / "failed")
    shutil.copytree(saved, root)
    assert _snapshot(root) == before
    assert (root / "requirements.lock").read_text() == old.lock
    restored = _runtime(tmp_path / "restored", "-r", root / "requirements.lock")
    assert restored.lock == old.lock
    restored.run(root, "sync", "--check")
    assert not json.loads(restored.run(root, "status"))["errors"]


def test_withdraw_edited_projection_and_reinstall(tmp_path: Path, runtimes: dict[str, Runtime]) -> None:
    paired = runtimes["paired"]
    root = _consumer(tmp_path / "live", paired)
    paired.run(root, "add", "development")
    paired.run(root, "override", "create", "development:roles")
    local = root / ".devkit/overrides/development/roles/implementer.md"
    custom = local.read_text() + "Check this repository's conventions.\n"
    local.write_text(custom)
    paired.run(root, "sync")
    edited = Path(".agents/skills/adaptive-dev/SKILL.md")
    (root / edited).write_text("# Keep my local instructions\n")
    report = json.loads(paired.run(root, "remove", "development", "--format", "json"))
    (notice,) = [n for n in report["notices"] if n["code"] == "ORPHAN_LEFT"]
    assert str(edited) in notice["advisory"]["target_files"]
    assert (root / edited).read_text() == "# Keep my local instructions\n"
    receipt = json.loads((root / RECEIPT).read_text())
    assert "development" not in _selected(root) and str(edited) not in receipt["files"]
    assert not any(asset["bundle"] == "development" for asset in receipt["assets"])
    assert local.read_text() == custom
    (root / edited).rename(tmp_path / "retained.md")
    for host in [".agents", ".claude"]:
        assert not any((root / host / f"skills/{skill}/SKILL.md").exists() for skill in SKILLS)
    assert all((root / path).read_text() == content for path, content in WORK.items())
    assert json.loads(runtimes["none"].run(root, "get-context", "docs"))["instructions"]
    paired.run(root, "add", "development")
    paired.run(root, "sync", "--check")
    assert all((root / path).read_text() == content for path, content in WORK.items())
    assert all((root / f".agents/skills/{skill}/SKILL.md").is_file() for skill in SKILLS)
    assert local.read_text() == custom


def _workflow(root: Path, prefix: str = "") -> None:
    _write(
        root / ".devkit/workflows/project.md",
        f"""---
id: project
schema_version: 1
stages:
  - id: scope-work
    role: {prefix}planner
    skills: [adaptive-dev]
    isolation: preferred
    exit: [tasks-exists]
  - id: perform-work
    role: {prefix}implementer
    skills: [adaptive-dev]
    isolation: preferred
    exit: [tasks-all-checked]
---
""",
    )


def _bindings(root: Path, runtime: Runtime, prefix: str = "") -> list[tuple[str, str, str]]:
    runtime.run(root, "workflow", "validate")
    roles = discover_roles(root, ".devkit/roles", load_receipt(root))
    assert roles is not None and not roles.problems
    report = json.loads(runtime.run(root, "workflow", "show", "project", "--format", "json"))
    bindings = []
    for stage in report["stages"]:
        key = stage["role"]
        role = roles.roles[key]
        assert stage["skills"] == ["adaptive-dev"] and role.subagent
        text = (root / role.path).read_text()
        bindings.append((key.removeprefix(prefix), role.subagent, text.replace(f"role: {prefix}", "role: ")))
    return bindings


def test_adaptive_stage_bindings_stop_replay_until_explicitly_mapped(
    tmp_path: Path, runtimes: dict[str, Runtime]
) -> None:
    old, paired = runtimes["adaptive-dev"], runtimes["paired"]
    live = _consumer(tmp_path / "live", old, 'adaptive-dev = "core"\n')
    _workflow(live)
    expected = _bindings(live, old)
    assert [(key, carrier) for key, carrier, _ in expected] == [
        ("planner", "role-worker"),
        ("implementer", "implementer"),
    ]
    original = _snapshot(live)
    preview = shutil.copytree(live, tmp_path / "preview")
    _adopt(preview, old, paired)
    assert "unknown role 'planner'" in paired.run(preview, "workflow", "validate", expected=1)
    roles = discover_roles(preview, ".devkit/roles", load_receipt(preview))
    assert roles is not None and "planner" not in roles.roles
    assert roles.roles["implementer"].path == ".devkit/managed/development/roles/implementer.md"
    assert (preview / roles.roles["implementer"].path).read_text() != expected[1][2]
    assert _snapshot(live) == original
    # Carry each original role under a distinct local identity. Never shadow an SDD stage.
    for root in [preview, live]:
        if root == live:
            assert _snapshot(live) == original
            _adopt(root, old, paired)
        for key, _, text in expected:
            _write(root / f".devkit/roles/project-{key}.md", text.replace(f"role: {key}", f"role: project-{key}"))
        _workflow(root, "project-")
        assert _bindings(root, paired, "project-") == expected
    assert _snapshot(live) == _snapshot(preview)
