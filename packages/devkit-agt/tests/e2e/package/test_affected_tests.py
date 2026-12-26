"""`just test-affected` selects the tests a change can affect and hands them to the module script."""

from __future__ import annotations

import importlib.util
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
from click.testing import CliRunner
from devkit.advisory import AdvisoryError

ROOT = Path(__file__).resolve().parents[5]
TESTS = "packages/devkit-agt/tests"
DIST_TESTS = "packages/devkit-dist/tests"
CITATIONS = "tools/devkit-dev/tests/integration/test_bundle_citations.py"


@pytest.fixture(scope="module")
def affected() -> ModuleType:
    spec = importlib.util.spec_from_file_location("affected_tests", ROOT / "scripts/affected_tests.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["affected_tests"] = module  # dataclasses resolve their module while the class is created
    spec.loader.exec_module(module)
    vars(module)["Workspace"] = _root_memo(module.Workspace)  # _select builds it by its global name
    return module


def _root_memo(workspace: type) -> type:
    """``workspace`` with one shared instance for the repository ROOT; any other root builds afresh.

    ROOT is never written by these tests, so its inventory and per-file caches stay valid for the module.
    """

    class RootMemoWorkspace(workspace):
        _shared: RootMemoWorkspace | None = None

        def __new__(cls, root: Path) -> RootMemoWorkspace:
            if root == ROOT and cls._shared is not None:
                return cls._shared
            return super().__new__(cls)

        def __init__(self, root: Path) -> None:
            if self is type(self)._shared:
                return
            super().__init__(root)
            if root == ROOT:
                type(self)._shared = self

    return RootMemoWorkspace


def test_a_change_selects_its_area_and_the_areas_that_import_it(affected: ModuleType) -> None:
    selection = affected.select(
        ROOT, ["packages/devkit-agt/src/devkit_agt/features/worktree/usecases/lifecycle.py"], tier="all"
    )
    assert selection.mode == "partial"
    assert selection.reason == "devkit_agt.features.worktree"
    assert {
        f"{TESTS}/e2e/features/worktree/test_lifecycle.py",
        "packages/devkit-development/tests/e2e/features/delivery/test_integration.py",
    } <= set(selection.paths)
    assert not any(path.startswith(f"{TESTS}/integration/features/gate/") for path in selection.paths)


def test_a_leaf_area_selects_no_unrelated_area(affected: ModuleType) -> None:
    selection = affected.select(ROOT, ["packages/devkit-agt/src/devkit_agt/features/gate/usecases/runner.py"])
    assert selection.mode == "partial"
    assert f"{TESTS}/integration/features/gate/test_config.py" in selection.paths
    assert not any(
        path.startswith(
            (
                f"{TESTS}/integration/features/worktree/",
                f"{TESTS}/integration/features/integration/",
                f"{DIST_TESTS}/integration/features/distribution/",
            )
        )
        for path in selection.paths
    )
    assert set(affected.SOURCE_TREE_TESTS) <= set(selection.paths)
    assert (
        f"{DIST_TESTS}/integration/adapters/test_cli.py" in selection.paths
    )  # scans every source file for stdout kinds


def test_a_devkit_dist_area_selects_the_devkit_agt_areas_that_import_it(affected: ModuleType) -> None:
    selection = affected.select(
        ROOT, ["packages/devkit-dist/src/devkit_dist/features/host/services/configuration.py"], tier="all"
    )
    assert selection.mode == "partial"
    assert selection.reason == "devkit_dist.features.host"
    # test_post_sync imports devkit_dist.features.distribution, which imports devkit_dist.features.host.
    assert {
        f"{DIST_TESTS}/integration/features/host/test_hooks.py",
        f"{TESTS}/e2e/features/gate/test_post_sync.py",
    } <= set(selection.paths)
    assert set(affected.SOURCE_TREE_TESTS) <= set(selection.paths)


def test_a_devkit_dist_helper_carries_its_dependencies(affected: ModuleType) -> None:
    # tests/distribution imports distsupport.distribution at module level.
    selection = affected.select(
        ROOT, ["packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/engines.py"]
    )
    assert any(path.startswith(f"{DIST_TESTS}/integration/features/distribution/test_") for path in selection.paths)


def test_a_shared_helper_imported_at_module_level_carries_its_dependencies(affected: ModuleType) -> None:
    # tests/workflow imports testsupport.gate at module level, which imports devkit_agt.features.gate.
    selection = affected.select(ROOT, ["packages/devkit-agt/src/devkit_agt/features/gate/usecases/runner.py"])
    assert f"{TESTS}/integration/features/workflow/test_hygiene_authoring.py" in selection.paths


@pytest.mark.parametrize(
    "path",
    [
        "libs/devkit-core/src/devkit_core/core/git.py",
        "packages/devkit-dist/src/devkit_dist/adapters/cli.py",
        "libs/devkit-advisory/src/devkit/advisory/error.py",
        "packages/devkit-dist/src/devkit_dist/cli.py",
        "packages/devkit-dist/src/devkit_dist/__main__.py",
        "packages/devkit-development/pyproject.toml",
        "pyproject.toml",
        "uv.lock",
        "packages/devkit-development/tests/conftest.py",
        "packages/devkit-agt/tests/support/testsupport/gate.py",
        "packages/devkit-dist/tests/support/distsupport/distribution.py",
    ],
)
def test_shared_foundations_select_the_full_suite(affected: ModuleType, path: str) -> None:
    selection = affected.select(ROOT, ["docs/README.md", path])
    assert (selection.mode, selection.reason) == ("full", path)
    assert selection.paths
    assert not any("/tests/e2e/" in p for p in selection.paths)
    assert any("/rules/" in p for p in selection.paths)


def test_an_unmapped_path_selects_the_full_suite(affected: ModuleType) -> None:
    selection = affected.select(ROOT, ["new-directory/tool.py", "specs/x.md"])
    assert (selection.mode, selection.reason) == ("full", "new-directory/tool.py")


@pytest.mark.parametrize("path", [".claude/skills/x/SKILL.md", ".agents/skills/x.md", "tests/e2e/smoke_integration.py"])
def test_files_no_test_reads_select_nothing(affected: ModuleType, path: str) -> None:
    selection = affected.select(ROOT, [path, "README.md", "packages/devkit-docs/README.md"])
    assert (selection.mode, selection.paths, selection.reason) == ("none", (), "untested")


# AC-04 (SPEC-select-tests-by-read-document-paths): guides/ selects the tests that read it by literal path.
def test_guides_select_the_tests_that_read_them(affected: ModuleType) -> None:
    selection = affected.select(ROOT, ["guides/install.md", "README.md", ".claude/skills/x/SKILL.md"])
    assert (selection.mode, selection.paths, selection.reason) == (
        "partial",
        ("bundles/devkit-catalog/tests/integration/bundles/test_deep_research.py",),
        "reads",
    )


@pytest.mark.parametrize(
    "path", ["docs/behavior/capabilities/gate/CAP-GATE-commit-gates.md", "docs/behavior/usecases-other/README.md"]
)
def test_docs_select_the_tests_that_read_them(affected: ModuleType, path: str) -> None:
    selection = affected.select(ROOT, [path])
    assert selection.paths == tuple(
        sorted(
            (
                "packages/devkit-docs/tests/integration/package/test_documented_codes.py",
                "packages/devkit-development/tests/integration/package/test_documented_codes.py",
                "packages/devkit-development/tests/integration/package/test_adaptive_documented_codes.py",
                f"{TESTS}/integration/features/rules/test_docs.py",
                f"{TESTS}/integration/package/test_documented_codes.py",
                f"{TESTS}/integration/features/workflow/test_library.py",
                CITATIONS,
            )
        )
    )


# AC-06 (SPEC-generated-conflicts-follow-ups)
@pytest.mark.parametrize("path", ["specs/2026-10/x/spec.md", "specs/2026-10/x/envelopes/worker-01.yaml"])
def test_spec_records_select_the_bundle_citation_test(affected: ModuleType, path: str) -> None:
    selection = affected.select(ROOT, [path, "README.md"])
    assert (selection.mode, selection.paths, selection.reason) == ("partial", (CITATIONS,), "specs/")
    assert (ROOT / CITATIONS).is_file()


@pytest.mark.parametrize(
    "path",
    ["docs/behavior/usecases/delivery/UC-advance-an-idea.md", "docs/behavior/usecases/delivery/UC-deleted.md"],
)
def test_usecase_changes_select_the_repository_parser_only_in_addition_to_doc_tests(
    affected: ModuleType, path: str
) -> None:
    ordinary = affected.select(ROOT, ["docs/behavior/capabilities/gate/CAP-GATE-commit-gates.md"])
    selection = affected.select(ROOT, [path])
    assert selection.mode == "partial"
    assert set(selection.paths) == set(ordinary.paths) | {
        "packages/devkit-docs/tests/integration/features/governance/test_ux_repository_usecases.py"
    }


def test_architecture_config_alone_selects_structure_rule_and_integration_tests(affected: ModuleType) -> None:
    selection = affected.select(ROOT, [".devkit/architecture.toml"])
    assert selection.mode == "partial"
    assert selection.reason == ".devkit/architecture.toml"
    # The DATA rows, plus the tests whose layering helpers read the file
    # (AC-01, SPEC-select-tests-by-read-document-paths).
    assert selection.paths == (
        f"{TESTS}/integration/package/test_layering.py",
        f"{TESTS}/integration/package/test_mounted_commands.py",
        f"{DIST_TESTS}/integration/cli/test_cli_imports.py",
        f"{DIST_TESTS}/unit/architecture/test_layering.py",
        "tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/tests",
        "tools/devkit-dev/tests",
    )
    assert (ROOT / "tools/devkit-dev/tests/integration/test_architecture.py").is_file()
    config = affected.select(ROOT, [".devkit/config.toml"])
    assert (config.mode, config.paths, config.reason) == (
        "partial",
        (CITATIONS, "tools/devkit-dev/tests/integration/test_handbook_script.py"),
        "reads",
    )


def test_script_with_e2e_target_respects_explicit_tier(affected: ModuleType) -> None:
    assert affected.select(ROOT, ["scripts/affected_tests.py"]).mode == "none"
    selection = affected.select(ROOT, ["scripts/affected_tests.py"], tier="e2e")
    assert selection.mode == "partial"
    assert selection.reason == "scripts/affected_tests.py"
    assert selection.paths == (f"{TESTS}/e2e/package/test_affected_tests.py",)


# The Adaptive snapshot test supplies the entire paired package to the content-only exporter.
PACKAGE_READER = "packages/devkit-development/tests/integration/package/test_runtime.py"


def test_paired_package_readme_selects_its_snapshot_reader(affected: ModuleType) -> None:
    selection = affected.select(ROOT, ["packages/devkit-development/README.md"])
    assert (selection.mode, selection.paths, selection.reason) == ("partial", (PACKAGE_READER,), "reads")


def test_changed_tests_select_themselves_and_helpers_their_directory(affected: ModuleType) -> None:
    selection = affected.select(
        ROOT,
        [
            "packages/devkit-development/tests/integration/features/scope/fixture.json",
            f"{TESTS}/e2e/features/gate/test_hooks.py",
            f"{TESTS}/integration/features/gate/test_deleted_meanwhile.py",
        ],
        tier="all",
    )
    assert selection.paths == (
        f"{TESTS}/e2e/features/gate/test_hooks.py",
        "packages/devkit-development/tests/integration/features/scope",
        PACKAGE_READER,
    )


def test_paths_inside_a_selected_directory_are_covered(affected: ModuleType) -> None:
    scope = "packages/devkit-development/tests/integration/features/scope"
    selection = affected.select(ROOT, [f"{scope}/support.py", f"{scope}/test_flow.py"])
    assert selection.paths == (scope, PACKAGE_READER)


def git(repo: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    command = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args]
    return subprocess.run(command, capture_output=True, text=True, check=True, env=env).stdout


def test_every_kind_of_change_is_collected(affected: ModuleType, tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    for name in ("kept", "renamed", "deleted", "staged", "unstaged"):
        (tmp_path / name).write_text(name)
    (tmp_path / ".gitignore").write_text("ignored\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "base")
    git(tmp_path, "switch", "-q", "-c", "dev")
    (tmp_path / "committed").write_text("new")
    git(tmp_path, "mv", "renamed", "moved")
    git(tmp_path, "rm", "-q", "deleted")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "work")
    git(tmp_path, "switch", "-q", "main")
    (tmp_path / "main-only").write_text("later")
    git(tmp_path, "add", "main-only")
    git(tmp_path, "commit", "-q", "-m", "base moves on")
    git(tmp_path, "switch", "-q", "dev")
    (tmp_path / "staged").write_text("changed")
    git(tmp_path, "add", "staged")
    (tmp_path / "unstaged").write_text("changed")
    (tmp_path / "untracked").write_text("new")
    (tmp_path / "ignored").write_text("new")

    assert affected.changed_paths(tmp_path, "main") == [
        "committed",
        "deleted",
        "moved",
        "renamed",
        "staged",
        "unstaged",
        "untracked",
    ]


def test_an_unknown_base_is_refused(affected: ModuleType, tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "base")
    with pytest.raises(AdvisoryError) as raised:
        affected.changed_paths(tmp_path, "nosuch")
    assert raised.value.code == "TEST_BASE_UNKNOWN"
    assert raised.value.fix == "git branch --all --list"
    assert raised.value.input_error


def test_the_command_reports_an_unknown_base_and_runs_nothing() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/affected_tests.py"), "--base", "refs/heads/no-such-base-ref"],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert result.returncode == 2
    assert "[ERROR]" in result.stderr
    assert "TEST_BASE_UNKNOWN" in result.stderr
    assert result.stdout == ""


def test_the_command_refuses_a_bare_setting_and_names_the_automatic_fallback() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/affected_tests.py"), "mode=full"],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert result.returncode == 2
    assert "TEST_ARGUMENT_UNKNOWN" in result.stderr
    assert "mode=full" in result.stderr
    assert "automatic" in result.stderr
    assert result.stdout == ""


@pytest.mark.parametrize("args", [("mode=full",), ("-n0", "tier=e2e"), ("-x", "mode=full"), ("-v", "-s", "tier=e2e")])
def test_a_bare_setting_is_refused(affected: ModuleType, args: tuple[str, ...]) -> None:
    with pytest.raises(AdvisoryError) as raised:
        affected.refuse_settings(args)
    assert raised.value.code == "TEST_ARGUMENT_UNKNOWN"
    assert raised.value.fix == "just test-affected"
    assert raised.value.input_error


def test_an_option_value_with_an_equals_sign_passes(affected: ModuleType) -> None:
    affected.refuse_settings(("-o", "addopts=", "-k", "foo", "--maxfail=1"))


@pytest.mark.parametrize("option", ["-k", "-m", "-o", "-p", "-c", "-W", "-n", "-r"])
def test_a_value_after_a_value_taking_short_option_passes(affected: ModuleType, option: str) -> None:
    affected.refuse_settings(("-x", option, "key=value"))


@pytest.fixture
def command(affected: ModuleType, monkeypatch: pytest.MonkeyPatch) -> list[list[str]]:
    """Runs of the command record their hand-off instead of replacing the test process."""
    handed: list[list[str]] = []
    monkeypatch.setattr(affected, "_replace_process", handed.append)
    return handed


def invoke(affected: ModuleType, monkeypatch: pytest.MonkeyPatch, changed: list[str], *args: str) -> list[str]:
    monkeypatch.setattr(affected, "changed_paths", lambda root, base: changed)
    result = CliRunner().invoke(affected.main, list(args))
    assert result.exit_code == 0, result.output
    return result.output.splitlines()


def deferred_line(count: int, base: str = "main") -> str:
    return f'[TEST_DEFERRED: tier=e2e count={count} command="just test-affected --base {base} --tier e2e"]'


def test_list_prints_the_selection_without_running(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    lines = invoke(affected, monkeypatch, ["docs/x.md"], "--list", "--base", "dev")
    assert lines[0] == "[TEST_SELECTION: mode=partial base=dev changed=1 paths=7 reason=docs/]"
    assert lines[1:] == [f"[TEST_PATH: {path}]" for path in affected.select(ROOT, ["docs/x.md"]).paths]
    assert command == []


def test_a_partial_selection_runs_its_paths_with_the_pytest_arguments(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    lines = invoke(affected, monkeypatch, ["scripts/module.sh"], "--", "-k", "foo", "-n0")
    assert lines == [
        "[TEST_SELECTION: mode=partial base=main changed=1 paths=1 reason=scripts/module.sh]",
        deferred_line(1),
    ]
    script = str(ROOT / "scripts/module.sh")
    assert command == [
        ["bash", script, "test", "all", f"{TESTS}/integration/package/test_module_script.py", "-k", "foo", "-n0"]
    ]


def test_a_full_selection_runs_the_whole_suite(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    lines = invoke(affected, monkeypatch, ["uv.lock"], "-n0")
    paths = affected.select(ROOT, ["uv.lock"]).paths
    assert lines == [
        f"[TEST_SELECTION: mode=full base=main changed=1 paths={len(paths)} reason=uv.lock]",
        deferred_line(len(affected.select(ROOT, ["uv.lock"], tier="e2e").paths)),
    ]
    assert command == [["bash", str(ROOT / "scripts/module.sh"), "test", "all", *paths, "-n0"]]
    assert all("/tests/e2e/" not in p for p in paths)


def test_an_empty_selection_runs_nothing(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    lines = invoke(affected, monkeypatch, [".claude/x.md"])
    assert lines == ["[TEST_SELECTION: mode=none base=main changed=1 paths=0 reason=untested]"]
    assert command == []


FRONTEND = "extensions/devkit-viewer/frontend/src/App.svelte"
FRONTEND_LINE = (
    "[FRONTEND_CHECK: just viewer install && just viewer lint && just viewer check && just viewer test"
    " && just viewer build]"
)


def test_a_frontend_only_change_runs_no_pytest(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    selection = affected.select(ROOT, [FRONTEND])
    assert (selection.mode, selection.paths, selection.reason, selection.frontend) == ("none", (), "frontend", True)
    lines = invoke(affected, monkeypatch, [FRONTEND])
    assert lines == ["[TEST_SELECTION: mode=none base=main changed=1 paths=0 reason=frontend]", FRONTEND_LINE]
    assert command == []


# AC-04 (SPEC-select-tests-by-read-document-paths): a frontend path a test reads selects it and keeps the check.
def test_a_frontend_path_a_test_reads_selects_it_and_keeps_the_frontend_check(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    reader = f"{TESTS}/integration/package/test_viewer_script.py"
    selection = affected.select(ROOT, ["scripts/viewer.sh"])
    assert (selection.mode, selection.paths, selection.reason, selection.frontend) == (
        "partial",
        (reader,),
        "frontend",
        True,
    )
    lines = invoke(affected, monkeypatch, ["scripts/viewer.sh"])
    assert lines == ["[TEST_SELECTION: mode=partial base=main changed=1 paths=1 reason=frontend]", FRONTEND_LINE]
    assert command == [["bash", str(ROOT / "scripts/module.sh"), "test", "all", reader]]


def test_a_mixed_change_keeps_the_other_selection(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    gate = "packages/devkit-agt/src/devkit_agt/features/gate/usecases/runner.py"
    alone = affected.select(ROOT, [gate])
    mixed = affected.select(ROOT, [gate, FRONTEND])
    assert (mixed.mode, mixed.paths, mixed.frontend) == ("partial", alone.paths, True)
    assert mixed.reason == "devkit_agt.features.gate,frontend"
    lines = invoke(affected, monkeypatch, [gate, FRONTEND], "--list")
    assert lines[1:3] == [deferred_line(alone.deferred), FRONTEND_LINE]
    assert lines[3:] == [f"[TEST_PATH: {path}]" for path in alone.paths]


def test_a_full_suite_change_still_names_the_frontend_checks(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    lines = invoke(affected, monkeypatch, [FRONTEND, "uv.lock"], "--list")
    paths = affected.select(ROOT, ["uv.lock"]).paths
    assert lines[:3] == [
        f"[TEST_SELECTION: mode=full base=main changed=2 paths={len(paths)} reason=uv.lock]",
        deferred_line(len(affected.select(ROOT, ["uv.lock"], tier="e2e").paths)),
        FRONTEND_LINE,
    ]
    assert lines[3:] == [f"[TEST_PATH: {path}]" for path in paths]


def test_other_changes_print_no_frontend_line(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    assert not affected.select(ROOT, ["packages/devkit-agt/src/devkit_agt/features/gate/usecases/runner.py"]).frontend
    lines = invoke(affected, monkeypatch, ["docs/x.md"], "--list")
    assert not any(line.startswith("[FRONTEND_CHECK:") for line in lines)


def test_the_rebuilt_page_selects_the_viewer_tests(affected: ModuleType) -> None:
    selection = affected.select(ROOT, ["extensions/devkit-viewer/src/devkit_viewer/static/index.html"])
    assert (selection.mode, selection.reason) == ("partial", "devkit_viewer")
    assert any(path.startswith("extensions/devkit-viewer/tests/integration/") for path in selection.paths)
    assert not selection.frontend


@pytest.fixture
def graph_root(tmp_path: Path) -> Path:
    """Authored miniature workspace: expectations below do not derive from the selector graph."""
    files = {
        "packages/devkit-agt/src/devkit_agt/features/gate/usecases/runner.py": "VALUE = 1\n",
        "packages/devkit-agt/src/devkit_agt/features/workflow/runner.py": "VALUE = 2\n",
        "packages/devkit-agt/tests/gate/test_owner.py": "def test_owner(): pass\n",
        "packages/devkit-development/src/devkit_spec/__init__.py": "VERSION = 1\n",
        "packages/devkit-development/src/devkit_spec/features/scope/__init__.py": "from .models.registry import register\n",
        "packages/devkit-development/src/devkit_spec/features/scope/models/registry.py": "def register(): pass\n",
        "packages/devkit-development/src/devkit_spec/features/documents.py": "VALUE = 3\n",
        "packages/devkit-development/tests/test_scope.py": "from devkit_spec.features.scope import register\n",
        "packages/devkit-development/tests/test_documents.py": "from devkit_spec.features.documents import VALUE\n",
        "packages/devkit-development/tests/test_root.py": "import devkit_spec\n",
        "packages/devkit-development/tests/test_cli.py": "from devkit_dist.cli import cli\n",
        "packages/devkit-agt/tests/external/test_consumer.py": "import devkit_spec.features.scope.models.registry\n",
        "packages/devkit-agt/tests/external/test_unrelated.py": "import devkit_spec.features.documents\n",
    }
    for name, content in files.items():
        put(tmp_path, name, content)
    members(tmp_path, "packages/*")
    return tmp_path


# Fixture member roots: a file under <root>/<unit>/ also gives that unit the pyproject.toml uv requires of a member.
UNIT_ROOTS = ("libs", "packages", "bundles", "extensions", "tools", "plugins")


def put(root: Path, name: str, content: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    parts = Path(name).parts
    metadata = root.joinpath(*parts[:2], "pyproject.toml")
    if len(parts) > 2 and parts[0] in UNIT_ROOTS and not metadata.exists():
        metadata.write_text(f'[project]\nname = "{parts[1]}"\n')


def members(root: Path, *patterns: str, extra: str = "") -> None:
    """Declare ``root``'s workspace members, the source of every unit the selector discovers."""
    listed = ", ".join(f'"{pattern}"' for pattern in patterns)
    put(root, "pyproject.toml", f"[tool.uv.workspace]\nmembers = [{listed}]\n{extra}")


SCOPE_SOURCE = "packages/devkit-development/src/devkit_spec/features/scope/models/registry.py"
SPEC_TESTS = "packages/devkit-development/tests"


def test_fine_modules_and_reexports_isolate_external_siblings(affected: ModuleType, graph_root: Path) -> None:
    selection = affected.select(graph_root, [SCOPE_SOURCE])
    assert selection.mode == "partial"
    assert set(selection.paths) == {
        f"{SPEC_TESTS}/test_scope.py",
        f"{SPEC_TESTS}/test_root.py",
        f"{SPEC_TESTS}/test_cli.py",
        f"{TESTS}/external/test_consumer.py",
    }
    assert f"{SPEC_TESTS}/test_documents.py" not in selection.paths
    assert f"{TESTS}/external/test_unrelated.py" not in selection.paths


def test_paired_wheel_keeps_separate_import_consumers(affected: ModuleType, graph_root: Path) -> None:
    source = "packages/devkit-development/src/devkit_adaptive/features/plan/models/plan.py"
    put(graph_root, source, "VALUE = 4")
    reader = f"{SPEC_TESTS}/unit/features/plan/test_plan.py"
    put(graph_root, reader, "from devkit_adaptive.features.plan.models.plan import VALUE")
    adaptive = affected.select(graph_root, [source])
    sdd = affected.select(graph_root, [SCOPE_SOURCE])
    assert adaptive.mode == sdd.mode == "partial"
    assert reader in adaptive.paths and reader not in sdd.paths
    assert f"{SPEC_TESTS}/test_scope.py" in sdd.paths and f"{SPEC_TESTS}/test_scope.py" not in adaptive.paths


@pytest.mark.parametrize("initializer", ["__init__.py", "features/scope/__init__.py"])
def test_executed_initializers_select_descendant_consumers(
    affected: ModuleType, graph_root: Path, initializer: str
) -> None:
    selection = affected.select(graph_root, [f"packages/devkit-development/src/devkit_spec/{initializer}"])
    assert f"{SPEC_TESTS}/test_scope.py" in selection.paths
    assert (f"{SPEC_TESTS}/test_documents.py" in selection.paths) == (initializer == "__init__.py")


@pytest.mark.parametrize(
    "statement",
    [
        "from devkit_spec.features import scope",
        "from devkit_spec.features.scope.models import registry",
        "from devkit_spec.features.scope.models.registry import register",
        "from devkit_spec.features.scope import *",
        "import importlib; importlib.import_module('devkit_spec.features.scope.models.registry')",
        "import importlib.util; importlib.util.find_spec('devkit_spec.features.scope.models.registry')",
        "from importlib.resources import files; files('devkit_spec.features.scope')",
    ],
)
def test_import_forms_keep_required_consumers(affected: ModuleType, graph_root: Path, statement: str) -> None:
    put(graph_root, f"{SPEC_TESTS}/test_form.py", statement)
    selection = affected.select(graph_root, [SCOPE_SOURCE])
    assert f"{SPEC_TESTS}/test_form.py" in selection.paths


def test_an_attribute_does_not_create_a_fabricated_module(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, f"{SPEC_TESTS}/test_attribute.py", "from devkit_spec import VERSION")
    selection = affected.select(graph_root, [SCOPE_SOURCE])
    assert f"{SPEC_TESTS}/test_attribute.py" not in selection.paths
    assert "devkit_spec.VERSION" not in affected.Workspace(graph_root).imports(
        [graph_root / SPEC_TESTS / "test_attribute.py"]
    )


def test_relative_source_imports_and_cycles(affected: ModuleType, graph_root: Path) -> None:
    put(
        graph_root,
        "packages/devkit-development/src/devkit_spec/bridge.py",
        "from .features.scope.models import registry\nfrom . import cycle",
    )
    put(graph_root, "packages/devkit-development/src/devkit_spec/cycle.py", "from . import bridge")
    put(graph_root, f"{SPEC_TESTS}/test_bridge.py", "from devkit_spec.cycle import bridge")
    assert f"{SPEC_TESTS}/test_bridge.py" in affected.select(graph_root, [SCOPE_SOURCE]).paths


def test_transitive_function_local_helpers_and_cycles(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, f"{SPEC_TESTS}/helpers/__init__.py", "")
    put(graph_root, f"{SPEC_TESTS}/helpers/one.py", "def helper():\n    from helpers import two\n")
    put(
        graph_root,
        f"{SPEC_TESTS}/helpers/two.py",
        "from helpers import one\nimport devkit_spec.features.scope.models.registry",
    )
    put(graph_root, f"{SPEC_TESTS}/test_helper.py", "def test_helper():\n    from helpers.one import helper\n")
    selection = affected.select(graph_root, [SCOPE_SOURCE])
    assert f"{SPEC_TESTS}/test_helper.py" in selection.paths
    assert f"{SPEC_TESTS}/test_documents.py" not in selection.paths


def test_conftest_only_applies_to_descendants(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, f"{SPEC_TESTS}/nested/conftest.py", "import devkit_spec.features.scope.models.registry")
    put(graph_root, f"{SPEC_TESTS}/nested/test_nested.py", "import devkit_spec.features.documents")
    selection = affected.select(graph_root, [SCOPE_SOURCE])
    assert f"{SPEC_TESTS}/nested/test_nested.py" in selection.paths
    assert f"{SPEC_TESTS}/test_documents.py" not in selection.paths


def test_relative_helpers_and_ambiguous_pythonpath_are_conservative(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, f"{SPEC_TESTS}/nested/helper.py", "import devkit_spec.features.scope.models.registry")
    put(graph_root, f"{SPEC_TESTS}/nested/test_relative.py", "from .helper import value")
    put(graph_root, f"{SPEC_TESTS}/helper.py", "import devkit_spec.features.documents")
    put(graph_root, f"{TESTS}/helper.py", "import devkit_spec.features.scope.models.registry")
    put(graph_root, f"{SPEC_TESTS}/test_ambiguous.py", "from helper import value")
    selection = affected.select(graph_root, [SCOPE_SOURCE])
    assert {f"{SPEC_TESTS}/nested/test_relative.py", f"{SPEC_TESTS}/test_ambiguous.py"} <= set(selection.paths)


@pytest.mark.parametrize("content", ["def broken(:", "from devkit_spec.features.scope import register\n\x00"])
def test_unparseable_source_selects_full(affected: ModuleType, graph_root: Path, content: str) -> None:
    put(graph_root, SCOPE_SOURCE, content)
    assert affected.select(graph_root, [SCOPE_SOURCE]).mode == "full"


def test_unparseable_imported_helper_selects_full(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, f"{SPEC_TESTS}/helper.py", "def broken(:")
    put(graph_root, f"{SPEC_TESTS}/test_helper.py", "import helper")
    assert affected.select(graph_root, [SCOPE_SOURCE]).mode == "full"


def test_deleted_renamed_or_unknown_source_selects_full(affected: ModuleType, graph_root: Path) -> None:
    (graph_root / SCOPE_SOURCE).unlink()
    put(graph_root, SCOPE_SOURCE.replace("registry", "renamed"), "VALUE = 1")
    assert affected.select(graph_root, [SCOPE_SOURCE, SCOPE_SOURCE.replace("registry", "renamed")]).mode == "full"
    assert affected.select(graph_root, ["packages/unknown/src/unknown.py"]).mode == "full"


def test_ambiguous_module_inventory_selects_full(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, "packages/devkit-development/src/devkit_spec/features/scope.py", "")
    assert affected.select(graph_root, [SCOPE_SOURCE]).mode == "full"


def test_opaque_and_wildcard_consumers_remain_broad(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, f"{SPEC_TESTS}/test_dynamic.py", "import importlib\nimportlib.import_module(module)")
    put(graph_root, f"{SPEC_TESTS}/test_star.py", "from devkit_spec.features.documents import *")
    selection = affected.select(graph_root, [SCOPE_SOURCE])
    assert {f"{SPEC_TESTS}/test_dynamic.py", f"{SPEC_TESTS}/test_star.py"} <= set(selection.paths)


def test_fine_package_data_changes_cover_all_fine_tests(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, "packages/devkit-development/src/devkit_spec/bundles/development/bundle/file.md", "data")
    selection = affected.select(
        graph_root, ["packages/devkit-development/src/devkit_spec/bundles/development/bundle/file.md"]
    )
    assert {f"{SPEC_TESTS}/test_scope.py", f"{SPEC_TESTS}/test_documents.py"} <= set(selection.paths)


def test_new_packages_and_embedded_rule_tests_keep_owner_coverage(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, "packages/new/src/new_package/mod.py", "")
    put(graph_root, "packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/rule.py", "")
    put(graph_root, "packages/new/tests/test_new.py", "def test_new(): pass")
    put(
        graph_root,
        "packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/rule/tests/test_rule.py",
        "def test_rule(): pass",
    )
    assert (
        "packages/new/tests/test_new.py" in affected.select(graph_root, ["packages/new/src/new_package/mod.py"]).paths
    )
    assert (
        "packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/rule/tests/test_rule.py"
        in affected.select(
            graph_root, ["packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/rule.py"]
        ).paths
    )


def test_default_selection_excludes_even_changed_e2e_tests_until_requested(affected: ModuleType) -> None:
    worktree = "packages/devkit-agt/src/devkit_agt/features/worktree/usecases/lifecycle.py"
    default_sel = affected.select(ROOT, [worktree])
    assert not any("/tests/e2e/" in path for path in default_sel.paths)
    assert any("/tests/integration/" in path for path in default_sel.paths)

    e2e_sel = affected.select(ROOT, [worktree], tier="all")
    assert any("/tests/e2e/" in path for path in e2e_sel.paths)

    direct_e2e = affected.select(ROOT, [f"{TESTS}/e2e/features/worktree/test_lifecycle.py"])
    assert direct_e2e.mode == "none"
    explicit = affected.select(ROOT, [f"{TESTS}/e2e/features/worktree/test_lifecycle.py"], tier="e2e")
    assert explicit.paths == (f"{TESTS}/e2e/features/worktree/test_lifecycle.py",)


def test_relative_helper_package_initializer_keeps_its_dependency(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, f"{SPEC_TESTS}/__init__.py", "")
    put(graph_root, f"{SPEC_TESTS}/helpers/__init__.py", "import devkit_spec.features.scope.models.registry")
    put(
        graph_root,
        f"{SPEC_TESTS}/test_package_helper.py",
        "import devkit_spec.features.documents\nfrom . import helpers",
    )
    assert f"{SPEC_TESTS}/test_package_helper.py" in affected.select(graph_root, [SCOPE_SOURCE]).paths


@pytest.mark.parametrize("consumer", [f"{SPEC_TESTS}/test_cli.py", f"{TESTS}/external/test_cli.py"])
def test_root_cli_coverage_survives_an_unrelated_fine_import(
    affected: ModuleType, graph_root: Path, consumer: str
) -> None:
    put(graph_root, consumer, "from devkit_dist.cli import cli\nimport devkit_spec.features.documents")
    assert consumer in affected.select(graph_root, [SCOPE_SOURCE]).paths


def test_independent_namespaces_do_not_merge_same_named_features(affected: ModuleType, graph_root: Path) -> None:
    put(graph_root, "packages/devkit-agt/src/devkit_agt/features/shared/services/read.py", "VALUE = 1")
    put(graph_root, "packages/devkit-dist/src/devkit_dist/features/shared/services/read.py", "VALUE = 2")
    put(graph_root, f"{TESTS}/shared/test_owner.py", "import devkit_agt.features.shared.services.read")
    put(
        graph_root,
        f"{DIST_TESTS}/integration/features/shared/test_owner.py",
        "import devkit_dist.features.shared.services.read",
    )
    selection = affected.select(graph_root, ["packages/devkit-agt/src/devkit_agt/features/shared/services/read.py"])
    assert selection.mode == "partial"
    assert f"{TESTS}/shared/test_owner.py" in selection.paths
    assert f"{DIST_TESTS}/integration/features/shared/test_owner.py" not in selection.paths


def test_tools_packages_and_embedded_bundle_tests_are_inventoried(affected: ModuleType, graph_root: Path) -> None:
    source = "tools/devkit-dev/src/devkit_dev/bundle/rules/layout/check.py"
    own_test = "tools/devkit-dev/tests/test_package.py"
    embedded_test = "tools/devkit-dev/src/devkit_dev/bundle/rules/layout/tests/test_check.py"
    put(graph_root, source, "VALUE = 1")
    put(graph_root, own_test, "def test_package(): pass")
    put(graph_root, embedded_test, "def test_check(): pass")
    members(graph_root, "packages/*", "tools/*")
    selection = affected.select(graph_root, [source])
    assert selection.mode == "partial"
    assert {own_test, embedded_test} <= set(selection.paths)
    assert affected.select(graph_root, [own_test]).paths == (own_test,)
    assert affected.select(graph_root, ["tools/devkit-dev/README.md"]).mode == "none"


@pytest.mark.parametrize("home,namespace", [("devkit", "devkit_agt"), ("devkit-dist", "devkit_dist")])
def test_deleted_feature_source_selects_full(affected: ModuleType, graph_root: Path, home: str, namespace: str) -> None:
    source = f"packages/{home}/src/{namespace}/features/gate/services/deleted.py"
    put(graph_root, source, "VALUE = 1")
    (graph_root / source).unlink()
    assert affected.select(graph_root, [source]).mode == "full"


@pytest.mark.parametrize(
    "path",
    [
        "packages/devkit-development/tests/support/spec_support/scope.py",
        "extensions/devkit-viewer/tests/support/payload.json",
        "tools/devkit-dev/tests/support/config.toml",
    ],
)
def test_shared_support_changes_preserve_the_conservative_fallback(affected: ModuleType, path: str) -> None:
    assert affected.select(ROOT, [path]).mode == "full"


def test_category_feature_ownership_covers_tests_without_explicit_imports(
    affected: ModuleType, graph_root: Path
) -> None:
    own = f"{TESTS}/unit/features/gate/test_ownership.py"
    other = f"{TESTS}/integration/features/workflow/test_ownership.py"
    put(graph_root, own, "def test_gate(): pass")
    put(graph_root, other, "def test_workflow(): pass")
    paths = affected.select(graph_root, ["packages/devkit-agt/src/devkit_agt/features/gate/usecases/runner.py"]).paths
    assert own in paths
    assert other not in paths


def test_pythonpath_support_helpers_keep_cross_category_dependencies(affected: ModuleType, graph_root: Path) -> None:
    members(
        graph_root,
        "packages/*",
        extra='[tool.pytest.ini_options]\npythonpath = ["packages/devkit-development/tests/support"]\n',
    )
    put(graph_root, f"{SPEC_TESTS}/support/spec_support/__init__.py", "")
    put(graph_root, f"{SPEC_TESTS}/support/spec_support/scope.py", "import devkit_spec.features.scope.models.registry")
    consumer = f"{TESTS}/integration/features/workflow/test_support.py"
    put(graph_root, consumer, "from spec_support.scope import value")
    assert consumer in affected.select(graph_root, [SCOPE_SOURCE]).paths


@pytest.mark.parametrize("tier", ["unit-integration", "e2e", "all"])
@pytest.mark.parametrize("trigger", ["uv.lock", "unknown-input"])
def test_full_fallback_stays_in_tier_and_keeps_embedded_rules(
    affected: ModuleType, tmp_path: Path, tier: str, trigger: str
) -> None:
    files = {
        "packages/sample/tests/unit/test_one.py",
        "packages/sample/tests/integration/test_two.py",
        "packages/sample/tests/e2e/test_three.py",
        "packages/sample/src/sample/bundle/rules/x/tests/test_rule.py",
    }
    for name in files:
        put(tmp_path, name, "def test_ok(): pass")
    members(tmp_path, "packages/*")
    selected = affected.select(tmp_path, [trigger], tier=tier)
    expected = files if tier == "all" else {p for p in files if ("/tests/e2e/" in p) == (tier == "e2e")}
    assert selected.mode == "full" and set(selected.paths) == expected


@pytest.mark.parametrize("tier", ["unit-integration", "e2e", "all"])
def test_broad_directory_map_is_expanded_before_tier_filter(
    affected: ModuleType, graph_root: Path, monkeypatch: pytest.MonkeyPatch, tier: str
) -> None:
    names = {"packages/sample/tests/unit/test_one.py", "packages/sample/tests/e2e/test_two.py"}
    for name in names:
        put(graph_root, name, "def test_ok(): pass")
    monkeypatch.setattr(affected, "DATA", (("broad", ("packages/sample/tests",)),))
    result = affected.select(graph_root, ["broad/data"], tier=tier)
    if tier == "all":
        assert result.paths == ("packages/sample/tests",)
    else:
        assert set(result.paths) == {p for p in names if ("/tests/e2e/" in p) == (tier == "e2e")}


def test_empty_e2e_tier_never_hands_unscoped_pytest_to_runner(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]], tmp_path: Path
) -> None:
    put(tmp_path, "packages/sample/tests/unit/test_one.py", "def test_ok(): pass")
    members(tmp_path, "packages/*")
    monkeypatch.setattr(affected, "ROOT", tmp_path)
    lines = invoke(affected, monkeypatch, ["uv.lock"], "--tier", "e2e")
    assert "mode=none" in lines[0] and command == []


def test_all_tier_option_selects_all_tiers_without_a_compatibility_alias(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]]
) -> None:
    invoke(affected, monkeypatch, ["uv.lock"], "--tier", "all")
    assert command[0][4:] == list(affected.select(ROOT, ["uv.lock"], tier="all").paths)
    assert "--e2e" not in CliRunner().invoke(affected.main, ["--help"]).output


@pytest.fixture
def tiered_root(affected: ModuleType, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """A command root whose CLI module has only E2E tests and whose service module has only a unit test."""
    files = {
        "packages/sample/src/sample/cli.py": "VALUE = 1\n",
        "packages/service/src/service/run.py": "VALUE = 2\n",
        "packages/sample/tests/e2e/test_cli.py": "from sample.cli import VALUE\n",
        "packages/sample/tests/e2e/test_help.py": "from sample.cli import VALUE\n",
        "packages/service/tests/unit/test_run.py": "from service.run import VALUE\n",
    }
    for name, content in files.items():
        put(tmp_path, name, content)
    members(tmp_path, "packages/*")
    monkeypatch.setattr(affected, "ROOT", tmp_path)
    return tmp_path


# AC-07 (SPEC-apply-code-sweep-findings): the default tier names the E2E test files it leaves out.
@pytest.mark.parametrize("args", [(), ("--list",)])
def test_a_script_only_change_reports_its_deferred_e2e_file(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]], args: tuple[str, ...]
) -> None:
    lines = invoke(affected, monkeypatch, ["scripts/affected_tests.py"], *args)
    assert lines == [
        "[TEST_SELECTION: mode=none base=main changed=1 paths=0 reason=scripts/affected_tests.py]",
        deferred_line(1),
    ]
    assert command == []


def test_a_cli_only_change_reports_its_deferred_e2e_files(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]], tiered_root: Path
) -> None:
    lines = invoke(affected, monkeypatch, ["packages/sample/src/sample/cli.py"], "--base", "dev")
    assert lines == [
        "[TEST_SELECTION: mode=none base=dev changed=1 paths=0 reason=sample]",
        deferred_line(2, "dev"),
    ]
    assert command == []


def test_a_deferred_directory_counts_its_test_files(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]], tiered_root: Path
) -> None:
    lines = invoke(affected, monkeypatch, ["packages/sample/tests/e2e/data.json"])
    assert affected.select(tiered_root, ["packages/sample/tests/e2e/data.json"], tier="e2e").paths == (
        "packages/sample/tests/e2e",
    )
    assert lines[1:] == [deferred_line(2)]


def test_a_full_selection_reports_its_deferred_e2e_files_before_the_other_lines(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]], tiered_root: Path
) -> None:
    lines = invoke(affected, monkeypatch, ["uv.lock", FRONTEND], "--list")
    assert lines == [
        "[TEST_SELECTION: mode=full base=main changed=2 paths=1 reason=uv.lock]",
        deferred_line(2),
        FRONTEND_LINE,
        "[TEST_PATH: packages/service/tests/unit/test_run.py]",
    ]


@pytest.mark.parametrize("tier", ["unit-integration", "e2e", "all"])
def test_an_explicit_tier_reports_no_deferred_files(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]], tiered_root: Path, tier: str
) -> None:
    lines = invoke(affected, monkeypatch, ["uv.lock"], "--tier", tier)
    assert len(lines) == 1 and lines[0].startswith("[TEST_SELECTION: mode=full ")


