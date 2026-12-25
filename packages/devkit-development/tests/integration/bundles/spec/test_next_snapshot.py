"""Run the navigator's documented Git reads against a moving local base."""

import re
import shlex
import subprocess
from pathlib import Path

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

WORK = raw("skills/spec-next/references/next-work.md")


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def _reads() -> tuple[str, str, str]:
    resolve, paths, read = re.findall(r"`git --no-lazy-fetch ([^`]+)`", WORK)
    assert WORK.count("rev-parse") == 1
    assert WORK.index(resolve) < WORK.index(paths) < WORK.index(read) < WORK.index("## Idle selection")
    return resolve, paths, read


def _run(root: Path, command: str, **values: str) -> str:
    for key, value in values.items():
        command = command.replace(f"<{key}>", value)
    return _git(root, "--no-lazy-fetch", *shlex.split(command))


def test_live_diagnosis_never_supplies_the_idle_list() -> None:
    skill = raw("skills/spec-next/SKILL.md")
    assert_rule(skill, "live checkout", "diagnosis only", "local base", "before listing candidates")
    assert_rule(skill, "shared-backlog", "devkit docs list proposal spec --all-namespaces -n 0", "formal overlays")
    assert_rule(skill, "--history", "returned attempts", "legacy rejected proposals")
    assert "devkit docs list proposal" not in WORK
    assert "devkit docs list milestone" not in WORK
    assert_rule(WORK, "base snapshot", "all namespaces and history")
    assert_rule(WORK, "namespace registrations", "[[tool.docs.namespaces]]", "snapshot's `.devkit/config.toml`")


def test_mixed_work_preserves_task_ownership() -> None:
    skill = raw("skills/spec-next/SKILL.md")
    assert_rule(skill, "state and milestone filters", "after joining", "unassigned requests")
    assert_rule(skill, "devkit workflow next --unit <dir>", "only for identified SDD Units")
    assert_rule(skill, "Adaptive", "`active` or `paused`", "original task evidence", "skip SDD stages")
    assert_rule(WORK, "exclude returned attempts", "rank their queued successors")
    assert_rule(WORK, "unit-ready", "neutral `queued`", "formal `draft`", "reconsideration condition")
    assert_rule(WORK, "neutral request", "leave the approach open", "formal draft", "recommend planning")


def test_missing_local_base_stops_selection(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q", "-b", "main")
    resolve, _, _ = _reads()
    with pytest.raises(subprocess.CalledProcessError):
        _run(tmp_path, resolve, base="missing")
    assert_rule(WORK, "resolution", "required read fails", "stop selection", "never fetch")


def test_idle_inputs_survive_local_edits_and_a_moving_base(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q", "-b", "main")
    resolve, paths, read = _reads()
    config = ".devkit/config.toml"
    draft = "docs/work/proposals/PROP-api/proposal.md"
    milestone = "docs/packages/api/work/roadmap/MS-release.md"
    archive = "docs/packages/api/_archive/work/roadmap/MS-prior.md"
    spec = "specs/2026-12/20261201-core/spec.md"
    pickup = "specs/2026-12/20261201-core/pickup.yaml"
    proof = "specs/2026-12/20261201-core/results/check.md"
    files = {
        config: '[[tool.docs.namespaces]]\nname = "api"\npath = "packages/api"',
        draft: (
            "---\nid: PROP-api\nnamespace: api\nstatus: draft\npriority: high\nsize: S\n"
            "milestone: MS-release\ndepends_on: [SPEC-core]\n---"
        ),
        milestone: "---\nid: MS-release\nstatus: planned\ndepends_on: [MS-prior]\n---",
        archive: "---\nid: MS-prior\nstatus: dropped\n---",
        spec: "---\nid: SPEC-core\ntitle: Core\napproach: adaptive-dev\nstatus: completed\n---",
        pickup: "outcome: Verified\nverification: results/check.md",
        proof: "Checks passed.",
    }
    for name, content in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    _git(tmp_path, "add", ".")
    _git(tmp_path, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    (tmp_path / draft).write_text(files[draft].replace("high", "low"))
    sha = _run(tmp_path, resolve, base="main")
    assert sha == _git(tmp_path, "rev-parse", "HEAD")
    (tmp_path / archive).unlink()
    (tmp_path / proof).unlink()
    (tmp_path / spec).write_text(files[spec].replace("completed", "in-progress"))
    _git(tmp_path, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qam", "move base")
    (tmp_path / config).write_text("")
    (tmp_path / draft).write_text(files[draft].replace("high", "critical"))
    assert sha != _git(tmp_path, "rev-parse", "main")
    names = _run(tmp_path, paths, sha=sha).splitlines()
    assert set(names) == files.keys()
    snapshot = {name: _run(tmp_path, read, sha=sha, path=name) for name in names}
    assert snapshot == files
