"""``RULE-code-entrypoints``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
from devkit_agt.features.rules import RuleContext, Violation, evaluate_rules, git_snapshot
from devkit_agt.features.rules.services.testing import check, load_rule, write_files

RULE = load_rule(__file__)
VALID = "docs/behavior/capabilities/test/CAP-TEST-valid.md"
USECASE = "docs/behavior/usecases/test/UC-invalid.md"


def _found(violations: list[Violation]) -> list[tuple[str, int, str]]:
    """``(file, line, message)`` of the violations that remain (not fixed)."""
    return [(v.file, v.line, v.message) for v in violations if not v.fixed]


def test_existing_paths_pass(tmp_path: Path) -> None:
    files = {
        "src/main.go": "package main",
        VALID: "---\nid: CAP-TEST-valid\nentrypoints: [src/, ./src/main.go, .]\n---\n",
        "docs/behavior/usecases/test/UC-absent.md": "---\nid: UC-absent\n---\n",
        "docs/behavior/usecases/test/UC-empty.md": "---\nid: UC-empty\nentrypoints: []\n---\n",
        "docs/packages/api/behavior/capabilities/core/CAP-CORE-a.md": "---\nid: CAP-CORE-a\nentrypoints: [src/main.go]\n---\n",
    }
    assert check(RULE, tmp_path, files) == []


@pytest.mark.parametrize(
    ("value", "message"),
    [
        ("'[missing]'", "entrypoints must be an array of path strings"),
        ("null", "entrypoints must be an array of path strings"),
        ("{file: src}", "entrypoints must be an array of path strings"),
        ("[42]", "entrypoints must contain only path strings"),
        ("['']", "invalid entrypoint '': use a literal workspace-relative path"),
        ("['../src']", "invalid entrypoint '../src': parent traversal is forbidden"),
        ("['/src']", "invalid entrypoint '/src': use a literal workspace-relative path"),
        ("['src/*']", "invalid entrypoint 'src/*': use a literal workspace-relative path"),
        ("['missing']", "Dead code entrypoint: 'missing' (missing or outside workspace)"),
    ],
)
def test_invalid_declarations(tmp_path: Path, value: str, message: str) -> None:
    files = {USECASE: f"---\nid: UC-invalid\nentrypoints: {value}\n---\n"}
    assert _found(check(RULE, tmp_path, files)) == [(USECASE, 3, message)]


def test_lines_point_at_items(tmp_path: Path) -> None:
    files = {
        "src/a.py": "",
        USECASE: "---\nid: UC-invalid\ntitle: x\nentrypoints:\n  - src/a.py\n  - src/gone.py\n---\n",
    }
    assert [(line, message) for _, line, message in _found(check(RULE, tmp_path, files))] == [
        (6, "Dead code entrypoint: 'src/gone.py' (missing or outside workspace)")
    ]


def test_symlink_outside_workspace_is_dead(tmp_path: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    outside = tmp_path_factory.mktemp("outside")
    os.symlink(outside, tmp_path / "escape")
    files = {USECASE: "---\nid: UC-invalid\nentrypoints: [escape]\n---\n"}
    assert len(_found(check(RULE, tmp_path, files))) == 1


@pytest.mark.contract("CAP-TRACE-code-entrypoints#entrypoint-bearing-paths")
def test_only_targets_and_bearing_documents(tmp_path: Path) -> None:
    files = {
        USECASE: "---\nid: UC-invalid\nentrypoints: [missing]\n---\n",
        "docs/direction/decisions/2026-10/20261001-x.md": "---\nid: ADR-x\nentrypoints: [missing]\n---\n",
        "docs/reference/materials/MAT-x.md": "---\nid: MAT-x\nentrypoints: [missing]\n---\n",
        VALID: "---\nid: CAP-TEST-valid\n---\n",
    }
    assert [file for file, _, _ in _found(check(RULE, tmp_path, files))] == [USECASE]
    assert check(RULE, tmp_path, targets=[VALID]) == []
    assert len(_found(check(RULE, tmp_path, targets=[USECASE]))) == 1


def _git_env(root: Path) -> dict[str, str]:
    """The environment without inherited ``GIT_*`` variables, with discovery stopped above ``root``."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return env | {"GIT_CEILING_DIRECTORIES": str(root.resolve().parent)}


