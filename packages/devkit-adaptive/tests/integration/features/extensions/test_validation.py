"""AC-05: every invalid item is reported in one run; ``--resolve-commands`` checks each ``argv[0]``."""

from __future__ import annotations

import pytest

BAD_ITEMS = """schema = 1

[[roles]]
id = "missing-file-overlay"
extends = "planner"
file = "roles/absent.md"

[[roles]]
id = "builder-overlay"
extends = "builder"
file = "roles/present.md"

[[roles]]
id = "ghost-critic"
subagent = "ghost"

[[roles]]
id = "Bad_ID"
subagent = "real-critic"

[[checks.task]]
id = "no-argv"
paths = ["src/"]

[[checks.task]]
id = "extra-key"
argv = ["true"]
shell = true

[[checks.task]]
id = "globbed"
argv = ["true"]
paths = ["src/**/*.py"]

[[checks.batch]]
id = "missing-script"
argv = ["python3", "bundle:scripts/absent.py"]

[gates.review]
roles = ["nobody"]

[[gates.review.checks]]
id = "gate-no-argv"

[entry]
read = ["references/absent.md"]

[[entry.routes]]
when = "missing route document"
read = "references/route-absent.md"

[boundary]
hub_only = ["docs/*/status.md"]

[unknown_section]
value = 1
"""


def test_check_reports_every_invalid_item_in_one_run(make_project, run, write_source, subagent):
    bad_schema = write_source("bad-schema", 'schema = 3\n[[roles]]\nid = "x"\n')
    bad_items = write_source(
        "bad-items",
        BAD_ITEMS,
        {"roles/present.md": "# Present\n", "subagents/real-critic.md": subagent("real-critic")},
    )
    project = make_project(bad_schema, bad_items, fixture=False)
    project.configure('[tool.devkit-adaptive]\ndisable = ["nothing-here", "reviewer"]\nschema = 1\n')

    document = run("check", "-w", str(project.root), expected=1).document

    assert document["result"] == "fail"
    assert {error["code"] for error in document["errors"]} == {"ADAPTIVE_EXTENSION_INVALID"}
    messages = [error["message"] for error in document["errors"]]
    expected = [
        "bad-schema: schema: unknown schema 3",
        "bad-items: roles (missing-file-overlay).file: referenced document roles/absent.md is missing",
        "bad-items: roles[1] (builder-overlay).extends: 'builder' is not a kernel role",
        "bad-items: roles (ghost-critic).subagent: ghost is not a subagent asset of bundle bad-items",
        "bad-items: roles[3].id: ID 'Bad_ID' must match",
        "bad-items: checks.task[0] (no-argv): argv is required",
        "bad-items: checks.task[1]: unknown keys shell",
        "bad-items: checks.task[2] (globbed).paths[0]: src/**/*.py: prefixes are literal paths",
        "bad-items: checks.batch (missing-script).argv[1]: referenced document scripts/absent.py is missing",
        "bad-items: gates.review.checks[0] (gate-no-argv): argv is required",
        "bad-items: entry.read: referenced document references/absent.md is missing",
        "bad-items: entry.routes (missing route document).read: referenced document references/route-absent.md",
        "bad-items: boundary.hub_only[0]: docs/*/status.md: a pattern needs schema = 2",
        "bad-items: top level: unknown keys unknown_section",
        "bad-items: gates.review.roles: nobody names no role",
        "project: top level: unknown keys schema",
        "project: disable: nothing-here names no role, check or gate",
        "project: disable: reviewer is a kernel role",
    ]
    for prefix in expected:
        assert any(message.startswith(prefix) for message in messages), (prefix, messages)
    assert len(messages) == len(expected), messages
    targets = {error["advisory"]["target_files"][0] for error in document["errors"]}
    assert targets == {
        ".devkit/managed/bad-schema/adaptive/extension.toml",
        ".devkit/managed/bad-items/adaptive/extension.toml",
        ".devkit/config.toml",
    }

    refused = run("show", "-w", str(project.root), expected=1).document
    assert "roles" not in refused
    assert [error["message"] for error in refused["errors"]] == messages


@pytest.mark.contract("CAP-DLV-adaptive-kernel#extension-validation", "CAP-DLV-adaptive-kernel#glob-scope")
def test_an_invalid_hub_only_pattern_fails_the_check(make_project, run, write_source):
    source = write_source("bad-pattern", 'schema = 2\n[boundary]\nhub_only = ["docs/**x", "docs/*/status.md"]\n')
    project = make_project(source, fixture=False)
    document = run("check", "-w", str(project.root), expected=1).document
    assert document["result"] == "fail"
    assert [(error["code"], error["message"]) for error in document["errors"]] == [
        ("ADAPTIVE_EXTENSION_INVALID", "bad-pattern: boundary.hub_only[0]: docs/**x: ** must be a whole segment")
    ]


