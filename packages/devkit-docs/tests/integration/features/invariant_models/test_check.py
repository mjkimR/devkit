"""``devkit docs model check`` through the devkit command line, with a stand-in for Java."""

from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli

from .conftest import (
    CONFIG,
    DOCUMENT,
    HOLDS,
    INVARIANT,
    MANIFEST,
    MODEL,
    PIN,
    TEMPORAL,
    TEXT,
    Project,
    fake,
)

CAP = "CAP-DOCS-invariant-models"
GIT = shutil.which("git") or "git"  # found before the fixture narrows PATH


def _code(result: Result) -> str:
    return result.stderr.split("(", 1)[1].split(")", 1)[0]


@pytest.mark.contract(f"{CAP}#model-run", f"{CAP}#run-record", f"{CAP}#expected-result")
def test_a_passing_run_writes_the_record(project: Project) -> None:
    result = project.check()
    assert (result.exit_code, result.stderr) == (0, "")
    assert result.stdout.startswith("[MODEL_CHECK: INV-order-owner runs=3 total=3 unexpected=0 seconds=")
    assert result.stdout.endswith(f"record={MODEL}/record.json]\n")
    text = project.record.read_text(encoding="utf-8")
    record = json.loads(text)
    assert text == json.dumps(record, indent=2, sort_keys=True) + "\n"
    assert (record["version"], record["document"], len(record["digest"])) == (1, "INV-order-owner", 64)
    assert sorted(record["inputs"]) == [
        "checker",
        "file:Broken.cfg",
        "file:Holds.cfg",
        "file:Orders.tla",
        "file:Stuck.cfg",
        "manifest",
        "rule:one-owner",
        "subject",
    ]
    assert project.check().exit_code == 0
    assert project.record.read_text(encoding="utf-8") == text


@pytest.mark.contract(f"{CAP}#model-run")
def test_json_lists_every_entry_in_manifest_order(project: Project) -> None:
    project.write("Holds.cfg", fake(HOLDS, sleep=0.4))
    result = project.check("INV-order-holder", "--format", "json", "--workers", "3")
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert [(e["config"], e["module"], e["expected"], e["actual"], e["passed"]) for e in data["entries"]] == [
        ("Holds.cfg", "Orders", "holds", "holds", True),
        ("Broken.cfg", "Orders", "invariant:OneOwner", "invariant:OneOwner", True),
        ("Stuck.cfg", "Orders", "temporal", "temporal", True),
    ]
    assert all(isinstance(entry["seconds"], float) for entry in data["entries"])
    assert (data["document"], data["total"], data["unexpected"]) == ("INV-order-owner", 3, 0)
    assert data["record"] == f"{MODEL}/record.json"
    assert "error" not in data


@pytest.mark.contract(f"{CAP}#unexpected-result", f"{CAP}#expected-result")
@pytest.mark.parametrize(
    ("config", "outcome", "expected", "actual"),
    [
        ("Holds.cfg", INVARIANT, "holds", "invariant:OneOwner"),
        ("Broken.cfg", HOLDS, "invariant:OneOwner", "holds"),
        ("Broken.cfg", (12, "Error: Invariant Other is violated."), "invariant:OneOwner", "invariant:Other"),
        ("Broken.cfg", TEMPORAL, "invariant:OneOwner", "temporal"),
        ("Holds.cfg", (150, "Error: Parsing or semantic analysis failed."), "holds", "error"),
        ("Holds.cfg", (75, "Error: The second argument of < should be an integer"), "holds", "error"),
        ("Holds.cfg", (0, "nothing"), "holds", "error"),
        ("Holds.cfg", (12, HOLDS[1]), "holds", "error"),
    ],
)
def test_an_unexpected_result_fails_and_writes_no_record(
    project: Project, config: str, outcome: tuple[int, str], expected: str, actual: str
) -> None:
    project.write(config, fake(outcome))
    result = project.check()
    assert result.exit_code == 1
    first, summary = result.stdout.splitlines()
    assert first.startswith(f"[MODEL_UNEXPECTED: {config} module=Orders expected={expected} actual={actual} seconds=")
    assert " unexpected=1 " in summary
    assert summary.endswith(" record=-]")
    assert _code(result) == "MODEL_RESULT_UNEXPECTED"
    assert f"{config} expected {expected}, got {actual}" in result.stderr
    assert (outcome[1] in result.stderr) == (actual == "error")
    assert not project.record.exists()


