"""``devkit shared map`` on small repositories, through the command line."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_agt.features.shared.usecases import map as map_module
from devkit_dist.cli import cli
from testsupport.rules import git, init_repo, write


def marker(name: str, topic: str, prefix: str = "#", *, extra: str = "") -> str:
    return (
        f'{prefix} [SHARED: {name} topic={topic} {extra}summary="Does {name}"]\n'
        f'{prefix} [USE_WHEN: "needing {name}"]\n'
        f'{prefix} [NOT_WHEN: "needing more than {name}"]\n'
    )


CONFIG = """[tool.shared]
topics = ["files", "paging", "people"]

[[tool.shared.paths]]
path = "libs/core/src"

[[tool.shared.paths]]
path = "web/ui"
for = "web"
"""


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    init_repo(tmp_path)
    write(tmp_path, ".devkit/config.toml", CONFIG)
    write(tmp_path, ".gitignore", "build/\n")
    write(tmp_path, "libs/core/pyproject.toml", "")
    write(tmp_path, "libs/core/src/core/files.py", marker("save", "files") + "def save(): ...\n\n\ndef _sync(): ...\n")
    write(tmp_path, "libs/core/src/core/paging.py", marker("page", "paging") + "def page(): ...\n")
    write(tmp_path, "web/package.json", "{}")
    write(
        tmp_path,
        "web/ui/Picker.tsx",
        marker("Picker", "people", "//", extra="kind=component ") + "export function Picker() {}\n",
    )
    write(tmp_path, "app/pyproject.toml", "")
    write(tmp_path, "app/src/app/cli.py", "def main(): ...\n")
    write(tmp_path, "app/src/app/features/plan/git.py", "def _revision(): ...\n\n\nasync def fetch(): ...\n")
    write(tmp_path, "app/src/app/features/plan/tests/test_git.py", "def test_it(): ...\n")
    write(tmp_path, "app/src/app/broken.py", "def broken(:\n")
    write(tmp_path, "app/src/app/build/out.py", "def ignored(): ...\n")
    write(tmp_path, "app/tests/helpers.py", "def helper(): ...\n")
    return tmp_path


def run(root: Path, *args: str) -> Result:
    return CliRunner().invoke(cli, ["shared", "map", "-w", str(root), *args])


def lines(result: Result) -> list[str]:
    assert result.exit_code == 0, result.output
    return result.stdout.splitlines()


@pytest.mark.contract("CAP-HARN-shared-code#first-screen")
@pytest.mark.contract("CAP-HARN-shared-code#visibility")
def test_the_first_screen_shows_topics_and_function_counts(repo: Path) -> None:
    assert lines(run(repo, "--for", "app")) == [
        "[SHARED_MAP: for=app package=app source=app/src/app topics=2 symbols=2 functions=3]",
        "[TOPIC: files count=1 symbols=save]",
        "[TOPIC: paging count=1 symbols=page]",
        "[FEATURE: . count=1]",
        "[FEATURE: features/plan count=2]",
        "[NEXT_CMD: uv run devkit shared map --for app --topic <name>]",
        "[NEXT_CMD: uv run devkit shared map --for app --functions]",
    ]
    assert "[TOPIC: people count=1 symbols=Picker]" in lines(run(repo, "--for", "web/pages"))


@pytest.mark.contract("CAP-HARN-shared-code#topic-view")
def test_a_topic_shows_its_markers(repo: Path) -> None:
    assert lines(run(repo, "--for", "web", "--topic", "people"))[1:] == [
        '[SHARED: Picker topic=people kind=component path=web/ui/Picker.tsx line=1 summary="Does Picker"]',
        '[USE_WHEN: "needing Picker"]',
        '[NOT_WHEN: "needing more than Picker"]',
    ]


@pytest.mark.contract("CAP-HARN-shared-code#unknown-topic")
def test_an_unknown_topic_lists_the_configured_ones(repo: Path) -> None:
    result = run(repo, "--for", "app", "--topic", "File")
    assert result.exit_code == 2
    assert "SHARED_TOPIC_UNKNOWN" in result.stderr
    assert "files, paging, people" in result.stderr


@pytest.mark.contract("CAP-HARN-shared-code#function-names")
def test_function_names_leave_out_tests_and_marked_symbols(repo: Path) -> None:
    assert lines(run(repo, "--for", "app", "--functions"))[1:] == [
        "[MODULE: cli.py functions=main]",
        '[MODULE: features/plan/git.py functions="_revision fetch"]',
    ]
    assert lines(run(repo, "--for", "app", "--functions", "features/plan"))[1:] == [
        '[MODULE: features/plan/git.py functions="_revision fetch"]'
    ]
    assert lines(run(repo, "--for", "libs/core", "--functions"))[1:] == ["[MODULE: files.py functions=_sync]"]


def test_an_unknown_functions_directory_is_refused(repo: Path) -> None:
    for directory in ("features/other", "libs/core", "../libs"):
        result = run(repo, "--for", "app", "--functions", directory)
        assert result.exit_code == 2
        assert "ARGUMENT_INVALID" in result.stderr


@pytest.mark.contract("CAP-HARN-shared-code#function-limit")
def test_too_many_functions_ask_for_a_directory(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(map_module, "FUNCTION_LIMIT", 2)
    found = lines(run(repo, "--for", "app", "--functions"))
    assert "[FEATURE: features/plan count=2]" in found
    assert not any(line.startswith("[MODULE:") for line in found)
    assert found[-1] == "[NEXT_CMD: uv run devkit shared map --for app --functions <directory>]"


@pytest.mark.contract("CAP-HARN-shared-code#unsupported-language")
def test_a_package_without_python_says_so(repo: Path) -> None:
    assert lines(run(repo, "--for", "web", "--functions"))[1:] == [
        "[OK: function names cover Python only; search this package for its helpers]"
    ]


@pytest.mark.contract("CAP-HARN-shared-code#future-directory")
@pytest.mark.contract("CAP-HARN-shared-code#target-package")
def test_a_directory_that_does_not_exist_yet_belongs_to_its_parent(repo: Path) -> None:
    first = lines(run(repo, "--for", "app/src/app/features/new"))[0]
    assert first.startswith("[SHARED_MAP: for=app/src/app/features/new package=app ")


def test_a_directory_outside_the_workspace_is_refused(repo: Path) -> None:
    result = run(repo, "--for", "../other")
    assert result.exit_code == 2
    assert "ARGUMENT_INVALID" in result.stderr


@pytest.mark.contract("CAP-HARN-shared-code#no-configuration")
def test_without_configuration_the_functions_remain(repo: Path) -> None:
    write(repo, ".devkit/config.toml", "")
    found = lines(run(repo, "--for", "app"))
    assert found[1] == "[OK: .devkit/config.toml configures no shared topic]"
    assert "[FEATURE: features/plan count=2]" in found


@pytest.mark.contract("CAP-HARN-shared-code#malformed-marker")
def test_a_malformed_marker_warns_and_leaves_the_others(repo: Path) -> None:
    write(repo, "libs/core/src/core/bad.py", marker("a", "files").replace("USE_WHEN", "USE") + "def a(): ...\n")
    write(repo, "libs/core/src/core/other.py", marker("b", "git") + "def b(): ...\n")
    result = run(repo, "--for", "app")
    assert "[TOPIC: files count=1 symbols=save]" in lines(result)
    assert result.stderr.count("(SHARED_MARKER_INVALID)") == 2
    assert "libs/core/src/core/bad.py:1" in result.stderr
    assert "the topic git is not configured" in result.stderr
    assert run(repo, "--for", "app", "--strict").exit_code == 1


def test_a_configured_path_must_exist(repo: Path) -> None:
    write(repo, ".devkit/config.toml", CONFIG.replace("web/ui", "web/gone"))
    result = run(repo, "--for", "app")
    assert result.exit_code == 2
    assert "SHARED_CONFIG_INVALID" in result.stderr


@pytest.mark.contract("CAP-HARN-shared-code#fresh-scan")
def test_the_map_reads_the_current_source_and_writes_nothing(repo: Path) -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "all")
    run(repo, "--for", "app", "--functions")
    write(repo, "app/src/app/cli.py", "def renamed(): ...\n")
    assert "[MODULE: cli.py functions=renamed]" in lines(run(repo, "--for", "app", "--functions"))
    assert git(repo, "status", "--porcelain").strip() == "M app/src/app/cli.py"


@pytest.mark.parametrize("name", ["put", "get", "list", "sweep"])
def test_the_commands_of_the_retired_artifact_store_stay_unknown(name: str) -> None:
    result = CliRunner().invoke(cli, ["shared", name])
    assert result.exit_code == 2
    assert f"No such command '{name}'" in result.stderr


def test_json_holds_every_step(repo: Path) -> None:
    result = run(repo, "--for", "app", "--topic", "files", "--functions", "--format", "json")
    found = json.loads(result.stdout)
    assert found["topics"] == [{"name": "files", "symbols": ["save"]}, {"name": "paging", "symbols": ["page"]}]
    assert [item["symbol"] for item in found["symbols"]] == ["save"]
    assert found["features"] == [{"path": ".", "count": 1}, {"path": "features/plan", "count": 2}]
    assert found["modules"][0] == {"path": "cli.py", "functions": ["main"]}
    assert found["notices"] == []