def test_a_change_without_e2e_files_reports_no_deferred_files(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]], tiered_root: Path
) -> None:
    lines = invoke(affected, monkeypatch, ["packages/service/src/service/run.py"])
    assert lines == ["[TEST_SELECTION: mode=partial base=main changed=1 paths=1 reason=service]"]


@pytest.mark.parametrize("base", ["HEAD~1", "main@{1 day ago}", 'a"b$(x)', "it's"])
def test_the_deferred_command_carries_the_base_as_one_shell_word(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, command: list[list[str]], tiered_root: Path, base: str
) -> None:
    lines = invoke(affected, monkeypatch, ["uv.lock"], "--base", base)
    value = lines[1].removeprefix("[TEST_DEFERRED: tier=e2e count=2 command=").removesuffix("]")
    assert shlex.split(json.loads(value)) == ["just", "test-affected", "--base", base, "--tier", "e2e"]


def test_any_package_source_selects_the_all_sources_scan(affected: ModuleType) -> None:
    # test_agent_output_contract scans every package's [FIX] literals, so a devkit-development change alone must select it.
    selection = affected.select(
        ROOT, ["packages/devkit-development/src/devkit_spec/features/delivery/usecases/specs.py"], tier="all"
    )
    assert selection.mode == "partial"
    assert set(affected.ALL_SOURCES_TESTS) <= set(selection.paths)