@pytest.mark.contract(f"{CAP}#unexpected-result")
def test_json_carries_the_error_beside_the_entries(project: Project) -> None:
    project.write("Holds.cfg", fake((1, "Error: broken")))
    result = project.check("--format", "json")
    data = json.loads(result.stdout)
    assert (result.exit_code, result.stderr) == (1, "")
    assert (data["error"]["code"], data["unexpected"], data["record"]) == ("MODEL_RESULT_UNEXPECTED", 1, None)
    assert [entry["passed"] for entry in data["entries"]] == [False, True, True]
    assert "Error: broken" in data["entries"][0]["detail"]


@pytest.mark.contract(f"{CAP}#unexpected-result")
def test_a_run_over_its_time_limit_is_stopped(project: Project) -> None:
    project.write("Holds.cfg", fake(HOLDS, sleep=60))
    project.replace(f"{MODEL}/model.toml", 'expect = "holds"', 'expect = "holds"\ntimeout_seconds = 1')
    started = time.monotonic()
    result = project.check()
    assert time.monotonic() - started < 30
    assert result.exit_code == 1
    assert "Holds.cfg expected holds, got timeout" in result.stderr
    assert "timeout_seconds = 1" in result.stderr
    assert not project.record.exists()
    assert not _alive(project)
    assert list(project.temporary.iterdir()) == []


def _alive(project: Project) -> list[int]:
    found = []
    for start in project.starts():
        pid = start["pid"]
        assert isinstance(pid, int)
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            continue
        found.append(pid)
    return found


@pytest.mark.contract(f"{CAP}#unavailable-checker")
@pytest.mark.parametrize("case", ["no-java", "java-stub", "no-file", "other-content"])
def test_a_missing_tool_starts_nothing(project: Project, monkeypatch: pytest.MonkeyPatch, case: str) -> None:
    if case == "no-java":
        monkeypatch.setenv("PATH", str(project.temporary))
        named = "no java on PATH"
    elif case == "java-stub":
        monkeypatch.setenv("FAKE_JAVA_PROBE", "Unable to locate a Java Runtime.")
        named = "exited 1: Unable to locate a Java Runtime."
    elif case == "no-file":
        (project.root / "tools/checker.jar").unlink()
        named = "the checker file tools/checker.jar is missing"
    else:
        project.write("tools/checker.jar", b"another file")
        named = "has the SHA-256"
    for arguments in ((), ("--only", "Holds.cfg")):
        result = project.check(*arguments)
        assert (result.exit_code, result.stdout, _code(result)) == (2, "", "MODEL_CHECKER_UNAVAILABLE")
        assert named in result.stderr
        assert "[FIX]" in result.stderr
    assert json.loads(project.check("--format", "json").stdout).keys() == {"error"}
    assert project.starts() == []
    assert not project.record.exists()


@pytest.mark.contract(f"{CAP}#unavailable-checker")
def test_every_missing_part_is_named(project: Project, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "")
    (project.root / "tools/checker.jar").unlink()
    result = project.check()
    assert "no java on PATH" in result.stderr
    assert "tools/checker.jar is missing" in result.stderr


@pytest.mark.contract(f"{CAP}#invalid-pin")
@pytest.mark.parametrize("config", ["", "[tool.docs.models]\n", PIN.replace("tools/", "../")])
def test_a_project_without_a_valid_pin_starts_nothing(project: Project, config: str) -> None:
    project.write(CONFIG, config)
    result = project.check()
    assert (result.exit_code, result.stdout, _code(result)) == (2, "", "MODEL_CHECKER_UNDECLARED")
    assert "[tool.docs.models]" in result.stderr
    assert project.starts() == []


