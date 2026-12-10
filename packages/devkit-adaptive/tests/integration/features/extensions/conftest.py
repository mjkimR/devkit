"""Synced fixture projects and command runners for the ``devkit adaptive extensions`` contracts.

Projects are synced in process with ``devkit_dist`` ``sync_project`` from bundle sources loaded as installed bundles:
the adaptive-dev kernel bundle, the fixture domain bundle (``tests/support/fixture_domain``) and any extra bundle a
test writes. That is the same planning, deployment and receipt writing ``devkit sync`` performs, without building
wheels; overrides go through ``create_override``.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from devkit_adaptive.features.extensions.cli.commands import extensions
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.override_commands import create_override
from devkit_dist.features.distribution.usecases.sync import sync_project

PACKAGE = Path(__file__).resolve().parents[4]
FIXTURE = PACKAGE / "tests/support/fixture_domain/src/fixture_domain/bundle"
KERNEL = PACKAGE / "src/devkit_adaptive/bundles/adaptive_dev/bundle"
AGENTS = ["claude-code"]


def _write_source(root: Path, name: str, extension: str | None, files: dict[str, str] | None = None) -> Path:
    """A bundle source named ``name`` under ``root``: every file of ``files`` is one ``document`` asset, a file under
    ``subagents/`` a ``subagent`` asset, and ``extension`` (when given) the ``adaptive/extension.toml`` asset."""
    source = root / name
    files = dict(files or {})
    if extension is not None:
        files["adaptive/extension.toml"] = extension
    manifest = [f'schema = 1\nname = "{name}"\nversion = "0.1.0"\ndefault_preset = "core"\n']
    ids = []
    for index, (relative, text) in enumerate(sorted(files.items())):
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        if relative.startswith("subagents/"):
            asset, kind = Path(relative).stem, "subagent"
        else:
            asset, kind = f"doc-{index}", "document"
        ids.append(asset)
        manifest.append(f'[[assets]]\nid = "{asset}"\nkind = "{kind}"\nsource = "{relative}"\n')
    manifest.append(f"[presets.core]\nassets = {json.dumps(ids)}\n")
    (source / "bundle.toml").write_text("\n".join(manifest))
    return source


def _subagent(role: str) -> str:
    """A valid host-neutral role contract for a ``subagent`` asset named ``role``."""
    return (
        f"---\nrole: {role}\ntitle: {role}\ndescription: Fixture subagent {role}.\nhosts:\n"
        "  claude-code:\n    status: native\n    tools: [Read]\n"
        "  codex:\n    status: emulated\n"
        "  antigravity:\n    status: unverified\n    tools: [view_file]\n"
        f"---\n\n# {role}\n\nReturn findings to the Host.\n"
    )


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout


@dataclass
class Project:
    """A synced Git project selecting adaptive-dev, the fixture domain bundle and ``extra`` bundles."""

    root: Path
    installed: list[InstalledBundle] = field(default_factory=list)

    def sync(self) -> None:
        sync_project(self.root, self.installed)

    def configure(self, table: str) -> None:
        """Append ``table`` (TOML under ``[tool.devkit-adaptive]``) to ``.devkit/config.toml``."""
        config = self.root / ".devkit/config.toml"
        config.write_text(config.read_text() + "\n" + table)

    def override(self, selector: str) -> None:
        create_override(self.root, self.installed, selector)


@pytest.fixture
def make_project(tmp_path: Path) -> Callable[..., Project]:
    def build(*extra: Path, fixture: bool = True, name: str = "project") -> Project:
        root = tmp_path / name
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        sources = [KERNEL, *([FIXTURE] if fixture else []), *extra]
        installed = [
            InstalledBundle(f"pkg-{index}", "0.1.0", load_bundle(source)) for index, source in enumerate(sources)
        ]
        presets = {item.bundle.name: ["core"] for item in installed}
        update_config(root, agents=AGENTS, presets=presets)
        project = Project(root, installed)
        project.sync()
        return project

    return build


@pytest.fixture
def fixture_copy(tmp_path: Path) -> Callable[[str], Path]:
    """A writable copy of the fixture domain bundle source under ``tmp_path/<name>``."""

    def copy(name: str = "fixture-source") -> Path:
        target = tmp_path / name
        shutil.copytree(FIXTURE, target)
        return target

    return copy


@dataclass
class Outcome:
    exit_code: int
    stdout: str
    stderr: str

    @property
    def document(self) -> dict[str, Any]:
        lines = self.stdout.splitlines()
        assert len(lines) == 1, self.stdout
        return json.loads(lines[0])

    def codes(self) -> list[str]:
        return [error["code"] for error in self.document["errors"]]


def _run(*args: str, expected: int | None = 0, text: bool = False) -> Outcome:
    """Invoke the ``extensions`` group; JSON output unless ``text``."""
    result = CliRunner().invoke(extensions, [*args, *([] if text else ["--format", "json"])])
    outcome = Outcome(result.exit_code, result.stdout, result.stderr)
    if expected is not None:
        assert result.exit_code == expected, result.output + repr(result.exception)
    return outcome


@pytest.fixture
def run() -> Callable[..., Outcome]:
    """``run(*args, expected=0, text=False)``: invoke the ``extensions`` group (JSON unless ``text``) and check the
    exit code (``expected=None`` skips the check)."""
    return _run


@pytest.fixture
def write_source(tmp_path: Path) -> Callable[..., Path]:
    """``write_source(name, extension, files=None)``: a bundle source under ``tmp_path/sources``."""
    return lambda name, extension, files=None: _write_source(tmp_path / "sources", name, extension, files)


@pytest.fixture
def subagent() -> Callable[[str], str]:
    """``subagent(role)``: a valid host-neutral role contract text."""
    return _subagent