def test_a_delivery_capability_selects_the_guidance_test_that_reads_it(affected: ModuleType) -> None:
    selection = affected.select(ROOT, ["docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md"], tier="all")
    assert (
        "packages/devkit-development/tests/integration/bundles/spec/test_scratch_cleanup_guidance.py" in selection.paths
    )


# SPEC-select-tests-by-read-document-paths: literal repository-path reads add their readers.


# AC-01: each miss group of the Planning survey selects its reader at this head.
@pytest.mark.parametrize(
    "changed,reader",
    [
        (".devkit/architecture.toml", f"{DIST_TESTS}/unit/architecture/test_layering.py"),
        (".devkit/architecture.toml", f"{TESTS}/integration/package/test_layering.py"),
        (".devkit/config.toml", "tools/devkit-dev/tests/integration/test_handbook_script.py"),
        ("scripts/viewer.sh", f"{TESTS}/integration/package/test_viewer_script.py"),
        ("scripts/module.sh", f"{TESTS}/e2e/package/test_affected_tests.py"),
        ("guides/install.md", "bundles/devkit-catalog/tests/integration/bundles/test_deep_research.py"),
        (
            "packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/SKILL.md.jinja",
            "bundles/devkit-catalog/tests/integration/bundles/test_deep_research.py",
        ),
        (
            "packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/sdd.md",
            "packages/devkit-development/tests/integration/bundles/spec/test_lifecycle_history_guidance.py",
        ),
        (
            "bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/role-worker.md",
            "bundles/devkit-catalog/tests/integration/bundles/test_role_worker_source.py",
        ),
        (
            f"{TESTS}/integration/features/compact/fixtures/new.txt",
            f"{TESTS}/integration/features/compact/test_corpus.py",
        ),
        (CITATIONS, f"{TESTS}/e2e/package/test_affected_tests.py"),
        (
            "extensions/devkit-viewer/tests/integration/test_cli.py",
            f"{TESTS}/integration/package/test_test_environment.py",
        ),
        (
            "bundles/devkit-catalog/README.md",
            "bundles/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py",
        ),
    ],
)
def test_each_measured_miss_selects_its_reader(affected: ModuleType, changed: str, reader: str) -> None:
    assert (ROOT / reader).is_file()
    selection = affected.select(ROOT, [changed], tier="all")
    assert selection.mode == "partial", selection.reason  # a full fallback would include every reader
    assert reader in selection.paths or any(reader.startswith(f"{path}/") for path in selection.paths)


