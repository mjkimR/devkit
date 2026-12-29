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


def test_graph_batch_retry_and_reopen_after_edit(repo: Path) -> None:
    write_file(repo, "docs/target.md", "---\nid: UC-target\n---\n")
    source = write_file(repo, "docs/source.md", "---\nid: UC-source\n---\n`UC-target`\n")
    write_file(repo, "docs/also.md", "---\nid: UC-also\n---\n`UC-target`\n")
    prefix = [sys.executable, "-m", "devkit_dist", "docs", "graph"]

    def query(*args: str, code: int = 0) -> dict:
        result = subprocess.run([*prefix, *args, "--format", "json"], cwd=repo, capture_output=True, check=False)
        assert result.returncode == code and not result.stderr, result
        return json.loads(result.stdout)

    first = {"seed": "UC-target", "direction": "in", "limit": 1}
    batch = json.dumps([first, {"seed": "UC-missing"}, {"seed": "UC-source"}])
    data = query("paths", "--batch", batch, code=2)
    assert [item["exit_code"] for item in data["results"]] == [0, 2, 0]
    assert data["errors"][0]["code"] == "DOCS_ID_UNRESOLVED" and data["errors"][0]["positions"] == [2]
    assert data["results"][0]["data"]["next"] == 1
    assert query("paths", "UC-target", "--direction", "in", "--limit", "1", "--offset", "1")["next"] is None
    handle = data["results"][2]["data"]["hops"][0]["handle"]
    assert query("detail", handle)["total"] == 1
    source.write_text(source.read_text() + "`UC-target`\n")
    assert query("detail", handle, code=2)["error"]["code"] == "ARGUMENT_INVALID"
    fresh = query("paths", "--batch", batch, code=2)["results"][2]["data"]
    assert fresh["hops"] == query("paths", "UC-source")["hops"]
    assert fresh["hops"][0]["handle"] != handle and fresh["hops"][0]["count"] == 2