@pytest.mark.contract(f"{CAP}#invalid-pin")
def test_a_malformed_pin_fails_no_other_command(project: Project) -> None:
    project.write(CONFIG, '[tool.docs.models]\nversion = 7\nother = "x"\n')
    result = CliRunner().invoke(cli, ["docs", "resolve", "INV-order-owner", "-w", str(project.root)])
    assert result.exit_code == 0
    project.write(CONFIG, "[tool.docs]\nmodels = 1\n")
    result = CliRunner().invoke(cli, ["docs", "list", "--namespace", "global", "-w", str(project.root)])
    assert (result.exit_code, _code(result)) == (2, "DOCS_CONFIG_INVALID")


@pytest.mark.contract(f"{CAP}#project-checker")
def test_the_checker_path_may_start_at_the_home_directory(
    project: Project, monkeypatch: pytest.MonkeyPatch, option: Callable[[dict[str, object], str], str]
) -> None:
    home = project.temporary.parent / "home"
    home.mkdir()
    (project.root / "tools/checker.jar").rename(home / "checker.jar")
    monkeypatch.setenv("HOME", str(home))
    project.replace(CONFIG, "tools/", "~/")
    assert project.check().exit_code == 0
    assert {option(start, "-cp") for start in project.starts()} == {str((home / "checker.jar").resolve())}


@pytest.mark.contract(f"{CAP}#invalid-manifest")
def test_an_invalid_manifest_starts_nothing(project: Project) -> None:
    project.replace(f"{MODEL}/model.toml", 'module = "Orders"\nexpect = "holds"', 'module = "Gone"\nexpect = "holds"')
    result = project.check()
    assert (result.exit_code, result.stdout, _code(result)) == (2, "", "MODEL_MANIFEST_INVALID")
    assert "[[run]] Holds.cfg: no module file Gone.tla" in result.stderr
    (project.root / MODEL / "model.toml").unlink()
    result = project.check()
    assert (result.exit_code, _code(result)) == (2, "MODEL_MANIFEST_INVALID")
    assert "model.toml is missing" in result.stderr
    assert project.starts() == []


@pytest.mark.contract(f"{CAP}#run-on-a-copy")
def test_each_run_has_its_own_copy_and_leaves_nothing(
    project: Project, option: Callable[[dict[str, object], str], str]
) -> None:
    before = project.snapshot()
    assert project.check().exit_code == 0
    starts = project.starts()
    assert len(starts) == 3
    for start in starts:
        cwd = str(start["cwd"])
        assert Path(cwd).is_relative_to(project.temporary.resolve())
        assert start["files"] == ["Broken.cfg", "Holds.cfg", "Orders.tla", "Stuck.cfg"]
        argv = start["argv"]
        assert isinstance(argv, list)
        assert argv[0] == "-XX:+UseParallelGC"
        assert argv[1].startswith("-Djava.io.tmpdir=")
        assert argv[-1] == "Orders.tla"
    assert len({str(start["cwd"]) for start in starts}) == 3
    assert len({option(start, "-metadir") for start in starts}) == 3
    assert len({str(start["argv"]).split("tmpdir=")[1].split("'")[0] for start in starts}) == 3
    after = project.snapshot()
    assert after.pop(f"{MODEL}/record.json")
    assert after == before
    assert list(project.temporary.iterdir()) == []


