"""Selective-release fixture repository, cached builder and shared steps for the release integration tests.

``template`` builds the five-package fixture repository once per process; ``copy`` gives each test a private copy
with its own ``originals/`` and a baseline whose artifact URLs point at that copy. ``cached_build`` replaces
``scripts.releases.prepare.build`` with an equivalent builder that takes wheels from the shared
``distsupport.wheels`` cache; one test compares it with an uncached rebuild.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import uuid
from collections.abc import Callable
from pathlib import Path

import pytest
from distsupport import wheels

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from scripts.releases import identity, prepare

CONSTRAINTS = "scripts/releases/build-constraints.txt"
DEPENDENCIES = {
    "devkit-advisory": [],
    "devkit-core": ["devkit-advisory==0.1.0"],
    "devkit-cli": ["devkit-advisory==0.1.0"],
    "devkit-dist": ["devkit-core==0.1.0", "devkit-cli==0.1.0"],
    "devkit-agt": ["devkit-dist==0.1.0"],
}
# Member root of each fixture distribution, following the role layout (ADR-workspace-root-taxonomy).
ROOTS = {
    "devkit-advisory": "libs",
    "devkit-core": "libs",
    "devkit-cli": "libs",
    "devkit-dist": "packages",
    "devkit-agt": "packages",
}
Builder = Callable[[Path, dict, dict], dict]


def run(root: Path, *args: str) -> str:
    result = subprocess.run(args, cwd=root, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def changed(plan: dict) -> set[str]:
    return {n for n, e in plan["packages"].items() if e["disposition"] == "changed"}


def change_policy(root: Path) -> Path:
    policy = root / "packages/devkit-dist/src/devkit_dist/bundle/policy.md"
    policy.write_text("Changed policy.\n")
    return policy


def skip_sync(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stub the lock and ``devkit sync`` steps of preparation; the fixture has no devkit sync command."""
    actual = prepare.subprocess.run

    def invoke(args, **kwargs):
        if args in (["uv", "lock"], ["uv", "run", "--no-active", "devkit", "sync"]):
            return subprocess.CompletedProcess(args, 0)
        return actual(args, **kwargs)

    monkeypatch.setattr(prepare.subprocess, "run", invoke)


def finish(root: Path, baseline: Path, monkeypatch: pytest.MonkeyPatch, *, coordinated: bool = False) -> dict:
    # Fixture does not have the devkit sync command; exercise its failure/success boundary separately.
    skip_sync(monkeypatch)
    return prepare.prepare(root, baseline, coordinated=coordinated)


