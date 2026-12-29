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
    write(repo, "pyproject.toml", "")
    write(repo, "tool.py", "def tool(): ...\n")
    for target, directory in (("app", "features/other"), ("app", "libs/core"), ("app", "../libs"), (".", "..")):
        result = run(repo, "--for", target, "--functions", directory)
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


@pytest.mark.contract("CAP-HARN-shared-code#target-package")
def test_a_nested_package_is_not_part_of_the_target(repo: Path) -> None:
    write(repo, "app/plugins/one/pyproject.toml", "")
    write(repo, "app/plugins/one/one.py", "def nested(): ...\n")
    assert lines(run(repo, "--for", "app"))[0].endswith("functions=3]")


@pytest.mark.contract("CAP-HARN-shared-code#function-names")
def test_files_outside_the_source_directory_are_named_from_the_package(repo: Path) -> None:
    write(repo, "app/build_hook.py", "def build(): ...\n")
    write(repo, "app/scripts/run.py", "def start(): ...\n")
    found = lines(run(repo, "--for", "app"))
    assert " source=app " in found[0]
    assert [line for line in found if line.startswith("[FEATURE:")] == [
        "[FEATURE: . count=1]",
        "[FEATURE: scripts count=1]",
        "[FEATURE: src/app count=1]",
        "[FEATURE: src/app/features/plan count=2]",
    ]
    assert lines(run(repo, "--for", "app", "--functions", "scripts"))[1:] == [
        "[MODULE: scripts/run.py functions=start]"
    ]


def test_a_workspace_without_a_package_shows_the_topics(tmp_path: Path) -> None:
    init_repo(tmp_path)
    write(tmp_path, ".devkit/config.toml", '[tool.shared]\ntopics = ["files"]\npaths = [{ path = "lib" }]\n')
    write(tmp_path, "lib/files.py", marker("save", "files") + "def save(): ...\n")
    found = lines(run(tmp_path, "--for", "lib"))
    assert found[0] == "[SHARED_MAP: for=lib package=- source=- topics=1 symbols=1 functions=0]"
    assert found[1] == "[TOPIC: files count=1 symbols=save]"
    assert lines(run(tmp_path, "--for", "lib", "--functions"))[1].startswith("[OK: no pyproject.toml or package.json")


def test_an_undecodable_byte_does_not_stop_the_scan(repo: Path) -> None:
    text = marker("load", "files") + "def load(): ...  # caf"
    (repo / "libs/core/src/core/latin.py").write_bytes(text.encode() + b"\xe9\n")
    assert '[TOPIC: files count=2 symbols="save load"]' in lines(run(repo, "--for", "app"))


@pytest.mark.contract("CAP-HARN-shared-code#visibility")
@pytest.mark.parametrize("direct", [False, True], ids=["directories", "files"])
def test_markers_follow_workspace_file_selection(repo: Path, direct: bool) -> None:
    paths = ["lib", "build", ".devkit/managed", ".devkit/overrides", "lib/node_modules/dep"]
    for path in paths:
        write(repo, f"{path}/save.py", marker("save", "files") + "def save(): ...\n")
    (repo / "lib/link.py").symlink_to("save.py")
    if direct:
        paths = [f"{path}/save.py" for path in paths] + ["lib/link.py"]
    config = '[tool.shared]\ntopics = ["files"]\n'
    config += "".join(f'[[tool.shared.paths]]\npath = "{path}"\n' for path in paths)
    write(repo, ".devkit/config.toml", config)
    found = lines(run(repo, "--for", "app", "--topic", "files"))
    assert found[0].endswith("topics=1 symbols=1 functions=3]")
    assert found[1] == '[SHARED: save topic=files path=lib/save.py line=1 summary="Does save"]'


@pytest.mark.contract("CAP-HARN-shared-code#visibility")
@pytest.mark.parametrize("alternate", ["SAVE.py", "cafe\u0301.py"])
def test_configured_files_use_the_workspace_spelling(repo: Path, alternate: str) -> None:
    name = "save.py" if alternate == "SAVE.py" else "café.py"
    write(repo, f"lib/{name}", marker("save", "files") + "def save(): ...\n")
    git(repo, "add", "lib")
    alias = repo / "lib" / alternate
    if not alias.exists():
        write(repo, f"lib/{alternate}", marker("other", "files") + "def other(): ...\n")

    def select(path: str) -> list[str]:
        config = f'[tool.shared]\ntopics = ["files"]\n[[tool.shared.paths]]\npath = "{path}"\n'
        write(repo, ".devkit/config.toml", config)
        return lines(run(repo, "--for", "app", "--topic", "files"))

    direct = select(f"lib/{alternate}")
    if alias.samefile(repo / "lib" / name):
        assert direct == select("lib")
        assert direct[1].startswith("[SHARED: save ")
    else:
        assert direct[0].endswith("symbols=1 functions=3]")
        assert direct[1].startswith("[SHARED: other ")


def test_links_lead_to_the_file_they_name(repo: Path) -> None:
    (repo / "linked").symlink_to("app")
    (repo / "libs/core/src/core/again.py").symlink_to("files.py")
    found = lines(run(repo, "--for", "linked"))
    assert found[0].startswith("[SHARED_MAP: for=app package=app ")
    assert "[TOPIC: files count=1 symbols=save]" in found
    outside = repo.parent / f"{repo.name}-link"
    outside.symlink_to(repo)
    assert lines(run(repo, "--for", str(outside / "app")))[0].startswith("[SHARED_MAP: for=app ")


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
    assert (found["python"], found["too_many"]) == (True, False)


@pytest.mark.contract("CAP-HARN-shared-code#function-limit")
@pytest.mark.contract("CAP-HARN-shared-code#unsupported-language")
def test_json_tells_an_empty_list_from_a_limit_and_a_language(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    web = json.loads(run(repo, "--for", "web", "--functions", "--format", "json").stdout)
    assert (web["python"], web["too_many"], web["modules"]) == (False, False, [])
    monkeypatch.setattr(map_module, "FUNCTION_LIMIT", 2)
    app = json.loads(run(repo, "--for", "app", "--functions", "--format", "json").stdout)
    assert (app["python"], app["too_many"], app["modules"]) == (True, True, [])
