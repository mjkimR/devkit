"""Merge order, conflicts, disable and reference validation of the resolved extensions."""

from __future__ import annotations

from pathlib import Path

from devkit_adaptive.features.extensions.models.schema import (
    KERNEL_ROLES,
    Check,
    Contribution,
    Extensions,
    Gate,
    Role,
    Route,
    Source,
    kernel_roles,
)
from devkit_adaptive.features.extensions.repositories.sources import LoadedSource
from devkit_adaptive.features.extensions.services.merge import merge
from devkit_adaptive.features.extensions.services.validate import (
    apply_disable,
    references,
    subagents,
    unresolved_commands,
)

KERNEL = kernel_roles({role: f"k/{role}.md" for role, _ in KERNEL_ROLES})
ALPHA = Source("alpha", "bundle", "alpha.toml")
BETA = Source("beta", "bundle", "beta.toml")
PROJECT = Source("project", "project", ".devkit/config.toml")


def check(identifier, source, tier="task", argv=("true",)):
    return Check(identifier, source, tier, tuple(argv), declared_argv=tuple(argv))


def test_merge_order_kernel_then_sources_in_given_order():
    alpha = Contribution(
        roles=(Role("a-overlay", "alpha", "reviewer", "reviewer", "a.md"),),
        task_checks=(check("lint", "alpha"),),
        hub_only=("uv.lock",),
        headings=("Alpha",),
    )
    project = Contribution(
        task_checks=(check("unit", "project"),),
        batch_checks=(check("lint", "project", "batch"),),
        hub_only=("uv.lock", "pyproject.toml"),
        headings=("Alpha", "Project"),
    )
    merged, findings = merge(KERNEL, [(ALPHA, alpha), (PROJECT, project)])
    assert findings == []
    assert merged is not None
    assert [role.id for role in merged.roles] == [*(role for role, _ in KERNEL_ROLES), "a-overlay"]
    assert [(c.id, c.source) for c in merged.task_checks] == [("lint", "alpha"), ("unit", "project")]
    assert [(c.id, c.source) for c in merged.batch_checks] == [("lint", "project")]
    assert merged.hub_only == ("uv.lock", "pyproject.toml")
    assert merged.headings == ("Alpha", "Project")
    assert merged.sources == (ALPHA, PROJECT)


def test_every_conflict_is_collected_and_no_result_is_returned():
    alpha = Contribution(
        roles=(Role("critic", "alpha", "critic"), Role("planner", "alpha", "role-worker", "planner", "p.md")),
        task_checks=(check("lint", "alpha"), check("lint", "alpha")),
        gates=(Gate("play", "alpha", checks=(check("probe", "alpha", "gate:play"),)),),
        routes=(Route("Observation work", "alpha", read="a.md"),),
    )
    beta = Contribution(
        roles=(Role("critic", "beta", "critic"),),
        gates=(Gate("play", "beta"),),
        routes=(Route(" observation  WORK ", "beta", skill="s"),),
    )
    merged, findings = merge(KERNEL, [(ALPHA, alpha), (BETA, beta)])
    assert merged is None
    assert [(finding.code, finding.message, finding.target_files) for finding in findings] == [
        ("ADAPTIVE_EXTENSION_CONFLICT", "role planner is defined by kernel and alpha", ("alpha.toml",)),
        ("ADAPTIVE_EXTENSION_CONFLICT", "task check lint is defined twice by alpha", ("alpha.toml",)),
        ("ADAPTIVE_EXTENSION_CONFLICT", "role critic is defined by alpha and beta", ("alpha.toml", "beta.toml")),
        ("ADAPTIVE_EXTENSION_CONFLICT", "gate play is defined by alpha and beta", ("alpha.toml", "beta.toml")),
        (
            "ADAPTIVE_EXTENSION_CONFLICT",
            "route condition ' observation  WORK ' is defined by alpha and beta",
            ("alpha.toml", "beta.toml"),
        ),
    ]