@pytest.mark.contract(f"{CAP}#run-on-a-copy")
def test_a_temporary_directory_in_the_workspace_is_refused(project: Project, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("tempfile.tempdir", str(project.root / "tools"))
    result = project.check()
    assert (result.exit_code, _code(result)) == (2, "ARGUMENT_INVALID")
    assert project.starts() == []


@pytest.mark.contract(f"{CAP}#changed-during-the-run")
@pytest.mark.parametrize(
    ("path", "text", "named"),
    [
        (f"{MODEL}/Orders.tla", '{"one-owner"}', "file:Orders.tla"),
        (f"{MODEL}/New.cfg", "", "file:New.cfg"),
        (f"{MODEL}/model.toml", "broken", "manifest"),
        (f"{MODEL}/model.toml", MANIFEST.replace('"holds"', '"holds"\ntimeout_seconds = 9'), "manifest"),
        (DOCUMENT, TEXT.replace("at most one owner", "one owner"), "rule:one-owner"),
        (DOCUMENT, TEXT.replace("open or owned", "open"), "subject"),
        (DOCUMENT, "no document", DOCUMENT),
        (CONFIG, PIN.replace("1.7.4", "1.8.0"), "checker"),
        (CONFIG, "[tool.docs]\nmodels = 1\n", "checker"),
    ],
)
def test_an_input_changed_during_the_run_writes_no_record(project: Project, path: str, text: str, named: str) -> None:
    project.write("Holds.cfg", fake(HOLDS, writes={str(project.root / path): text}))
    for arguments in ((), ("--only", "Holds.cfg")):
        result = project.check(*arguments)
        assert (result.exit_code, _code(result)) == (1, "MODEL_INPUT_CHANGED")
        assert f"changed during the run: {named};" in result.stderr
        assert not project.record.exists()
        for restored, content in ((DOCUMENT, TEXT), (CONFIG, PIN), (f"{MODEL}/model.toml", MANIFEST)):
            project.write(restored, content)
        project.write("Orders.tla", '---- MODULE Orders ----\nRules == {"one-owner"}\n====\n')
        (project.root / MODEL / "New.cfg").unlink(missing_ok=True)


@pytest.mark.contract(f"{CAP}#inputs", f"{CAP}#changed-during-the-run")
def test_an_edit_that_is_no_input_does_not_stop_the_record(project: Project) -> None:
    text = TEXT.replace("have a name", "have\n   two names")
    project.write("Holds.cfg", fake(HOLDS, writes={str(project.root / DOCUMENT): text}))
    assert project.check().exit_code == 0
    assert project.record.exists()


@pytest.mark.contract(f"{CAP}#selected-configurations")
def test_only_runs_the_named_entries_and_writes_no_record(project: Project) -> None:
    result = project.check("--only", "Stuck.cfg", "--only", "Holds.cfg", "--format", "json")
    data = json.loads(result.stdout)
    assert result.exit_code == 0
    assert [entry["config"] for entry in data["entries"]] == ["Holds.cfg", "Stuck.cfg"]
    assert (data["total"], data["record"]) == (3, None)
    every = [argument for name in ("Holds", "Broken", "Stuck") for argument in ("--only", f"{name}.cfg")]
    assert project.check(*every).exit_code == 0
    assert not project.record.exists()


@pytest.mark.contract(f"{CAP}#selected-configurations")
@pytest.mark.parametrize("arguments", [("--only", "Gone.cfg"), ("--only", "Holds"), ("--workers", "0")])
def test_a_bad_option_starts_nothing(project: Project, arguments: tuple[str, ...]) -> None:
    result = project.check(*arguments)
    assert (result.exit_code, _code(result)) == (2, "ARGUMENT_INVALID")
    assert project.starts() == []


def test_workers_bounds_the_processes_and_their_threads(
    project: Project, monkeypatch: pytest.MonkeyPatch, option: Callable[[dict[str, object], str], str]
) -> None:
    monkeypatch.setattr("os.cpu_count", lambda: 8)
    assert project.check("--workers", "2").exit_code == 0
    assert {option(start, "-workers") for start in project.starts()} == {"4"}
    project.log.unlink()
    assert project.check("--workers", "50").exit_code == 0
    assert {option(start, "-workers") for start in project.starts()} == {"2"}


@pytest.mark.contract(f"{CAP}#model-run")
def test_the_argument_must_name_an_invariant_document_with_a_model(project: Project) -> None:
    project.write("docs/behavior/capabilities/a/CAP-A-x.md", "---\nid: CAP-A-x\nstatus: active\n---\n")
    project.write(
        "docs/direction/invariants/shop/INV-bare.md", TEXT.replace("INV-order-owner", "INV-bare").replace("holder", "b")
    )
    invoke = CliRunner().invoke
    base = ["docs", "model", "check"]
    for written, code in (
        ("INV-gone", "DOCS_ID_UNRESOLVED"),
        ("CAP-A-x", "ARGUMENT_INVALID"),
        ("INV-bare", "ARGUMENT_INVALID"),
        ("INV-order-owner#one-owner", "DOCS_ID_UNRESOLVED"),
    ):
        result = invoke(cli, [*base, written, "-w", str(project.root)])
        assert (result.exit_code, _code(result)) == (2, code), written
    assert project.starts() == []


@pytest.mark.contract(f"{CAP}#run-on-a-copy")
@pytest.mark.parametrize("signum", [signal.SIGTERM, signal.SIGINT])
def test_an_interrupted_run_leaves_no_process_copy_or_record(project: Project, signum: signal.Signals) -> None:
    for name in ("Holds.cfg", "Broken.cfg"):
        project.write(name, fake(HOLDS, sleep=60))
    command = [sys.executable, "-c", "from devkit_dist.cli import cli; cli()", "docs", "model", "check"]
    process = subprocess.Popen(
        [*command, "INV-order-owner", "--workers", "2", "-w", str(project.root)],
        env={**os.environ, "TMPDIR": str(project.temporary)},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.monotonic() + 30
        while len(project.starts()) < 2 and time.monotonic() < deadline:
            time.sleep(0.05)
        assert len(_alive(project)) == 2
        process.send_signal(signum)
        assert process.wait(timeout=30) == 128 + signum
    finally:
        process.kill()
        process.wait()
    assert not _alive(project)
    assert list(project.temporary.iterdir()) == []
    assert not project.record.exists()


@pytest.mark.contract(f"{CAP}#run-on-a-copy")
def test_a_java_that_vanishes_leaves_no_process_or_copy(project: Project) -> None:
    java = Path(os.environ["PATH"]) / "java"
    project.write("Holds.cfg", fake(HOLDS, sleep=0.3))
    text = java.read_text()
    java.write_text(text.replace("sys.exit(1 if", "os.unlink(__file__); sys.exit(1 if", 1))
    result = project.check()
    assert (result.exit_code, result.stdout, _code(result)) == (2, "", "MODEL_CHECKER_UNAVAILABLE")
    assert not _alive(project)
    assert list(project.temporary.iterdir()) == []


def test_a_project_without_models_needs_nothing(project: Project, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PATH", "")
    project.write(CONFIG, "")
    for path in sorted((project.root / MODEL).iterdir()):
        path.unlink()
    (project.root / MODEL).rmdir()
    for arguments in (["list"], ["resolve", "INV-order-owner"], ["refs", "INV-order-owner"]):
        result = CliRunner().invoke(cli, ["docs", *arguments, "-w", str(project.root)])
        assert (result.exit_code, result.stderr) == (0, ""), arguments


@pytest.mark.contract(f"{CAP}#inputs")
def test_a_file_that_git_ignores_is_no_part_of_the_model(project: Project, monkeypatch: pytest.MonkeyPatch) -> None:
    git = Path(GIT).parent
    monkeypatch.setenv("PATH", f"{project.root.parent / 'bin'}{os.pathsep}{git}")
    subprocess.run([GIT, "init", "-q", str(project.root)], check=True)
    (project.root / ".gitignore").write_text("*_TTrace_*\n")
    (project.root / MODEL / "Orders_TTrace_1.tla").write_text("a trace of a run by hand")
    assert project.check().exit_code == 0
    assert "file:Orders_TTrace_1.tla" not in json.loads(project.record.read_text(encoding="utf-8"))["inputs"]
