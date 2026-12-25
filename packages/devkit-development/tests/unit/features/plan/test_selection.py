"""Check, role and document-target selection and the plan input rules, without Git or files."""

from __future__ import annotations

import pytest
from devkit_core.base.errors import ArgumentError

from devkit_adaptive.features.extensions.models.schema import (
    KERNEL_ROLES,
    Check,
    Extensions,
    Gate,
    Role,
    kernel_role_file,
    kernel_roles,
)
from devkit_adaptive.features.plan.models.plan import Owner, PlanRequest
from devkit_adaptive.features.plan.services.selection import (
    applies,
    document_targets,
    parse_tier,
    project_check_missing,
    require_gate,
    select_checks,
    select_roles,
)
from devkit_adaptive.features.plan.usecases.plan import given_paths, input_mode

KERNEL = kernel_roles({role: kernel_role_file(role) for role, _ in KERNEL_ROLES})


def _check(identifier: str, *paths: str, source: str = "domain", tier: str = "task") -> Check:
    return Check(id=identifier, source=source, tier=tier, argv=("true",), paths=paths)


def _extensions(**fields) -> Extensions:
    return Extensions(roles=fields.pop("roles", KERNEL), **fields)


@pytest.mark.parametrize(
    ("paths", "changed", "expected"),
    [
        ((), [], True),
        ((), ["anything"], True),
        (("src",), ["src/a.py"], True),
        (("src",), ["src"], True),
        (("src",), ["srcx/a.py"], False),
        (("src/a",), ["src/ab"], False),
        (("src", "scenes"), ["docs/x.md", "scenes/l.tscn"], True),
        ((".",), ["any/path"], True),
        (("src",), [], False),
    ],
)
def test_applies_on_whole_segments(paths, changed, expected):
    assert applies(_check("c", *paths), changed) is expected


def test_select_checks_keeps_merge_order_and_attaches_the_environment():
    extensions = _extensions(task_checks=(_check("b", "docs"), _check("a"), _check("c", "src")))
    env = {"DEVKIT_ADAPTIVE_BASE": "1" * 40, "DEVKIT_ADAPTIVE_CHANGED": "/x.changed"}

    planned = select_checks(extensions, "task", ["src/z.py", "docs/y.md"], env)

    assert [item.check.id for item in planned] == ["b", "a", "c"]
    assert planned[0].to_dict()["env"] == env
    assert [item.check.id for item in select_checks(extensions, "task", ["other"], {})] == ["a"]
    assert select_checks(extensions, "task", ["other"], {})[0].to_dict()["env"] == {}


def test_roles_per_tier():
    overlay = Role(id="engine-reviewer", source="domain", subagent="reviewer", extends="reviewer", file="r.md")
    critic = Role(id="play-critic", source="domain", subagent="play-critic")
    gate = Gate(name="playtest", source="domain", roles=("play-critic", "reviewer", "disabled-role"))
    extensions = _extensions(roles=(*KERNEL, critic, overlay), gates=(gate,))

    assert select_roles(extensions, "task") == ()
    batch = select_roles(extensions, "batch")
    assert [(item.role.id, [o.id for o in item.overlays]) for item in batch] == [
        ("reviewer", ["engine-reviewer"]),
        ("documenter", []),
    ]
    playtest = select_roles(extensions, "gate:playtest")
    assert [(item.role.id, [o.id for o in item.overlays]) for item in playtest] == [
        ("play-critic", []),
        ("reviewer", ["engine-reviewer"]),
    ]
    assert batch[0].to_dict()["overlays"][0]["id"] == "engine-reviewer"


def test_tier_parsing_and_gate_requirement():
    assert parse_tier("task") == "task"
    assert parse_tier("gate:playtest") == "gate:playtest"
    for value in ("", "landing", "gate:", "Task"):
        with pytest.raises(ArgumentError):
            parse_tier(value)
    extensions = _extensions(gates=(Gate(name="playtest", source="domain"),))
    require_gate(extensions, "gate:playtest")
    require_gate(extensions, "batch")
    with pytest.raises(ArgumentError, match="declared gates: playtest"):
        require_gate(extensions, "gate:nightly")


def test_project_check_missing_only_counts_project_batch_checks():
    assert project_check_missing(_extensions())
    assert project_check_missing(_extensions(batch_checks=(_check("smoke", tier="batch"),)))
    assert project_check_missing(_extensions(task_checks=(_check("lint", source="project"),)))
    assert not project_check_missing(_extensions(batch_checks=(_check("tests", source="project", tier="batch"),)))


def test_document_targets():
    owner = Owner("CAP-A", "docs/behavior/capabilities/a/CAP-A.md")
    changed = [
        ".devkit/adaptive-dev.md",
        "assets/x.png",
        "docs/behavior/capabilities/a/CAP-A.md",
        "src/a/b.py",
        "src/c.py",
        "assets-other/y",
    ]

    documents, uncovered = document_targets(
        changed, {"src/a/b.py": [owner], "src/c.py": []}, ["assets"], ["docs/behavior/capabilities/a/CAP-A.md"]
    )

    assert [item.to_dict() for item in documents] == [
        {"path": "src/a/b.py", "owners": [{"id": "CAP-A", "path": "docs/behavior/capabilities/a/CAP-A.md"}]}
    ]
    assert uncovered == ("src/c.py", "assets-other/y")


def test_an_ignored_path_with_an_owner_stays_a_document_target():
    owner = Owner("CAP-A", "a.md")
    documents, uncovered = document_targets(["assets/x"], {"assets/x": [owner]}, ["assets"], [])
    assert [item.path for item in documents] == ["assets/x"]
    assert uncovered == ()


@pytest.mark.parametrize(
    ("request_", "mode"),
    [
        (PlanRequest("task", paths=("a",)), "paths"),
        (PlanRequest("task", base="HEAD"), "base"),
        (PlanRequest("task", task="t1"), "task"),
    ],
)
def test_input_mode(request_, mode):
    assert input_mode(request_) == mode


@pytest.mark.parametrize(
    "request_",
    [
        PlanRequest("task"),
        PlanRequest("task", paths=("a",), base="HEAD"),
        PlanRequest("task", base="HEAD", task="t1"),
        PlanRequest("task", paths=("a",), task="t1"),
    ],
)
def test_input_mode_needs_exactly_one(request_):
    with pytest.raises(ArgumentError, match="exactly one"):
        input_mode(request_)


def test_given_paths_are_normalized_sorted_and_unique():
    assert given_paths(("src/b.py", "./src/a.py", "src//b.py", "docs/")) == ("docs", "src/a.py", "src/b.py")
    for invalid in ("", "/abs", "../up", "src/*.py", "a\\b"):
        with pytest.raises(ArgumentError):
            given_paths((invalid,))