# AC-08: subprocess readers of the release recipes keep explicit rows.
@pytest.mark.parametrize("changed", ["scripts/release.sh", "justfile"])
def test_release_recipes_select_the_version_script_test(affected: ModuleType, changed: str) -> None:
    assert f"{TESTS}/integration/package/test_version_script.py" in affected.select(ROOT, [changed]).paths


# AC-02: read discovery never reduces a selection and keeps full triggers and existing reasons.
@pytest.mark.parametrize(
    "changed,mode",
    [
        ("uv.lock", "full"),
        ("new-directory/tool.py", "full"),
        ("docs/x.md", "partial"),
        ("specs/2026-10/x/spec.md", "partial"),
        (".devkit/architecture.toml", "partial"),
        ("scripts/module.sh", "partial"),
        (f"{TESTS}/integration/features/compact/fixtures/new.txt", "partial"),
        ("bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/role-worker.md", "partial"),
        (".claude/skills/x/SKILL.md", "none"),
    ],
)
def test_read_discovery_only_adds_tests(
    affected: ModuleType, monkeypatch: pytest.MonkeyPatch, changed: str, mode: str
) -> None:
    with_reads = affected.select(ROOT, [changed], tier="all")
    assert with_reads.mode == mode
    monkeypatch.setattr(affected.Workspace, "readers", lambda self, changed: {})
    without = affected.select(ROOT, [changed], tier="all")
    assert (with_reads.mode == "full") == (without.mode == "full")
    if without.mode == "full":
        assert with_reads.reason == without.reason
        return
    assert set(without.paths) <= set(with_reads.paths)
    if without.mode == "partial":
        assert with_reads.reason == without.reason


