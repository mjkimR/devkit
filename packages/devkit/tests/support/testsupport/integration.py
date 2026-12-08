"""Integration test helpers: a fixture readiness provider, a fake GitHub client and a prepared repository with one
ready worktree."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import devkit_agt.features.integration.services.providers as providers
import pytest
from devkit_agt.features.integration import Evidence, Readiness
from devkit_agt.features.integration.models.contracts import Repository
from devkit_agt.features.integration.repositories.github import NETWORK_TIMEOUT, GitHub
from devkit_agt.features.worktree import locate, start
from devkit_agt.features.worktree.repositories.gh import CommandResult

from testsupport.rules import git, init_repo, write


@dataclass
class Entry:
    name: str
    value: str
    target: Any
    dist: Any = None

    def load(self):
        return self.target


class Provider:
    allowed = True
    disclosure = "fixture checks on the merged result only"
    calls: list

    def __init__(self) -> None:
        self.calls = []

    def check(self, context):
        plan = context.finish
        self.calls.append(context)
        ready = git(Path(plan.base), "show", f"{plan.source_sha}:ready.txt") == "ready"
        return Readiness(
            plan.source_sha,
            plan.target_sha,
            (Evidence("FIXTURE_CHECK_PASSED", plan.source_sha), Evidence("TARGET_SHA", plan.target_sha)),
            () if ready and self.allowed else ("finish the fixture checks",),
            result_sha=context.result_sha,
            disclosure=self.disclosure,
        )


@pytest.fixture
def ready_provider(monkeypatch: pytest.MonkeyPatch):
    provider = Provider()
    original = providers.metadata.entry_points

    def entries(**kw):
        if kw.get("group") == "devkit.integration.readiness":
            return [Entry("fixture", "fixture:provider", provider)] if kw.get("name") == "fixture" else []
        if kw.get("group") == "devkit.post_finish":
            return []
        return original(**kw)

    monkeypatch.setattr(providers.metadata, "entry_points", entries)
    return provider


@pytest.fixture
def repo(tmp_path: Path, ready_provider) -> tuple[Path, Path]:
    base = init_repo(tmp_path / "repo")
    write(base, ".devkit/config.toml", "")
    write(base, ".gitignore", ".devkit/transient/\n")
    git(base, "add", ".")
    git(base, "commit", "-qm", "configure integration")
    created = start(locate(base), "dev-demo")
    write(created.path, "ready.txt", "ready\n")
    git(created.path, "add", ".")
    git(created.path, "commit", "-qm", "implement fixture")
    return base, created.path


class FakeGitHub(GitHub):
    def __init__(self, root, remote):
        super().__init__(root)
        self.remote = remote
        self.pr = None
        self.pending = False
        self.failed = False
        self.mode = "checked"
        self.merge_calls = 0
        self.block_delete = False
        self.after_merge = None

    def _remaining(self) -> float:
        """A clock-free budget: the real one races the monotonic clock and flakes under load."""
        return NETWORK_TIMEOUT

    def resolve(self, remote):
        return Repository(remote, str(self.remote), str(self.remote), "github.example", "owner/repo", False)

    def rules(self, repository, branch):
        return []

    def find(self, repository, branch):
        return [dict(self.pr)] if self.pr else []

    def view(self, repository, number):
        assert self.pr is not None
        return dict(self.pr)

    def checks(self, repository, number):
        return [{"name": "ci", "bucket": "fail" if self.failed else "pending" if self.pending else "pass"}]

    def create(self, repository, branch, target):
        self.pr = {
            "number": 12,
            "url": "https://github.example/owner/repo/pull/12",
            "state": "OPEN",
            "isDraft": False,
            "isCrossRepository": False,
            "headRefName": branch,
            "baseRefName": target,
            "headRefOid": self.ref(repository, f"refs/heads/{branch}"),
            "mergeCommit": None,
            "mergeable": "MERGEABLE",
            "mergeStateStatus": "CLEAN",
            "reviewDecision": "",
        }
        return CommandResult(0)

    def merge(self, repository, number, source, branch, target):
        self.merge_calls += 1
        if self.mode == "queue-added":
            return CommandResult(1, http_status=405)
        if self.mode == "unknown":
            return CommandResult(None)
        parent = self.ref(repository, f"refs/heads/{target}")
        assert parent is not None and self.pr is not None
        tree = git(self.root, "rev-parse", f"{source}^{{tree}}")
        if self.mode == "advanced":
            parent = git(
                self.root,
                "commit-tree",
                git(self.root, "rev-parse", f"{parent}^{{tree}}"),
                "-p",
                parent,
                "-m",
                "foreign advance",
            )
        if self.mode == "rewritten-base":
            parent = git(self.root, "commit-tree", tree, "-m", "unrelated target")
        if self.mode == "tree-mismatch":
            tree = git(self.root, "rev-parse", f"{parent}^{{tree}}")
        parents = ["-p", parent] + ([] if self.mode == "squash" else ["-p", source])
        merge = git(self.root, "commit-tree", tree, *parents, "-m", "platform merge")
        landing = source if self.mode == "merge-not-contained" else parent if self.mode == "source-lost" else merge
        git(self.root, "push", "--force", str(self.remote), f"{landing}:refs/heads/{target}")
        self.pr["state"] = "MERGED"
        self.pr["mergeCommit"] = {"oid": merge}
        if self.after_merge:
            self.after_merge()
        return CommandResult(0)

    def dependents(self, repository, branch):
        return [{"number": 13}] if self.block_delete else []