def build_tagged(root: Path, baseline: Path, tag: str, monkeypatch: pytest.MonkeyPatch) -> dict:
    """Commit and tag the prepared fixture, then run the release build with lock and handbook checks stubbed."""
    from scripts.releases.release import release

    run(root, "git", "init", "-q")
    run(root, "git", "add", ".")
    run(root, "git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "prepared")
    run(root, "git", "tag", tag)
    actual = subprocess.run

    def invoke(args, **kwargs):
        if args == ["uv", "lock", "--check"] or "scripts/handbook.py" in args:
            return subprocess.CompletedProcess(args, 0)
        return actual(args, **kwargs)

    monkeypatch.setattr(subprocess, "run", invoke)
    return release(root, tag, baseline, "fixture/repo")


def retire(baseline: Path, name: str = "devkit-mcp") -> None:
    """Add a completed baseline package that no workspace project contains or requires."""
    data = identity.inventory(baseline)
    source = data["packages"]["devkit-advisory"]
    filename = name.replace("-", "_") + "-" + source["version"] + "-py3-none-any.whl"
    data["packages"][name] = {
        **source,
        "path": "packages/" + name,
        "requires": [],
        "bundles": {},
        "artifact": {**source["artifact"], "filename": filename, "url": "file:///retired/" + filename},
    }
    identity.save(baseline, {k: v for k, v in data.items() if k != "digest"})


def cached_build(cache: Path) -> Builder:
    """Return a ``prepare.build`` equivalent whose ``uv build`` step goes through the content-addressed cache.

    It mirrors the product's snapshot layout (``<location>/<name>`` beside ``<location>/<name>-wheels``) and build
    command; ``test_cached_build_equals_uncached_rebuild`` guards the equivalence.
    """
    from devkit_dist.features.distribution.models.content import IGNORED_NAMES, IGNORED_SUFFIXES

    def build(root: Path, paths: dict, texts: dict) -> dict:
        builder = wheels.UvBuilder(
            options=("--no-sources", "--python", identity.RECIPE["python"], "--build-constraints", CONSTRAINTS),
            cwd=root,
        )
        location = root / "dist/selective-probes" / uuid.uuid4().hex
        location.mkdir(parents=True)
        result = {}
        for name, metadata in sorted(paths.items()):
            target = location / name
            shutil.copytree(
                metadata.parent,
                target,
                ignore=lambda _, names: [
                    n
                    for n in names
                    if n in IGNORED_NAMES or n.endswith(IGNORED_SUFFIXES) or n in {".venv", ".git", "dist"}
                ],
            )
            for relative, text in texts.items():
                original = root / relative
                if original.is_relative_to(metadata.parent):
                    (target / original.relative_to(metadata.parent)).write_text(text)
            result[name] = wheels.build_wheel(
                target, location / (name + "-wheels"), cache=cache, builder=builder, inputs=(root / CONSTRAINTS,)
            )
        return result

    return build


def _write_source(root: Path) -> None:
    root.mkdir()
    (root / "VERSION").write_text("0.1.1\n")
    (root / ".gitignore").write_text("dist/\n.venv/\nuv.lock\n")
    (root / "pyproject.toml").write_text('[tool.uv.workspace]\nmembers = ["libs/*", "packages/*"]\n')
    recipe = root / "scripts/releases"
    recipe.mkdir(parents=True)
    for name in ("recipe.json", "build-constraints.txt"):
        shutil.copyfile(ROOT / "scripts/releases" / name, recipe / name)
    for name, reqs in DEPENDENCIES.items():
        directory = root / ROOTS[name] / name
        module = directory / "src" / name.replace("-", "_")
        module.mkdir(parents=True)
        (module / "__init__.py").write_text('VALUE = "0.1.0 literal"\n')
        optional = ""
        if name == "devkit-agt":
            optional = '\n[project.optional-dependencies]\nsearch = ["devkit-dist[search]"]\ninactive = ["devkit-advisory==0.1.0; python_version > \'99\'"]\n'
        entry = ""
        if name == "devkit-dist":
            entry = '\n[project.scripts]\ndevkit = "devkit_dist:cli"\n[project.entry-points."devkit.bundles"]\ndemo = "devkit_dist"\n'
            (module / "__init__.py").write_text(
                'VALUE = "0.1.0 literal"\ndef cli():\n from importlib.metadata import version\n print(version("devkit-dist"))\n'
            )
            bundle = module / "bundle"
            bundle.mkdir()
            (bundle / "bundle.toml").write_text(
                'schema = 1\nname = "demo"\nversion = "0.1.0"\n[[assets]]\nid = "policy"\nkind = "document"\nsource = "policy.md"\n'
            )
            (bundle / "policy.md").write_text("Fixture policy.\n")
        (directory / "README.md").write_text("Fixture " + name + "\n")
        (directory / "pyproject.toml").write_text(
            '[project]\nname = "'
            + name
            + '"\nversion = "0.1.0"\nrequires-python = ">=3.12"\nreadme = "README.md"\n'
            + "dependencies = "
            + json.dumps(reqs)
            + "\n"
            + optional
            + entry
            + "\n[tool.uv.sources]\n"
            + "".join(f"{dep} = {{ workspace = true }}\n" for dep in DEPENDENCIES if dep != name)
            + '\n[build-system]\nrequires = ["hatchling==1.27.0"]\nbuild-backend = "hatchling.build"\n'
            + '\n[tool.hatch.build.targets.wheel]\npackages = ["src/'
            + name.replace("-", "_")
            + '"]\n'
        )


def _baseline_value(described: dict) -> dict:
    return {
        "schema": 1,
        "kind": "completed",
        "release": "0.1.0",
        "source_sha": "a" * 40,
        "recipe": identity.RECIPE,
        "packages": described,
        "extras": {},
    }


_TEMPLATES: dict[Path, Path] = {}


def template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Build the read-only fixture repository (``source/`` and ``originals/``) once per process and return it."""
    cache = wheels.session_cache_dir(tmp_path_factory)
    if cache in _TEMPLATES:
        return _TEMPLATES[cache]
    base = tmp_path_factory.mktemp("release-template")
    root = base / "source"
    _write_source(root)
    described, built = prepare.describe(root, identity.workspace(root), {}, cached_build(cache))
    originals = base / "originals"
    originals.mkdir()
    for name, entry in described.items():
        path = originals / built[name].name
        shutil.copyfile(built[name], path)
        entry["artifact"] = {"filename": path.name, "url": path.as_uri(), "sha256": identity.sha(path)}
    identity.save(root / "scripts/releases/baseline.json", _baseline_value(described))
    # Build probes are disposable; copies start without them as a freshly written repository did.
    shutil.rmtree(root / "dist")
    _TEMPLATES[cache] = base
    return base


def copy(template_dir: Path, tmp_path: Path) -> tuple[Path, Path, Path]:
    """Copy the template into ``tmp_path`` and point the baseline's artifact URLs at the copied originals."""
    root = tmp_path / "source"
    originals = tmp_path / "originals"
    shutil.copytree(template_dir / "source", root)
    shutil.copytree(template_dir / "originals", originals)
    baseline = root / "scripts/releases/baseline.json"
    data = json.loads(baseline.read_text())
    for entry in data["packages"].values():
        entry["artifact"]["url"] = (originals / entry["artifact"]["filename"]).as_uri()
    identity.save(baseline, {k: v for k, v in data.items() if k != "digest"})
    return root, baseline, originals