def test_same_check_id_in_two_gates_is_allowed():
    alpha = Contribution(
        gates=(
            Gate("one", "alpha", checks=(check("probe", "alpha", "gate:one"),)),
            Gate("two", "alpha", checks=(check("probe", "alpha", "gate:two"),)),
        )
    )
    merged, findings = merge(KERNEL, [(ALPHA, alpha)])
    assert findings == [] and merged is not None
    assert merged.checks("gate:two")[0].id == "probe"


def merged_extensions():
    return Extensions(
        roles=(*KERNEL, Role("critic", "alpha", "critic"), Role("other", "alpha", "other")),
        task_checks=(check("lint", "alpha"), check("unit", "project")),
        batch_checks=(check("lint", "alpha", "batch"),),
        gates=(
            Gate("play", "alpha", roles=("critic", "other"), checks=(check("lint", "alpha", "gate:play"),)),
            Gate("ship", "alpha", roles=("critic",)),
        ),
        sources=(ALPHA, PROJECT),
    )


def test_disable_removes_roles_checks_and_gates_by_id():
    result = apply_disable(merged_extensions(), ("critic", "lint", "ship"))
    assert [role.id for role in result.roles] == [*(role for role, _ in KERNEL_ROLES), "other"]
    assert [c.id for c in result.task_checks] == ["unit"]
    assert result.batch_checks == ()
    assert [(gate.name, gate.roles, gate.checks) for gate in result.gates] == [("play", ("other",), ())]
    assert result.disabled == ("critic", "lint", "ship")


def test_references_report_gate_roles_and_disable_ids():
    extensions = merged_extensions()
    extensions = Extensions(
        roles=extensions.roles,
        gates=(Gate("play", "alpha", roles=("critic", "ghost")),),
        sources=extensions.sources,
    )
    project = LoadedSource(PROJECT, {}, lambda relative: relative)
    findings = references(extensions, ("critic", "absent", "planner"), project)
    assert [(finding.message, finding.target_files) for finding in findings] == [
        ("alpha: gates.play.roles: ghost names no role", ("alpha.toml",)),
        ("project: disable: absent names no role, check or gate", (".devkit/config.toml",)),
        ("project: disable: planner is a kernel role, which cannot be disabled", (".devkit/config.toml",)),
    ]
    assert references(extensions, ("absent",), None)[0].message == "alpha: gates.play.roles: ghost names no role"


def test_subagents_must_be_shipped_by_the_same_bundle():
    loaded = LoadedSource(ALPHA, {}, lambda relative: relative, frozenset({"critic"}))
    contribution = Contribution(
        roles=(
            Role("critic", "alpha", "critic"),
            Role("ghost", "alpha", "ghost"),
            Role("overlay", "alpha", "reviewer", "reviewer", "o.md"),
        )
    )
    assert [finding.message for finding in subagents(loaded, contribution)] == [
        "alpha: roles (ghost).subagent: ghost is not a subagent asset of bundle alpha"
    ]


def test_unresolved_commands(tmp_path: Path):
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin/tool").write_text("#!/bin/sh\n")
    (tmp_path / "bin/tool").chmod(0o755)
    (tmp_path / "script.py").write_text("")
    extensions = Extensions(
        roles=KERNEL,
        task_checks=(
            check("bare", "alpha", argv=("git", "status")),
            check("absent", "alpha", argv=("devkit-absent-command-xyz",)),
            check("relative", "project", argv=("bin/tool",)),
            check("relative-absent", "project", argv=("bin/absent",)),
            Check("mapped", "alpha", "task", ("script.py",), declared_argv=("bundle:script.py",)),
            Check("mapped-absent", "alpha", "task", ("gone.py",), declared_argv=("bundle:gone.py",)),
        ),
        sources=(ALPHA, PROJECT),
    )
    findings = unresolved_commands(extensions, tmp_path)
    assert [(finding.code, finding.message) for finding in findings] == [
        (
            "ADAPTIVE_COMMAND_UNRESOLVED",
            "alpha: check absent (task): command devkit-absent-command-xyz does not resolve",
        ),
        ("ADAPTIVE_COMMAND_UNRESOLVED", "project: check relative-absent (task): command bin/absent does not resolve"),
        ("ADAPTIVE_COMMAND_UNRESOLVED", "alpha: check mapped-absent (task): command gone.py does not resolve"),
    ]