@pytest.fixture
def isolated_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the git calls of ``git_snapshot`` on ``tmp_path`` whatever ``GIT_*`` the test run inherits."""
    for name in [k for k in os.environ if k.startswith("GIT_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.resolve().parent))


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, env=_git_env(root))


@pytest.mark.usefixtures("isolated_git")
def test_deleting_declared_code_is_caught_without_touching_the_document(tmp_path: Path) -> None:
    """A snapshot run (``check --staged``/``--ci``) reads the deletion from ``ctx.snapshot``."""
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    write_files(
        tmp_path,
        {
            "src/app/run.py": "x = 1\n",
            "src/keep.py": "y = 1\n",
            "docs/behavior/capabilities/core/CAP-CORE-a.md": "---\nid: CAP-CORE-a\nstatus: active\nentrypoints: [src/app/]\n---\n",
            "docs/behavior/capabilities/core/CAP-CORE-b.md": (
                "---\nid: CAP-CORE-b\nstatus: active\nentrypoints: [src/keep.py]\n---\n"
            ),
        },
    )
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "base")
    _git(tmp_path, "rm", "-q", "-r", "src/app")
    _git(tmp_path, "add", "-A")
    snapshot = git_snapshot(tmp_path, staged=True)
    ctx = RuleContext(workspace_root=tmp_path, changed_files=list(snapshot.changed), snapshot=snapshot)
    result = evaluate_rules(ctx, [RULE])
    assert result.errors == []
    found = [(v.file, v.message) for v in result.violations]
    assert [file for file, _ in found] == ["docs/behavior/capabilities/core/CAP-CORE-a.md"]
    assert "Dead code entrypoint" in found[0][1]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#entrypoint-bearing-paths")
def test_bundle_design_anchors_are_checked_in_every_docs_root(tmp_path: Path) -> None:
    design = "docs/system/designs/core/DESIGN-x/design.md"
    package = "docs/packages/api/system/designs/core/DESIGN-y/design.md"
    files = {
        "src/main.go": "package main",
        design: "---\nid: DESIGN-x\nentrypoints: [src/main.go, src/gone.go]\n---\n",
        package: "---\nid: DESIGN-y\nentrypoints: [src/missing/]\n---\n",
        "docs/system/designs/core/DESIGN-x/notes.md": "---\nentrypoints: [src/ignored.go]\n---\nDESIGN-x\n",
        "docs/system/designs/DESIGN-flat.md": "---\nid: DESIGN-flat\nentrypoints: [src/ignored.go]\n---\n",
    }
    assert _found(check(RULE, tmp_path, files)) == [
        (package, 3, "Dead code entrypoint: 'src/missing/' (missing or outside workspace)"),
        (design, 3, "Dead code entrypoint: 'src/gone.go' (missing or outside workspace)"),
    ]


PLANNED = "docs/behavior/capabilities/core/CAP-CORE-planned.md"
RETIRED = "docs/behavior/capabilities/core/CAP-CORE-retired.md"


@pytest.mark.contract("CAP-TRACE-code-entrypoints#planned-entrypoints")
def test_a_planned_document_keeps_only_the_declaration_checks(tmp_path: Path) -> None:
    files = {
        PLANNED: "---\nid: CAP-CORE-planned\nstatus: ' Planned'\nentrypoints:\n  - src/later.py\n  - 42\n  - src/*\n---\n",
        RETIRED: "---\nid: CAP-CORE-retired\nstatus: retired\nentrypoints: [src/gone.py]\n---\n",
    }
    assert sorted(_found(check(RULE, tmp_path, files))) == [
        (PLANNED, 6, "entrypoints must contain only path strings"),
        (PLANNED, 7, "invalid entrypoint 'src/*': use a literal workspace-relative path"),
        (RETIRED, 4, "Dead code entrypoint: 'src/gone.py' (missing or outside workspace)"),
    ]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#planned-entrypoints")
@pytest.mark.usefixtures("isolated_git")
def test_a_snapshot_deletion_is_not_reported_on_a_planned_document(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    write_files(
        tmp_path,
        {
            "src/app/run.py": "x = 1\n",
            PLANNED: "---\nid: CAP-CORE-planned\nstatus: planned\nentrypoints: [src/app/]\n---\n",
            RETIRED: "---\nid: CAP-CORE-retired\nstatus: retired\nentrypoints: [src/app/]\n---\n",
        },
    )
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "base")
    _git(tmp_path, "rm", "-q", "-r", "src/app")
    snapshot = git_snapshot(tmp_path, staged=True)
    ctx = RuleContext(workspace_root=tmp_path, changed_files=list(snapshot.changed), snapshot=snapshot)
    assert [v.file for v in evaluate_rules(ctx, [RULE]).violations] == [RETIRED]


@pytest.mark.contract("CAP-TRACE-code-entrypoints#entrypoint-bearing-paths", "CAP-DOCS-document-model#logical-path")
def test_archived_documents_are_checked_as_in_place(tmp_path: Path) -> None:
    capability = "docs/_archive/behavior/capabilities/a/CAP-A-x.md"
    design = "docs/packages/pkg/_archive/system/designs/a/DESIGN-x/design.md"
    files = {
        capability: "---\nid: CAP-A-x\nstatus: retired\nentrypoints: [src/gone.py]\n---\n",
        design: "---\nid: DESIGN-x\nstatus: retired\nentrypoints: [src/gone/]\n---\n",
        "docs/packages/pkg/_archive/system/designs/a/DESIGN-x/notes.md": "---\nentrypoints: [src/ignored.py]\n---\nDESIGN-x\n",
        "docs/_archive/direction/decisions/2026-12/20261207-x.md": "---\nid: ADR-x\nentrypoints: [src/ignored.py]\n---\n",
    }
    assert _found(check(RULE, tmp_path, files)) == [
        (capability, 4, "Dead code entrypoint: 'src/gone.py' (missing or outside workspace)"),
        (design, 4, "Dead code entrypoint: 'src/gone/' (missing or outside workspace)"),
    ]
