"""Commits in isolated tests start no background Git maintenance, whose lock races with whole-tree comparisons."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from coresupport.git import git


@pytest.mark.parametrize("runner", ["inherited environment", "coresupport.git"])
def test_a_commit_starts_no_background_maintenance(repo: Path, runner: str) -> None:
    trace = repo.parent / "trace"
    git(repo, "config", "alias.traced", f"!GIT_TRACE='{trace}' git commit -q --allow-empty -m fixture")
    if runner == "coresupport.git":
        git(repo, "traced")
    else:
        subprocess.run(["git", "-C", str(repo), "traced"], check=True, capture_output=True)
    text = trace.read_text(encoding="utf-8")
    assert "built-in: git commit" in text
    assert "git maintenance run" not in text