READ_FORMS = {
    # Root-anchored reads in a test module, each read by its own module.
    "packages/sample/tests/test_nested.py": (
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        "def test_nested():\n"
        "    assert (ROOT / 'guides/nested.md').read_text()\n"
    ),
    "packages/sample/tests/test_bound.py": (
        "from pathlib import Path\n"
        "GUIDE = Path(__file__).parent.parent.parent.parent / 'guides' / 'bound.md'\n"
        "def test_bound():\n"
        "    assert GUIDE.exists()\n"
    ),
    "packages/sample/tests/test_joined.py": (
        "from pathlib import Path\n"
        "ROOT = Path(__file__).parents[3]\n"
        "def test_joined():\n"
        "    assert ROOT.joinpath('guides', 'joined.md').exists()\n"
        "    assert Path(ROOT, 'guides/constructed.md').exists()\n"
    ),
    "packages/sample/tests/test_loop.py": (
        "from pathlib import Path\n"
        "ROOT = Path(__file__).parents[3]\n"
        "def test_loop():\n"
        "    for name in ('one.md', 'two.md'):\n"
        "        assert (ROOT / 'guides/loop' / name).exists()\n"
    ),
    "packages/sample/tests/test_called.py": (
        "from pathlib import Path\n"
        "ROOT = Path(__file__).parents[3]\n"
        "def _read(name):\n"
        "    return (ROOT / 'guides/called' / name).read_text()\n"
        "def test_called():\n"
        "    assert _read('a.md')\n"
    ),
    "packages/sample/tests/test_glob.py": (
        "from pathlib import Path\n"
        "ROOT = Path(__file__).parents[3]\n"
        "def test_glob():\n"
        "    assert list((ROOT / 'guides/skills').glob('*/SKILL.md'))\n"
        "    assert list((ROOT / 'guides/tree').glob('*'))\n"
        "    assert list((ROOT / 'guides/deep').rglob('*.md'))\n"
    ),
    "packages/sample/tests/test_listed.py": (
        "from pathlib import Path\n"
        "ROOT = Path(__file__).parents[3]\n"
        "def test_listed():\n"
        "    assert list((ROOT / 'guides/listed').iterdir())\n"
    ),
    "packages/sample/tests/test_runtime.py": (
        "from pathlib import Path\n"
        "ROOT = Path(__file__).parents[3]\n"
        "def test_runtime(tmp_path):\n"
        "    assert (ROOT / 'guides/runtime' / tmp_path.name).exists()\n"
    ),
    # Paths that are not root-anchored reads.
    "packages/sample/tests/test_negative.py": (
        "import subprocess\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).parents[3]\n"
        "def test_negative(tmp_path):\n"
        "    (tmp_path / 'guides/negative.md').write_text('x')\n"
        "    assert Path('guides/negative.md').exists() or 'guides/negative.md'\n"
        "    subprocess.run(['true'], cwd=ROOT)\n"
        "    assert Path(__file__).read_text()\n"
    ),
    # A conftest's read belongs to the test modules under its directory.
    "packages/sample/tests/sub/conftest.py": (
        "from pathlib import Path\nCONFIG = (Path(__file__).parents[4] / '.devkit/sub.toml').read_text()\n"
    ),
    "packages/sample/tests/sub/test_under.py": "def test_under(): pass\n",
    # A helper's read belongs to the test modules that import it, directly or through another helper.
    "packages/sample/tests/helpers/__init__.py": "",
    "packages/sample/tests/helpers/reader.py": (
        "from pathlib import Path\n"
        "def read():\n"
        "    return (Path(__file__).parents[4] / '.devkit/helper.toml').read_text()\n"
    ),
    "packages/sample/tests/helpers/relay.py": "from helpers.reader import read\n",
    "packages/sample/tests/test_direct.py": "from helpers.reader import read\n",
    "packages/sample/tests/test_relayed.py": "def test_relayed():\n    from helpers.relay import read\n",
    # A package initializer reached only by a relative package import.
    "packages/sample/tests/pkg/__init__.py": (
        "from pathlib import Path\nTEXT = (Path(__file__).parents[4] / '.devkit/package.toml').read_text()\n"
    ),
    "packages/sample/tests/pkg/test_in_package.py": "from . import TEXT\n",
    # A bound value no use resolves to (a rebound name, a class attribute) is read where it is bound.
    "packages/sample/tests/test_unresolved_uses.py": (
        "from pathlib import Path\n"
        "ROOT = Path(__file__).parents[3]\n"
        "GUIDE = ROOT / 'guides/rebound-a.md'\n"
        "GUIDE = ROOT / 'guides/rebound-b.md'\n"
        "class Paths:\n"
        "    GUIDE = ROOT / 'guides/class.md'\n"
        "    def test_class(self):\n"
        "        assert self.GUIDE\n"
        "def test_rebound():\n"
        "    assert GUIDE.exists()\n"
    ),
}


