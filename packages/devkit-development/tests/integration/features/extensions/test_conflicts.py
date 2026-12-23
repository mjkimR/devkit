"""AC-04: two sources defining one role ID, one check ID in a tier or gate, or one route condition."""

from __future__ import annotations

import pytest

FIXTURE_PATH = ".devkit/managed/fixture-domain/adaptive/extension.toml"
OTHER = """schema = 1

[[roles]]
id = "engine-reviewer"
extends = "reviewer"
file = "roles/other-reviewer.md"

[gates.playtest]
roles = ["engine-reviewer"]

[[entry.routes]]
when = "Observation   WORK"
skill = "other-skill"
"""


@pytest.mark.parametrize("command", ["show", "check"])
def test_conflicts_name_both_sources_and_print_no_result(make_project, run, write_source, command):
    other = write_source("other-domain", OTHER, {"roles/other-reviewer.md": "# Other reviewer\n"})
    project = make_project(other)
    (project.root / "docs").mkdir()
    (project.root / "docs/reviewer.md").write_text("# Reviewer\n")
    project.configure(
        '[tool.devkit-adaptive]\n[[tool.devkit-adaptive.roles]]\nid = "reviewer"\nextends = "reviewer"\n'
        'file = "docs/reviewer.md"\n'
        '[[tool.devkit-adaptive.checks.task]]\nid = "engine-lint"\nargv = ["make", "lint"]\n'
        '[[tool.devkit-adaptive.checks.batch]]\nid = "engine-lint"\nargv = ["make", "lint"]\n'
    )

    outcome = run(command, "-w", str(project.root), expected=1)

    document = outcome.document
    assert "roles" not in document and "checks" not in document
    conflicts = {error["message"]: error for error in document["errors"]}
    assert set(error["code"] for error in document["errors"]) == {"ADAPTIVE_EXTENSION_CONFLICT"}
    other_path = ".devkit/managed/other-domain/adaptive/extension.toml"
    assert conflicts["role engine-reviewer is defined by fixture-domain and other-domain"]["advisory"][
        "target_files"
    ] == [
        FIXTURE_PATH,
        other_path,
    ]
    assert conflicts["gate playtest is defined by fixture-domain and other-domain"]["advisory"]["target_files"] == [
        FIXTURE_PATH,
        other_path,
    ]
    assert "route condition 'Observation   WORK' is defined by fixture-domain and other-domain" in conflicts
    assert conflicts["role reviewer is defined by kernel and project"]["advisory"]["target_files"] == [
        ".devkit/config.toml"
    ]
    assert conflicts["task check engine-lint is defined by fixture-domain and project"]["advisory"]["target_files"] == [
        FIXTURE_PATH,
        ".devkit/config.toml",
    ]
    assert len(conflicts) == 5  # the batch tier may reuse a task check ID


def test_text_conflicts_go_to_stderr_only(make_project, run):
    project = make_project()
    project.configure(
        '[tool.devkit-adaptive]\n[[tool.devkit-adaptive.checks.batch]]\nid = "headless-smoke"\nargv = ["x"]\n'
    )
    outcome = run("show", "-w", str(project.root), expected=1, text=True)
    assert outcome.stdout == ""
    assert "ADAPTIVE_EXTENSION_CONFLICT" in outcome.stderr
    assert "batch check headless-smoke is defined by fixture-domain and project" in outcome.stderr


def test_duplicate_gate_check_within_one_source(run, fixture_copy):
    source = fixture_copy()
    extension = source / "adaptive/extension.toml"
    extension.write_text(
        extension.read_text().replace(
            "[gates.milestone]",
            '[[gates.playtest.checks]]\nid = "play-probe"\nargv = ["python3"]\n\n[gates.milestone]',
        )
    )
    document = run("check", "--bundle", str(source), expected=1).document
    assert [(error["code"], error["message"]) for error in document["errors"]] == [
        ("ADAPTIVE_EXTENSION_CONFLICT", "gate playtest check play-probe is defined twice by fixture-domain")
    ]
