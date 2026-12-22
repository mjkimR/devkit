"""Run the graph commands as the installed module, also from a commit hook."""

from __future__ import annotations

import json
import shlex
import subprocess
import sys
from pathlib import Path

from coresupport.git import git
from coresupport.git import repo as repo
from docs_support.contract import write_file


def test_module_lists_a_citation_and_opens_its_handle(repo: Path) -> None:
    write_file(repo, "docs/target.md", "---\nid: UC-target\n---\n")
    write_file(repo, "docs/source.md", "---\nid: UC-source\n---\nSee `UC-target`.\n")

    def run(*args: str) -> dict[str, list[dict[str, object]]]:
        command = [sys.executable, "-m", "devkit_dist", "docs", "graph", *args, "--format", "json"]
        return json.loads(subprocess.run(command, cwd=repo, capture_output=True, check=True).stdout)

    (hop,) = run("paths", "UC-target", "--direction", "in")["hops"]
    (item,) = run("detail", str(hop["handle"]))["occurrences"]
    assert (hop["source"], item["line"]) == ("UC-source", 4)


def test_partial_commit_compares_only_its_temporary_index(repo: Path) -> None:
    write_file(repo, "docs/model.md", "---\nid: UC-model\n---\n")
    write_file(repo, "docs/source.md", "---\nid: UC-source\n---\n" + "See `UC-model`.\n" * 3)
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "baseline")
    write_file(repo, "docs/other.md", "---\nid: UC-other\n---\n`ADR-added`\n")
    git(repo, "add", "docs/other.md")
    (repo / "docs/model.md").unlink()
    git(repo, "config", "core.hooksPath", ".git/hooks")
    hook = write_file(
        repo,
        ".git/hooks/pre-commit",
        "#!/bin/sh\nset -eu\n"
        'export DEVKIT_GIT_INDEX_FILE="$(cd "$(dirname "$GIT_INDEX_FILE")" && pwd)/$(basename "$GIT_INDEX_FILE")"\n'
        "unset GIT_INDEX_FILE\n"
        f"{shlex.quote(sys.executable)} -m devkit_dist docs graph changes --staged --format json > result\n",
    )
    hook.chmod(0o755)
    git(repo, "commit", "-qm", "partial", "--only", "--", "docs/model.md")
    (group,) = json.loads((repo / "result").read_bytes())["groups"]
    assert (group["kind"], group["count"]) == ("lost", 3)