@pytest.fixture
def read_root(tmp_path: Path) -> Path:
    """Authored workspace whose test modules read repository paths in each supported form."""
    for name, content in READ_FORMS.items():
        put(tmp_path, name, content)
    members(tmp_path, "packages/*")
    return tmp_path


SAMPLE = "packages/sample/tests"


# AC-07: each read form and attribution adds its reader.
@pytest.mark.parametrize(
    "changed,readers",
    [
        ("guides/nested.md", {"test_nested.py"}),
        ("guides/bound.md", {"test_bound.py"}),
        ("guides/joined.md", {"test_joined.py"}),
        ("guides/constructed.md", {"test_joined.py"}),
        ("guides/loop/two.md", {"test_loop.py"}),
        ("guides/loop/three.md", set()),
        ("guides/called/a.md", {"test_called.py"}),
        ("guides/called/b.md", set()),
        ("guides/skills/new/SKILL.md", {"test_glob.py"}),
        ("guides/skills/new/other.md", set()),
        ("guides/tree/new-directory/file.txt", {"test_glob.py"}),
        ("guides/deep/a/b/c.md", {"test_glob.py"}),
        ("guides/deep/a/b/c.txt", set()),
        ("guides/listed/anything.txt", {"test_listed.py"}),
        ("guides/runtime/x/y.md", {"test_runtime.py"}),
        (".devkit/sub.toml", {"sub/test_under.py"}),
        (".devkit/helper.toml", {"test_direct.py", "test_relayed.py"}),
        (".devkit/package.toml", {"pkg/test_in_package.py"}),
        ("guides/rebound-b.md", {"test_unresolved_uses.py"}),
        ("guides/class.md", {"test_unresolved_uses.py"}),
    ],
)
def test_literal_read_forms_select_their_readers(
    affected: ModuleType, read_root: Path, changed: str, readers: set[str]
) -> None:
    selection = affected.select(read_root, [changed])
    assert set(selection.paths) == {f"{SAMPLE}/{name}" for name in readers}
    assert (selection.mode, selection.reason) == (("partial", "reads") if readers else ("none", "untested"))


