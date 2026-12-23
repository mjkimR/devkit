"""The extension imports without SDD, mounts exactly the kernel command groups and refuses content-only snapshot
export."""

import json
import subprocess
import sys
from pathlib import Path

from click.testing import CliRunner
from devkit_dist.features.distribution.cli.bundles import snapshot

from devkit_adaptive.cli import cli

PACKAGE = Path(__file__).resolve().parents[3]


def test_fresh_imports_do_not_load_spec():
    script = "import pkgutil,importlib,sys,json,devkit_adaptive; [importlib.import_module(m.name) for m in pkgutil.walk_packages(devkit_adaptive.__path__,devkit_adaptive.__name__+'.')]; print(json.dumps(list(sys.modules)))"
    result = subprocess.run([sys.executable, "-c", script], text=True, capture_output=True, check=True)
    assert not any(name == "devkit_spec" or name.startswith("devkit_spec.") for name in json.loads(result.stdout))


def test_snapshot_refuses_runtime_package(tmp_path):
    result = CliRunner().invoke(
        snapshot,
        [str(PACKAGE), "--to", str(tmp_path / "snapshot"), "--package", "snapshot-adaptive", "-w", str(tmp_path)],
    )
    assert result.exit_code == 2, result.output
    assert "BUNDLE_SNAPSHOT_UNSUPPORTED" in result.output


def test_help_lists_exactly_the_kernel_command_groups():
    """AC-02: ``devkit adaptive --help`` names boundary, context, extensions and plan, and no assignment group."""
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0, result.output
    commands = result.output.split("Commands:", 1)[1]
    names = [line.split()[0] for line in commands.splitlines() if line.strip()]
    assert names == ["boundary", "context", "extensions", "plan"]
    assert sorted(cli.commands) == ["boundary", "context", "extensions", "plan"]
