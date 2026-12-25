"""Use Git trees for both phases, including the commit hook's command-scoped settings."""

import os
import shlex
import subprocess
import sys
from pathlib import Path

import pytest
from spec_support.delivery import _devkit, _make_synced_repo
from spec_support.scope import GIT_ENV, git, write

PROP = "docs/work/proposals/PROP-api"
ANCHOR = PROP + "/proposal.md"
OTHER = "docs/work/proposals/PROP-other"


def _proposal(repo, name="api", status="draft", extra=""):
    return write(
        repo,
        f"docs/work/proposals/PROP-{name}/proposal.md",
        f'---\nid: PROP-{name}\nstatus: {status}\n"workflow": sdd-proposal\n{extra}---\n',
    )


@pytest.mark.parametrize("status", ["draft", "rejected"])
def test_real_precommit_and_ci_require_matching_retirement(tmp_path: Path, synced_template: Path, status: str):
    repo = _make_synced_repo(tmp_path, synced_template, extra_config='[development]\napproach="adaptive-dev"')
    _proposal(repo, status=status)
    _proposal(repo, "other")
    write(repo, "legacy.txt", "merged planning edits\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "retain proposals")
    base = git(repo, "rev-parse", "HEAD")
    git(repo, "config", "devkit.retirement", "reject PROP-api")
    hook = write(
        repo,
        ".git/hooks/pre-commit",
        f"#!/bin/sh\nexec {shlex.quote(sys.executable)} -m devkit_dist gate run pre-commit\n",
    )
    hook.chmod(0o755)
    git(repo, "rm", "-qr", PROP, OTHER)
    if status == "rejected":
        write(repo, "legacy.txt", "restored\n")
        git(repo, "add", "legacy.txt")
    args = ["-c", "devkit.retirement=reject PROP-api"]
    message = [
        "commit",
        "-qm",
        "user rejects this change because it is obsolete",
        "-m",
        "Devkit-Retirement: reject PROP-api",
    ]
    for options, anchor in (([], ANCHOR), (args, OTHER + "/proposal.md")):
        result = subprocess.run(
            ["git", *options, *message], cwd=repo, env={**os.environ, **GIT_ENV}, capture_output=True, text=True
        )
        assert result.returncode == 1 and anchor in result.stderr and "RULE-spec-lifecycle" in result.stderr, (
            result.stderr
        )
    git(repo, "restore", "--source=HEAD", "--staged", "--worktree", OTHER)
    git(repo, *args, *message)
    result = _devkit("rules", "check", "--ci", "--base", base, "-w", str(repo))
    assert result.returncode == 0, result.stdout + result.stderr
    git(repo, "rm", "-qr", OTHER)
    # Produce a bad history with the same unrelated loss the hook blocked.
    git(repo, "-c", "core.hooksPath=/dev/null", *message)
    result = _devkit("rules", "check", "--ci", "--base", base, "-w", str(repo))
    assert result.returncode != 0 and OTHER + "/proposal.md" in result.stdout + result.stderr
