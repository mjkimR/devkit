"""Schema 1 parsing of one source: what it declares and each invalid item."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from devkit_adaptive.features.extensions.models.schema import (
    KERNEL_ROLES,
    Check,
    Role,
    Route,
    Source,
    kernel_roles,
    parse,
)

FIXTURE = (
    Path(__file__).resolve().parents[3] / "support/fixture_domain/src/fixture_domain/bundle/adaptive/extension.toml"
)
BUNDLE = Source("domain", "bundle", "domain/adaptive/extension.toml")
PROJECT = Source("project", "project", ".devkit/config.toml")


def messages(data, source=BUNDLE):
    return [finding.message for finding in parse(data, source)[1]]


def test_fixture_extension_parses_without_findings():
    contribution, findings = parse(tomllib.loads(FIXTURE.read_text()), Source("fixture-domain", "bundle", None))
    assert findings == []
    assert [role.id for role in contribution.roles] == [
        "play-critic",
        "build-critic",
        "engine-planner",
        "engine-implementer",
        "engine-reviewer",
    ]
    assert contribution.roles[2] == Role(
        "engine-planner",
        "fixture-domain",
        "role-worker",
        "planner",
        "roles/engine-planner.md",
        "Engine module and slot rules for planning",
    )
    assert contribution.task_checks[0] == Check(
        "engine-lint",
        "fixture-domain",
        "task",
        ("python3", "bundle:scripts/engine_lint.py"),
        ("src", "scenes"),
        120,
        ("python3", "bundle:scripts/engine_lint.py"),
    )
    assert [gate.name for gate in contribution.gates] == ["playtest", "milestone"]
    assert contribution.gates[0].checks[0].tier == "gate:playtest"
    assert contribution.routes[2] == Route("frame re-examination", "fixture-domain", None, "frame-review")
    assert contribution.hub_only == ("engine.project", "uv.lock", "docs/decisions/materials/*/status.md")
    assert contribution.docs_ignore == ("assets",)
    assert contribution.entry_read == ("references/phases.md",)
    assert contribution.headings == ("Play evidence index", "Pilot branches")


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({}, "domain: schema: schema is required; this kernel reads schema 1 or 2"),
        ({"schema": 3, "roles": "ignored"}, "domain: schema: unknown schema 3; this kernel reads schema 1 or 2"),
        ({"schema": True}, "domain: schema: unknown schema True; this kernel reads schema 1 or 2"),
        ({"schema": "1"}, "domain: schema: unknown schema '1'; this kernel reads schema 1 or 2"),
    ],
)
def test_schema_must_be_one_or_two_and_stops_the_source(data, expected):
    assert messages(data) == [expected]


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"roles": [{"id": "x", "subagent": "x", "extends": "planner", "file": "f.md"}]}, "not both"),
        ({"roles": [{"id": "x"}]}, "a role declares subagent (domain role) or extends (overlay)"),
        ({"roles": [{"id": "x", "extends": "planner"}]}, "an overlay needs file"),
        ({"roles": [{"id": "x", "extends": "builder", "file": "f.md"}]}, "'builder' is not a kernel role"),
        ({"roles": [{"id": "x", "subagent": "Bad"}]}, "ID 'Bad' must match"),
        ({"roles": [{"id": "-x", "subagent": "x"}]}, "ID '-x' must match"),
        ({"roles": [{"id": "x" * 41, "subagent": "x"}]}, "must match"),
        ({"roles": [{"id": "x", "subagent": "x", "colour": 1}]}, "unknown keys colour"),
        ({"roles": [{"id": "x", "extends": "planner", "file": "../f.md"}]}, "must not contain '..'"),
        ({"roles": [{"id": "x", "extends": "planner", "file": "/abs.md"}]}, "must be relative"),
        ({"roles": {"id": "x"}}, "roles: expected an array of tables"),
        ({"checks": {"task": [{"id": "c", "argv": []}]}}, "expected a nonempty array of nonempty strings"),
        ({"checks": {"task": [{"id": "c", "argv": "make lint"}]}}, "expected a nonempty array"),
        ({"checks": {"task": [{"id": "c", "argv": ["x"], "timeout": True}]}}, "positive integer"),
        ({"checks": {"task": [{"id": "c", "argv": ["x"], "paths": []}]}}, "nonempty array"),
        ({"checks": {"task": [{"id": "c", "argv": ["x"], "paths": ["src/?"]}]}}, "glob characters"),
        ({"checks": {"task": [{"id": "c", "argv": ["x"], "paths": ["src//a"]}]}}, "canonical"),
        ({"checks": {"task": [{"id": "c", "argv": ["bundle:../x.py"]}]}}, "must not contain '..'"),
        ({"checks": {"nightly": []}}, "checks: unknown keys nightly"),
        ({"gates": {"Bad Gate": {"roles": ["x"]}}}, "gates.Bad Gate: ID 'Bad Gate' must match"),
        ({"gates": {"g": {"roles": ["x"], "when": "always"}}}, "gates.g: unknown keys when"),
        ({"gates": {"g": {"roles": ["X"]}}}, "gates.g.roles[0]: ID 'X' must match"),
        ({"entry": {"routes": [{"when": "w"}]}}, "exactly one of read"),
        ({"entry": {"routes": [{"when": "w", "read": "a.md", "skill": "s"}]}}, "exactly one of read"),
        ({"entry": {"routes": [{"when": "", "skill": "s"}]}}, "entry.routes[0].when: expected a nonempty one-line"),
        ({"entry": {"read": ["bundle:a.md"]}}, "document paths are written without bundle:"),
        ({"current_context": {"headings": ["two\nlines"]}}, "expected a nonempty one-line string"),
        (
            {"boundary": {"hub_only": ["docs/*/status.md"]}},
            "boundary.hub_only[0]: docs/*/status.md: a pattern needs schema = 2",
        ),
        ({"docs": {"ignore": ["assets/*"]}}, "glob characters"),
        ({"docs": {"ignore": "assets/"}}, "docs.ignore: expected a nonempty array"),
        ({"disable": ["x"]}, "top level: unknown keys disable"),
    ],
)
def test_invalid_items(data, expected):
    found = messages({"schema": 1, **data})
    assert len(found) == 1 and expected in found[0], found


def test_project_table_rules():
    data = {
        "roles": [
            {"id": "local", "subagent": "play-critic"},
            {"id": "overlay", "extends": "reviewer", "file": "docs/review.md"},
        ],
        "checks": {"batch": [{"id": "verify", "argv": ["just", "verify"]}, {"id": "b", "argv": ["bundle:x.py"]}]},
        "disable": ["play-critic", "Bad"],
    }
    contribution, findings = parse(data, PROJECT)
    assert [finding.message for finding in findings] == [
        "project: roles[0] (local): a project role extends a kernel role (extends and file); subagent is for bundle "
        "roles",
        "project: checks.batch[1] (b).argv[0]: bundle:x.py: project checks use project-relative paths, not bundle:",
        "project: disable[1]: ID 'Bad' must match [a-z0-9][a-z0-9-]{0,39}",
    ]
    assert [role.id for role in contribution.roles] == ["overlay"]
    assert [check.id for check in contribution.batch_checks] == ["verify"]
    assert contribution.disable == ("play-critic",)
    assert messages({"schema": 1}, PROJECT) == [
        "project: top level: unknown keys schema (allowed: boundary, checks, "
        "current_context, disable, docs, entry, gates, roles)"
    ]


def test_prefixes_are_normalized_and_deduplicated():
    contribution, findings = parse({"schema": 1, "boundary": {"hub_only": ["uv.lock", "./", "docs/", "docs"]}}, BUNDLE)
    assert findings == []
    assert contribution.hub_only == ("uv.lock", ".", "docs")


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
def test_hub_only_keeps_patterns_beside_normalized_prefixes():
    data = {
        "schema": 2,
        "boundary": {"hub_only": ["docs/decisions/materials/*/status.md", "uv.lock/", "**/*.lock/", "*.lock"]},
    }
    contribution, findings = parse(data, BUNDLE)
    assert findings == []
    assert contribution.hub_only == ("docs/decisions/materials/*/status.md", "uv.lock", "**/*.lock", "*.lock")


@pytest.mark.contract("CAP-DLV-adaptive-kernel#glob-scope")
@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        ("docs/**x", "boundary.hub_only[0]: docs/**x: ** must be a whole segment"),
        ("docs/[ab", "boundary.hub_only[0]: docs/[ab: a [ character class"),
        ("/docs/*", "boundary.hub_only[0]: /docs/*: a pattern is relative"),
    ],
)
def test_an_invalid_hub_only_pattern_is_refused_under_schema_2(entry, expected):
    found = messages({"schema": 2, "boundary": {"hub_only": [entry]}})
    assert len(found) == 1 and expected in found[0], found


def test_the_project_table_accepts_hub_only_patterns():
    contribution, findings = parse({"boundary": {"hub_only": ["docs/*/status.md"]}}, PROJECT)
    assert findings == []
    assert contribution.hub_only == ("docs/*/status.md",)


def test_findings_name_the_source_file():
    _, findings = parse({"schema": 3}, BUNDLE)
    assert findings[0].code == "ADAPTIVE_EXTENSION_INVALID"
    assert findings[0].target_files == ("domain/adaptive/extension.toml",)
    assert int(findings[0].exit_code) == 1


def test_kernel_roles_constant():
    roles = kernel_roles({role: f"roles/{role}.md" for role, _ in KERNEL_ROLES})
    assert [(role.id, role.base, role.source) for role in roles] == [
        ("planner", "role-worker", "kernel"),
        ("implementer", "implementer", "kernel"),
        ("reviewer", "reviewer", "kernel"),
        ("documenter", "implementer", "kernel"),
        ("clarifier", "role-worker", "kernel"),
        ("lead", "role-worker", "kernel"),
    ]