# AC-03: tmp_path literals, unanchored strings, the root itself and a test's own file add no reader.
@pytest.mark.parametrize("changed", ["guides/negative.md", ".claude/x.md", f"{SAMPLE}/test_negative.py"])
def test_paths_no_test_reads_by_an_anchored_literal_add_no_reader(
    affected: ModuleType, read_root: Path, changed: str
) -> None:
    assert affected.Workspace(read_root).readers([changed]) == {}


# AC-02/AC-03: discovery follows [tool.uv.workspace] members and fails loudly on a pattern that matches nothing.
def test_discovery_lists_every_workspace_member(affected: ModuleType) -> None:
    found = [member.relative_to(ROOT).as_posix() for member in affected.member_dirs(ROOT)]
    assert len(found) == 13
    assert "packages/devkit-development" in found
    assert {
        "libs/devkit-core",
        "packages/devkit-agt",
        "bundles/devkit-essential",
        "extensions/devkit-viewer",
        "tools/devkit-dev",
    } <= set(found)
    assert affected.Workspace(ROOT).members == affected.member_dirs(ROOT)


@pytest.mark.parametrize("trigger", ["packages/sample/src/sample/mod.py", "uv.lock"])
def test_a_members_pattern_matching_nothing_stops_the_selection(
    affected: ModuleType, tmp_path: Path, trigger: str
) -> None:
    put(tmp_path, "packages/sample/src/sample/mod.py", "VALUE = 1")
    put(tmp_path, "packages/sample/tests/test_mod.py", "from sample.mod import VALUE")
    members(tmp_path, "packages/*", "plugins/*")
    with pytest.raises(SystemExit, match=r"^error: member root pattern matches nothing: plugins/\*$"):
        affected.select(tmp_path, [trigger])


