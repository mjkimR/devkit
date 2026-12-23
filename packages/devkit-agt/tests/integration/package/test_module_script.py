"""Repository verification can bypass a broken runner without retrying commands."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[5]


@pytest.fixture
def script_env(tmp_path: Path) -> dict[str, str]:
    uv = tmp_path / "uv"
    uv.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys\n"
        "with open(os.environ['CALLS'], 'a') as log:\n"
        "    log.write(json.dumps(sys.argv[1:]) + '\\n')\n"
        "sys.exit(int(os.environ.get('TOOL_EXIT', '0')))\n"
    )
    uv.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}", "CALLS": str(tmp_path / "calls")}
    env.pop("DEVKIT_RUN_MODE", None)
    return env


def calls(env: dict[str, str]) -> list[list[str]]:
    return [json.loads(line) for line in Path(env["CALLS"]).read_text().splitlines()]


@pytest.mark.parametrize("mode", [None, "raw"])
@pytest.mark.parametrize("target", ["all", "devkit"])
def test_test_recipe_preserves_arguments_and_preflight(
    script_env: dict[str, str], mode: str | None, target: str
) -> None:
    if mode:
        script_env["DEVKIT_RUN_MODE"] = mode
    result = subprocess.run(
        ["bash", str(ROOT / "scripts/module.sh"), "test", target, "-k", "foo and bar", "-n0"],
        env=script_env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    preflight, check = calls(script_env)
    assert preflight == [
        "run",
        "--no-active",
        "--no-sync",
        "python",
        "scripts/check_test_environment.py",
        *(
            []
            if target == "all"
            else ["--test-path", "packages/devkit-agt/tests", "--test-path", "packages/devkit-agt/src"]
        ),
        "--",
        "just",
        "test",
        target,
        "-k",
        "foo and bar",
        "-n0",
    ]
    prefix = ["run", "--no-active", "--no-sync"]
    if mode != "raw":
        prefix += ["devkit", "run", "--", "uv", "run", "--no-active", "--no-sync"]
    assert check[: len(prefix) + 1] == [*prefix, "pytest"]
    assert check[-3:] == ["-k", "foo and bar", "-n0"]


def pytest_paths(check: list[str]) -> list[str]:
    """The test paths of a recorded pytest call: after the xdist and coverage options, before the extra arguments."""
    rest = [arg for arg in check[check.index("worksteal") + 1 :] if not arg.startswith("--cov")]
    return rest[: next((i for i, arg in enumerate(rest) if arg.startswith("-")), len(rest))]


def run_module(script_env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    script_env["DEVKIT_RUN_MODE"] = "raw"
    return subprocess.run(
        ["bash", str(ROOT / "scripts/module.sh"), *args], env=script_env, capture_output=True, text=True
    )


@pytest.mark.parametrize(
    ("args", "paths", "extra"),
    [
        (
            ["gate"],
            [
                "packages/devkit-agt/tests/integration/features/gate",
                "packages/devkit-agt/tests/e2e/features/gate",
                "packages/devkit-agt/src/devkit_agt/features/gate",
            ],
            [],
        ),
        (
            ["gate", "worktree", "-k", "foo"],
            [
                "packages/devkit-agt/tests/integration/features/gate",
                "packages/devkit-agt/tests/e2e/features/gate",
                "packages/devkit-agt/src/devkit_agt/features/gate",
                "packages/devkit-agt/tests/integration/features/worktree",
                "packages/devkit-agt/tests/e2e/features/worktree",
                "packages/devkit-agt/src/devkit_agt/features/worktree",
            ],
            ["-k", "foo"],
        ),
        (
            ["packages/devkit-agt/tests/e2e/features/gate/test_hooks.py::test_commits_run_built_in_gates"],
            ["packages/devkit-agt/tests/e2e/features/gate/test_hooks.py::test_commits_run_built_in_gates"],
            [],
        ),
        (
            ["tests/e2e/features/gate/test_hooks.py::test_commits_run_built_in_gates"],
            ["packages/devkit-agt/tests/e2e/features/gate/test_hooks.py::test_commits_run_built_in_gates"],
            [],
        ),
        ([], ["packages/devkit-agt/tests", "packages/devkit-agt/src"], []),
        (["-k", "foo"], ["packages/devkit-agt/tests", "packages/devkit-agt/src"], ["-k", "foo"]),
    ],
)
@pytest.mark.parametrize("action", ["test", "test-cov"])
def test_selectors_replace_the_module_paths(
    script_env: dict[str, str], action: str, args: list[str], paths: list[str], extra: list[str]
) -> None:
    result = run_module(script_env, action, "devkit", *args)
    assert result.returncode == 0, result.stderr
    preflight, check = calls(script_env)
    assert preflight[-len(args) - 3 :] == ["just", action, "devkit", *args]
    assert pytest_paths(check) == paths
    assert check[len(check) - len(extra) :] == extra


@pytest.mark.parametrize(
    ("args", "paths", "extra"),
    [
        (
            ["gate"],
            ["packages/devkit-agt/tests/e2e/features/gate"],
            [],
        ),
        (
            ["gate", "worktree", "-k", "foo"],
            [
                "packages/devkit-agt/tests/e2e/features/gate",
                "packages/devkit-agt/tests/e2e/features/worktree",
            ],
            ["-k", "foo"],
        ),
        (
            ["packages/devkit-agt/tests/e2e/features/gate/test_hooks.py::test_commits_run_built_in_gates"],
            ["packages/devkit-agt/tests/e2e/features/gate/test_hooks.py::test_commits_run_built_in_gates"],
            [],
        ),
        (
            ["tests/e2e/features/gate/test_hooks.py::test_commits_run_built_in_gates"],
            ["packages/devkit-agt/tests/e2e/features/gate/test_hooks.py::test_commits_run_built_in_gates"],
            [],
        ),
        ([], ["packages/devkit-agt/tests/e2e"], []),
        (["-k", "foo"], ["packages/devkit-agt/tests/e2e"], ["-k", "foo"]),
    ],
)
def test_test_e2e_selectors_target_e2e_paths_only(
    script_env: dict[str, str], args: list[str], paths: list[str], extra: list[str]
) -> None:
    result = run_module(script_env, "test-e2e", "devkit", *args)
    assert result.returncode == 0, result.stderr
    preflight, check = calls(script_env)
    assert preflight[-len(args) - 3 :] == ["just", "test-e2e", "devkit", *args]
    assert pytest_paths(check) == paths
    assert check[len(check) - len(extra) :] == extra


@pytest.mark.parametrize("module", ["spec", "development"])
def test_an_area_of_another_module_includes_its_source_package(script_env: dict[str, str], module: str) -> None:
    result = run_module(script_env, "test", module, "scope")
    assert result.returncode == 0, result.stderr
    assert pytest_paths(calls(script_env)[1]) == [
        "packages/devkit-development/tests/integration/features/scope",
        "packages/devkit-development/src/devkit_spec/features/scope",
    ]


@pytest.mark.parametrize("module", ["adaptive", "development"])
def test_adaptive_area_includes_its_source_package(script_env: dict[str, str], module: str) -> None:
    result = run_module(script_env, "test", module, "boundary")
    assert result.returncode == 0, result.stderr
    assert pytest_paths(calls(script_env)[1]) == [
        "packages/devkit-development/tests/unit/features/boundary",
        "packages/devkit-development/tests/integration/features/boundary",
        "packages/devkit-development/src/devkit_adaptive/features/boundary",
    ]


def test_an_unknown_area_runs_no_tool(script_env: dict[str, str]) -> None:
    result = run_module(script_env, "test", "devkit", "nosuch", "-k", "foo")
    assert result.returncode == 2
    assert "Unknown area for devkit-agt: nosuch" in result.stderr
    available = next(line for line in result.stderr.splitlines() if line.startswith("Available areas: "))
    assert {"gate", "worktree", "rules"} <= set(available.split(": ", 1)[1].split())
    assert {"__pycache__", "testsupport"}.isdisjoint(available.split(": ", 1)[1].split())
    assert "A path is taken from the repository root or from packages/devkit-agt." in result.stderr
    assert not Path(script_env["CALLS"]).exists()


def test_an_unknown_area_of_a_bundle_module_lists_categories(script_env: dict[str, str]) -> None:
    result = run_module(script_env, "test", "catalog", "nosuch")
    assert result.returncode == 2
    assert "Unknown area for devkit-catalog: nosuch" in result.stderr
    assert "unbound variable" not in result.stderr
    assert "Available areas: bundles e2e integration " in result.stderr
    assert not Path(script_env["CALLS"]).exists()


@pytest.mark.parametrize("mode", ["compact", "raw"])
def test_failure_stops_checks_without_retry(script_env: dict[str, str], mode: str) -> None:
    script_env.update(DEVKIT_RUN_MODE=mode, TOOL_EXIT="2")
    result = subprocess.run(["bash", str(ROOT / "scripts/module.sh"), "lint-check", "devkit"], env=script_env)
    assert result.returncode == 2
    assert len(calls(script_env)) == 1


def test_invalid_mode_runs_no_tool(script_env: dict[str, str]) -> None:
    script_env["DEVKIT_RUN_MODE"] = "typo"
    result = subprocess.run(
        ["bash", str(ROOT / "scripts/module.sh"), "check", "devkit"],
        env=script_env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "DEVKIT_RUN_MODE" in result.stderr
    assert not Path(script_env["CALLS"]).exists()


@pytest.mark.parametrize("category", ["unit", "integration", "e2e"])
def test_category_selector_collects_the_category(script_env: dict[str, str], category: str) -> None:
    result = run_module(script_env, "test", "dist", category)
    assert result.returncode == 0, result.stderr
    assert pytest_paths(calls(script_env)[1]) == [f"packages/devkit-dist/tests/{category}"]


def test_feature_selector_combines_categories(script_env: dict[str, str]) -> None:
    result = run_module(script_env, "test", "dist", "search")
    assert result.returncode == 0, result.stderr
    assert pytest_paths(calls(script_env)[1]) == [
        "packages/devkit-dist/tests/unit/features/search",
        "packages/devkit-dist/tests/integration/features/search",
        "packages/devkit-dist/src/devkit_dist/features/search",
    ]


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (
            ("test", "viewer", "browse"),
            [
                "extensions/devkit-viewer/tests/integration/features/browse",
                "extensions/devkit-viewer/src/devkit_viewer/features/browse",
            ],
        ),
        (
            ("test", "viewer", "tests/integration/features/browse/test_server.py::test_start"),
            ["extensions/devkit-viewer/tests/integration/features/browse/test_server.py::test_start"],
        ),
        (
            ("test", "all", "extensions/devkit-viewer/tests/integration/features/browse/test_server.py"),
            ["extensions/devkit-viewer/tests/integration/features/browse/test_server.py"],
        ),
        (("test", "all", "-k", "safe"), []),
        (("test-e2e", "docs"), ["packages/devkit-docs/tests/e2e"]),
    ],
)
def test_preflight_receives_effective_paths(
    script_env: dict[str, str], args: tuple[str, ...], expected: list[str]
) -> None:
    result = run_module(script_env, *args)
    assert result.returncode == 0, result.stderr
    preflight = calls(script_env)[0]
    options = preflight[preflight.index("scripts/check_test_environment.py") + 1 : preflight.index("--")]
    actual = list(dict.fromkeys(options[1::2]))
    assert options[::2] == ["--test-path"] * len(options[1::2])
    assert actual == expected


def test_preflight_failure_starts_no_pytest(script_env: dict[str, str]) -> None:
    script_env["TOOL_EXIT"] = "2"
    result = run_module(script_env, "test", "viewer")
    assert result.returncode == 2
    only = calls(script_env)
    assert len(only) == 1
    assert "scripts/check_test_environment.py" in only[0]


def test_full_selection_is_not_narrowed_by_an_existing_option_value(script_env: dict[str, str], tmp_path: Path) -> None:
    result = run_module(script_env, "test", "all", "--basetemp", str(tmp_path))
    assert result.returncode == 0, result.stderr
    preflight = calls(script_env)[0]
    assert preflight[preflight.index("scripts/check_test_environment.py") + 1] == "--"


def test_extra_pytest_path_after_options_broadens_module_preflight(script_env: dict[str, str]) -> None:
    extra = "extensions/devkit-viewer/tests/integration/features/browse/test_server.py"
    result = run_module(script_env, "test", "devkit", "-n0", extra)
    assert result.returncode == 0, result.stderr
    preflight = calls(script_env)[0]
    assert extra in preflight[: preflight.index("--")]


# AC-02/AC-03: shell discovery reads [tool.uv.workspace] members and fails loudly on a pattern that matches nothing.
def test_discovery_lists_every_workspace_member() -> None:
    result = subprocess.run(
        ["bash", "-c", "source scripts/_lib.sh && module_table"], cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    table = [line.split(" ") for line in result.stdout.splitlines()]
    assert len(table) == 13
    assert len({name for name, _ in table}) == 13
    assert ["devkit-development", "packages/devkit-development"] in table
    assert {path.split("/")[0] for _, path in table} == {"libs", "packages", "bundles", "extensions", "tools"}
    assert ["devkit-agt", "packages/devkit-agt"] in table
    assert all((ROOT / path / "pyproject.toml").is_file() for _, path in table)


def scratch_workspace(root: Path, pyproject: str) -> Path:
    """A workspace copy holding the module scripts, one devkit-agt unit and the given root pyproject.toml."""
    (root / "scripts").mkdir(parents=True)
    for name in ("_lib.sh", "module.sh"):
        shutil.copy(ROOT / "scripts" / name, root / "scripts" / name)
    (root / "packages/devkit-agt").mkdir(parents=True)
    (root / "packages/devkit-agt/pyproject.toml").write_text('[project]\nname = "devkit-agt"\n')
    (root / "pyproject.toml").write_text(pyproject)
    return root


@pytest.mark.parametrize("target", ["devkit-agt", "all"])
@pytest.mark.parametrize(
    "pyproject,message",
    [
        (
            '[tool.uv.workspace]\nmembers = [\n    "packages/*",\n    "plugins/*",\n]\n',
            "error: member root pattern matches nothing: plugins/*",
        ),
        (
            '[tool.uv.workspace]\nmembers = ["packages/*", "plugins/*"]\n',
            "error: member root pattern matches nothing: plugins/*",
        ),
        ('[project]\nname = "workspace"\n', "error: no [tool.uv.workspace] members in pyproject.toml"),
    ],
    ids=["multi-line", "single-line", "no-members"],
)
def test_a_members_pattern_matching_nothing_fails_discovery(
    script_env: dict[str, str], tmp_path: Path, pyproject: str, message: str, target: str
) -> None:
    workspace = scratch_workspace(tmp_path / "workspace", pyproject)
    result = subprocess.run(
        ["bash", str(workspace / "scripts/module.sh"), "test", target],
        env=script_env,
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert message in result.stderr
    assert "Unknown module" not in result.stderr
    assert not Path(script_env["CALLS"]).exists()  # no tool ran
    listed = subprocess.run(
        ["bash", "-c", "source scripts/_lib.sh && list_modules"], cwd=workspace, capture_output=True, text=True
    )
    assert listed.returncode == 1
    assert listed.stdout == ""
    assert message in listed.stderr


# The shell parser reads the members array as tomllib does: comments outside quotes hold no pattern, and literal
# (single-quoted) strings are patterns too.
@pytest.mark.parametrize(
    "pyproject",
    [
        '[tool.uv.workspace]\nmembers = [\n    "packages/*", # was "models/*"\n    # "plugins/*",\n]\n',
        '[tool.uv.workspace]\nmembers = ["packages/*"] # not "plugins/*"\n',
        "[tool.uv.workspace]\nmembers = [\n    'packages/*',\n]\n",
        '[tool.uv.workspace]\nmembers = [ # "models/*"\n    "packages/*" ]\n',
        '[tool.uv.workspace] # members = ["plugins/*"]\nmembers = [\'packages/*\', "pack#ages/*"]\n',
    ],
    ids=["commented-entry", "trailing-comment", "literal-string", "comment-after-bracket", "hash-in-quotes"],
)
def test_members_parser_agrees_with_tomllib(tmp_path: Path, pyproject: str) -> None:
    workspace = scratch_workspace(tmp_path / "workspace", pyproject)
    result = subprocess.run(
        ["bash", "-c", "source scripts/_lib.sh && member_patterns"], cwd=workspace, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == tomllib.loads(pyproject)["tool"]["uv"]["workspace"]["members"]
