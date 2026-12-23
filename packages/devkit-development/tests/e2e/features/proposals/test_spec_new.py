from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from devkit_spec.features.proposals import SKELETON_MARKER


def _devkit(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {key: value for key, value in os.environ.items() if not key.startswith("DEVKIT_")}
    return subprocess.run(
        [sys.executable, "-m", "devkit_dist", *args, "-w", str(root)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )


@pytest.mark.contract("CAP-DLV-delivery-workflows#explicit-task-authorization")
def test_a_new_bundle_passes_the_rules_and_starts_its_workflow(tmp_path: Path) -> None:
    """With the development bundle synced: RULE-id-convention and the other rules accept it, and its workflow begins."""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    assert _devkit(tmp_path, "add", "development").returncode == 0
    for args in (("demo",), ("crash", "--workflow", "sdd-spec-bugfix")):
        subprocess.run(["git", "-C", str(tmp_path), "symbolic-ref", "HEAD", f"refs/heads/dev-{args[0]}"], check=True)
        result = _devkit(tmp_path, "spec", "new", *args, "--format", "json")
        assert result.returncode == 0, result.stdout + result.stderr
        unit = json.loads(result.stdout)["dir"]
        result = _devkit(tmp_path, "workflow", "next", "--unit", unit, "--format", "json")
        assert result.returncode == 0, result.stdout + result.stderr
        payload = json.loads(result.stdout)
        assert payload["workflow"] == ("sdd-spec-bugfix" if "sdd-spec-bugfix" in args else "sdd-spec-feature")
        assert payload["stage"]["id"] == ("characterize" if "sdd-spec-bugfix" in args else "specify")
        assert "intent" in payload["done"]
        assert not any(request["id"] == "gate:plan-intent" for request in payload["requests"])
    result = _devkit(tmp_path, "rules", "check")
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.contract("CAP-DLV-spec-bundles#bugfix-bundles-start-with-spec-md-only")
def test_a_characterized_bugfix_bundle_passes_the_rules(tmp_path: Path) -> None:
    """A bugfix bundle has no tasks.md until plan-tasks, so its characterized spec.md alone is lint-clean."""
    subprocess.run(["git", "init", "-q", "-b", "dev-x", str(tmp_path)], check=True)
    assert _devkit(tmp_path, "add", "development").returncode == 0
    result = _devkit(
        tmp_path,
        "spec",
        "new",
        "x",
        "--workflow",
        "sdd-spec-bugfix",
        "--summary",
        "Saving an empty file works.",
        "--format",
        "json",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    unit = tmp_path / json.loads(result.stdout)["dir"]
    assert sorted(path.name for path in unit.iterdir()) == ["spec.md"]
    spec = unit / "spec.md"
    text = spec.read_text(encoding="utf-8").replace(SKELETON_MARKER + "\n", "")
    text = text.replace("### [AC-01] <scenario>", "### [AC-01] Saving an empty file no longer crashes")
    spec.write_text(text, encoding="utf-8")
    result = _devkit(tmp_path, "rules", "check", str(unit))
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.contract("CAP-DLV-spec-bundles#on-the-slugs-development-branch")
def test_spec_new_runs_on_the_slugs_development_branch(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", "-b", "main", str(tmp_path)], check=True)
    refused = _devkit(tmp_path, "spec", "new", "demo", "--format", "json")
    assert refused.returncode == 2 and json.loads(refused.stdout)["error"]["code"] == "SPEC_WRONG_BRANCH"
    assert "devkit worktree start dev-demo" in json.loads(refused.stdout)["error"]["advisory"]["fix"]
    assert not (tmp_path / "specs").exists()