# A matched directory without pyproject.toml is no member, as for uv and the shell discovery: pre-move leftovers
# under a member root register no unit, and a pattern matching only such directories matches nothing.
def test_a_directory_without_pyproject_is_no_member(affected: ModuleType, tmp_path: Path) -> None:
    put(tmp_path, "libs/sample/src/sample/mod.py", "VALUE = 1")
    put(tmp_path, "libs/sample/tests/test_mod.py", "from sample.mod import VALUE")
    leftover = tmp_path / "packages/sample/src/sample"
    leftover.mkdir(parents=True)
    (leftover / "mod.py").write_text("VALUE = 0")
    (tmp_path / "packages/sample/tests").mkdir()
    (tmp_path / "packages/sample/tests/test_old.py").write_text("from sample.mod import VALUE")
    put(tmp_path, "packages/real/tests/test_real.py", "def test_ok(): pass")
    members(tmp_path, "libs/*", "packages/*")
    assert [m.relative_to(tmp_path).as_posix() for m in affected.member_dirs(tmp_path)] == [
        "libs/sample",
        "packages/real",
    ]
    assert affected.Workspace(tmp_path).packages == {"sample": "libs/sample"}
    selection = affected.select(tmp_path, ["libs/sample/src/sample/mod.py"])
    assert (selection.mode, selection.paths) == ("partial", ("libs/sample/tests/test_mod.py",))
    assert affected.select(tmp_path, ["uv.lock"]).paths == (
        "libs/sample/tests/test_mod.py",
        "packages/real/tests/test_real.py",
    )


def test_a_pattern_matching_only_pyproject_less_directories_matches_nothing(
    affected: ModuleType, tmp_path: Path
) -> None:
    put(tmp_path, "packages/sample/tests/test_mod.py", "def test_ok(): pass")
    (tmp_path / "plugins/leftover/src/leftover").mkdir(parents=True)
    members(tmp_path, "packages/*", "plugins/*")
    with pytest.raises(SystemExit, match=r"^error: member root pattern matches nothing: plugins/\*$"):
        affected.select(tmp_path, ["uv.lock"])


# Classification follows the declared member roots, not a fixed list: a unit under any root selects partially.
@pytest.mark.parametrize("root", ["libs", "bundles", "extensions", "plugins"])
def test_classification_follows_the_declared_member_roots(affected: ModuleType, tmp_path: Path, root: str) -> None:
    unit = f"{root}/sample"
    put(tmp_path, f"{unit}/src/sample/mod.py", "VALUE = 1")
    put(tmp_path, f"{unit}/tests/test_mod.py", "from sample.mod import VALUE")
    put(tmp_path, "packages/other/tests/test_other.py", "def test_ok(): pass")
    members(tmp_path, "packages/*", f"{root}/*")
    source = affected.select(tmp_path, [f"{unit}/src/sample/mod.py"])
    assert (source.mode, source.reason, source.paths) == ("partial", "sample", (f"{unit}/tests/test_mod.py",))
    tests = affected.select(tmp_path, [f"{unit}/tests/test_mod.py"])
    assert (tests.mode, tests.reason, tests.paths) == ("partial", "tests", (f"{unit}/tests/test_mod.py",))
    assert affected.select(tmp_path, [f"{unit}/README.md"]).mode == "none"
    support = affected.select(tmp_path, [f"{unit}/tests/support/helper.py"])
    assert (support.mode, support.reason) == ("full", f"{unit}/tests/support/helper.py")
    undeclared = affected.select(tmp_path, ["vendor/sample/src/sample/mod.py"])
    assert (undeclared.mode, undeclared.reason) == ("full", "vendor/sample/src/sample/mod.py")


def test_a_workspace_without_members_stops_the_selection(affected: ModuleType, tmp_path: Path) -> None:
    put(tmp_path, "packages/sample/tests/test_mod.py", "def test_ok(): pass")
    put(tmp_path, "pyproject.toml", '[project]\nname = "sample"\n')
    with pytest.raises(SystemExit, match=r"no \[tool\.uv\.workspace\] members"):
        affected.select(tmp_path, ["uv.lock"])