def test_valid_project_exits_zero(make_project, run):
    project = make_project()
    outcome = run("check", "-w", str(project.root))
    assert outcome.document == {
        "result": "pass",
        "sources": [
            {
                "name": "fixture-domain",
                "kind": "bundle",
                "path": ".devkit/managed/fixture-domain/adaptive/extension.toml",
            }
        ],
        "findings": 0,
        "errors": [],
        "notices": [],
    }
    assert run("check", "-w", str(project.root), text=True).stdout == (
        "[EXTENSIONS: result=pass sources=fixture-domain findings=0]\n"
    )


def test_project_rules(make_project, run):
    project = make_project()
    project.configure(
        "[tool.devkit-adaptive]\n"
        '[[tool.devkit-adaptive.roles]]\nid = "local-critic"\nsubagent = "play-critic"\n'
        '[[tool.devkit-adaptive.roles]]\nid = "local-overlay"\nextends = "implementer"\nfile = "docs/absent.md"\n'
        '[[tool.devkit-adaptive.checks.task]]\nid = "bundle-path"\nargv = ["python3", "bundle:scripts/x.py"]\n'
        '[[tool.devkit-adaptive.checks.task]]\nid = "slow"\nargv = ["true"]\ntimeout = 0\n'
    )
    messages = [error["message"] for error in run("check", "-w", str(project.root), expected=1).document["errors"]]
    assert messages == [
        "project: roles[0] (local-critic): a project role extends a kernel role (extends and file); subagent is for "
        "bundle roles",
        "project: checks.task[0] (bundle-path).argv[1]: bundle:scripts/x.py: project checks use project-relative "
        "paths, not bundle:",
        "project: checks.task[1] (slow).timeout: expected a positive integer number of seconds",
        "project: roles (local-overlay).file: referenced document docs/absent.md is missing from the project",
    ]


def test_missing_deployed_extension_and_bad_toml(make_project, run):
    project = make_project()
    (project.root / ".devkit/managed/fixture-domain/adaptive/extension.toml").unlink()
    project.configure("[tool.devkit-adaptive\n")
    messages = [error["message"] for error in run("check", "-w", str(project.root), expected=1).document["errors"]]
    assert len(messages) == 2
    assert messages[0].startswith(
        "fixture-domain: .devkit/managed/fixture-domain/adaptive/extension.toml: file is missing"
    )
    assert messages[1].startswith("project: .devkit/config.toml: cannot be read as TOML")


def test_resolve_commands(make_project, run):
    project = make_project()
    project.configure(
        "[tool.devkit-adaptive]\n"
        '[[tool.devkit-adaptive.checks.batch]]\nid = "absent-tool"\nargv = ["devkit-absent-command-xyz", "run"]\n'
        '[[tool.devkit-adaptive.checks.batch]]\nid = "local-script"\nargv = ["./scripts/verify.sh"]\n'
        '[[tool.devkit-adaptive.checks.batch]]\nid = "present-tool"\nargv = ["git", "status"]\n'
    )
    script = project.root / "scripts/verify.sh"
    script.parent.mkdir()
    script.write_text("#!/bin/sh\nexit 0\n")
    script.chmod(0o755)
    run("check", "-w", str(project.root))  # commands are not resolved without the flag

    document = run("check", "-w", str(project.root), "--resolve-commands", expected=1).document

    assert [(error["code"], error["message"]) for error in document["errors"]] == [
        (
            "ADAPTIVE_COMMAND_UNRESOLVED",
            "project: check absent-tool (batch): command devkit-absent-command-xyz does not resolve",
        )
    ]
    assert document["errors"][0]["advisory"]["target_files"] == [".devkit/config.toml"]


@pytest.mark.parametrize("flag", [[], ["--resolve-commands"]])
def test_bundle_argv0_must_exist(run, fixture_copy, flag):
    source = fixture_copy()
    extension = source / "adaptive/extension.toml"
    extension.write_text(
        extension.read_text() + '\n[[checks.batch]]\nid = "direct-script"\nargv = ["bundle:scripts/smoke.py"]\n'
    )
    run("check", "--bundle", str(source), *flag)
    (source / "scripts/smoke.py").unlink()
    messages = [
        error["message"] for error in run("check", "--bundle", str(source), *flag, expected=1).document["errors"]
    ]
    assert messages == [
        "fixture-domain: checks.batch (headless-smoke).argv[1]: referenced document scripts/smoke.py is missing from "
        "bundle fixture-domain",
        "fixture-domain: checks.batch (direct-script).argv[0]: referenced document scripts/smoke.py is missing from "
        "bundle fixture-domain",
    ]
