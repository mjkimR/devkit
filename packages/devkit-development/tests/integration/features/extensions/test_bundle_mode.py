"""AC-06: ``--bundle <dir>`` reads one unsynced bundle source, outside any devkit project, byte-identically."""

from __future__ import annotations

import pytest


@pytest.fixture
def outside(tmp_path, monkeypatch, fixture_copy):
    """A copy of the fixture bundle source in a directory that is no Git repository and no devkit project, which is
    also the current directory."""
    source = fixture_copy("unsynced/fixture-source")
    work = tmp_path / "unsynced"
    monkeypatch.chdir(work)
    assert not (work / ".devkit").exists() and not (work / ".git").exists()
    return source


@pytest.mark.parametrize("text", [False, True])
@pytest.mark.parametrize("command", ["show", "check"])
def test_output_is_byte_identical_across_runs(outside, run, command, text):
    first = run(command, "--bundle", str(outside), text=text)
    second = run(command, "--bundle", str(outside), text=text)
    assert first.stdout == second.stdout
    assert first.stdout and first.stderr == ""


def test_paths_print_under_the_given_directory(outside, run):
    document = run("show", "--bundle", str(outside)).document
    given = str(outside)
    assert document["sources"] == [
        {"name": "fixture-domain", "kind": "bundle", "path": f"{given}/adaptive/extension.toml"}
    ]
    roles = {role["id"]: role for role in document["roles"]}
    assert roles["planner"]["file"] == ".devkit/managed/development/adaptive/roles/planner.md"
    assert roles["engine-implementer"]["file"] == f"{given}/roles/engine-implementer.md"
    assert roles["play-critic"]["base"] == "play-critic"
    assert document["checks"]["task"][0]["argv"] == ["python3", f"{given}/scripts/engine_lint.py"]
    assert document["entry"]["read"] == [f"{given}/references/phases.md"]
    assert document["entry"]["routes"][0]["read"] == f"{given}/references/play-evidence.md"
    assert document["boundary"]["hub_only"] == ["engine.project", "uv.lock", "docs/decisions/materials/*/status.md"]

    relative = run("show", "--bundle", "fixture-source").document
    assert relative["sources"][0]["path"] == "fixture-source/adaptive/extension.toml"
    assert relative["checks"]["batch"][0]["argv"] == ["python3", "fixture-source/scripts/smoke.py"]


def test_check_with_resolve_commands_passes_on_the_fixture(outside, run):
    document = run("check", "--bundle", str(outside), "--resolve-commands").document
    assert document["result"] == "pass" and document["findings"] == 0


def test_bundle_mode_reads_no_project(make_project, run, fixture_copy):
    """Inside a synced project whose table would disable entries and add checks, --bundle reads none of it."""
    project = make_project(name="host")
    project.configure(
        '[tool.devkit-adaptive]\ndisable = ["play-critic", "absent"]\n'
        '[[tool.devkit-adaptive.checks.batch]]\nid = "complete"\nargv = ["just", "verify"]\n'
    )
    source = fixture_copy()
    document = run("show", "--bundle", str(source), "-w", str(project.root)).document
    assert [source["name"] for source in document["sources"]] == ["fixture-domain"]
    assert "play-critic" in {role["id"] for role in document["roles"]}
    assert [check["id"] for check in document["checks"]["batch"]] == ["headless-smoke"]
    assert document["disabled"] == []


def test_subagent_must_be_declared_by_the_bundle_manifest(outside, run):
    manifest = outside / "bundle.toml"
    manifest.write_text(
        manifest.read_text().replace('id = "build-critic"\nkind = "subagent"', 'id = "build-critic"\nkind = "document"')
    )
    errors = run("check", "--bundle", str(outside), expected=1).document["errors"]
    assert [error["message"] for error in errors] == [
        "fixture-domain: roles (build-critic).subagent: build-critic is not a subagent asset of bundle fixture-domain"
    ]


@pytest.mark.parametrize(
    ("setup", "message"),
    [
        (lambda path: None, "not a directory"),
        (lambda path: path.mkdir(), "has no bundle.toml"),
        (
            lambda path: (path.mkdir(), (path / "bundle.toml").write_text('name = "x"\nassets = []\n')),
            "has no adaptive/extension.toml",
        ),
    ],
)
def test_unusable_bundle_directory_is_an_argument_error(tmp_path, run, setup, message):
    path = tmp_path / "source"
    setup(path)
    outcome = run("check", "--bundle", str(path), expected=2)
    error = outcome.document["error"]
    assert error["code"] == "ARGUMENT_INVALID"
    assert message in error["message"]


def test_a_directory_is_no_existing_file_under_bundle(outside, run):
    """A bundle: check element naming a directory is a missing referenced file, as in receipt mode."""
    script = outside / "scripts" / "engine_lint.py"
    script.unlink()
    script.mkdir()
    errors = run("check", "--bundle", str(outside), expected=1).document["errors"]
    assert [error["code"] for error in errors] == ["ADAPTIVE_EXTENSION_INVALID"]
    assert "scripts/engine_lint.py" in errors[0]["message"]
