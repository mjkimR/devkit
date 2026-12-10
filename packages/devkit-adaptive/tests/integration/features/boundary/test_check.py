"""AC-11: scope overlap between recorded tasks."""

from __future__ import annotations

import pytest

from .conftest import repository_state


@pytest.mark.contract("CAP-DLV-adaptive-kernel#scope-overlap", "CAP-DLV-adaptive-kernel#literal-scope")
def test_disjoint_scopes_pass_and_overlaps_are_reported_per_pair(repo, linked, run):
    run("snapshot", "--task", "a", "--scope", "src/a")
    run("snapshot", "--task", "ab", "--scope", "src/ab", "--worktree", str(linked))
    before = repository_state(repo, linked)
    document = run("check").document
    assert document["overlaps"] == []
    assert document["errors"] == []

    run("snapshot", "--task", "whole", "--scope", ".")
    run("snapshot", "--task", "nested", "--scope", "src/a/deep")
    outcome = run("check", expected=1)
    pairs = [overlap["tasks"] for overlap in outcome.document["overlaps"]]
    assert pairs == [["a", "nested"], ["a", "whole"], ["ab", "whole"], ["nested", "whole"]]
    assert outcome.codes() == ["ADAPTIVE_SCOPE_OVERLAP"] * 4
    assert repository_state(repo, linked) == before


def test_check_text_output(repo, run):
    run("snapshot", "--task", "a", "--scope", "src/a")
    run("snapshot", "--task", "b", "--scope", "src")
    outcome = run("check", text=True, expected=1)
    assert outcome.stdout.splitlines() == [
        "[OVERLAP: a scope=src/a other=b other_scope=src]",
        "[SUMMARY: tasks=2 overlaps=1]",
    ]
    assert "ADAPTIVE_SCOPE_OVERLAP" in outcome.stderr
    assert "uv run devkit adaptive boundary" in outcome.stderr


def test_no_records_pass(run):
    assert run("check").document == {"tasks": [], "overlaps": [], "errors": [], "notices": []}
