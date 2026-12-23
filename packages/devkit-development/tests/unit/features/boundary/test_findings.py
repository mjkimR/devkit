"""Audit findings from task changes, without Git."""

import pytest

from devkit_adaptive.features.boundary.models.record import BoundaryRecord, TaskChanges
from devkit_adaptive.features.boundary.services.audit import findings

BASE = "1" * 40
HEAD = "2" * 40


def changes(*, commit=False, descendant=True, commits=0, committed=(), uncommitted=(), dirty_changed=()):
    record = BoundaryRecord("t1", "/wt", BASE, ("src",), commit, {}, "2026-12-10T09:00:00Z")
    return TaskChanges(record, HEAD, descendant, commits, tuple(committed), tuple(uncommitted), tuple(dirty_changed))


def pairs(items):
    return [(item.kind, item.path or item.commit) for item in items]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit")
def test_each_kind():
    found = changes(
        commits=1, committed=["src/a", "docs/x"], uncommitted=["src/hub/y", "notes.txt"], dirty_changed=["notes.txt"]
    )
    assert pairs(findings(found, ("src/hub",))) == [
        ("commit-not-granted", HEAD),
        ("outside-scope", "docs/x"),
        ("outside-scope", "notes.txt"),
        ("dirty-at-assign-changed", "notes.txt"),
        ("hub-only", "src/hub/y"),
    ]


@pytest.mark.contract("CAP-DLV-adaptive-kernel#boundary-audit")
def test_commit_authority_and_descent():
    assert findings(changes(commit=True, commits=3, committed=["src/a"]), ()) == []
    assert pairs(findings(changes(descendant=False, commits=0), ())) == [("head-not-descendant", HEAD)]
    assert findings(changes(uncommitted=["src/ab"]), ("src/a",)) == []
