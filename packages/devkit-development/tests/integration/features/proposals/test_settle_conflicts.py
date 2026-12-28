"""``devkit spec proposal settle-conflicts`` on real Git merges (``SPEC-handoff-conflict-resolution``).

Each fixture is a repository where ``dev`` (the task branch, ``HEAD``) merges ``main`` (the base branch,
``MERGE_HEAD``) and stops on conflicts, shaped after the replayed milestone merges: modify/delete each way, an ID
rewrite against a real edit, crossing rewrites on an ADR line, and the conflicts that must stay with the Host.
"""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli

from devkit_spec.features.proposals import SettleConflictsUseCase
from devkit_spec.features.proposals.models.conflicts import MergeNotInProgressError, SettledPath, UnsettledPath

Files = dict[str, str | bytes | None]


def git(root: Path, *args: str, check: bool = True) -> str:
    completed = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)
    if check and completed.returncode != 0:
        raise AssertionError(completed.stderr.decode())
    return completed.stdout.decode().strip()


def _apply(root: Path, files: Files) -> None:
    for path, content in files.items():
        target = root / path
        if content is None:
            target.unlink()
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            target.write_bytes(content)
        else:
            target.write_text(content, encoding="utf-8")


Merge = Callable[[Files, Files, Files], Path]


@pytest.fixture
def merge(tmp_path: Path) -> Merge:
    """Commit ``ancestor`` on ``main``, ``task`` on ``dev`` and ``base`` on ``main``, then merge ``main`` into ``dev``."""

    def build(ancestor: Files, task: Files, base: Files) -> Path:
        root = tmp_path / "repo"
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        git(root, "config", "user.email", "test@example.invalid")
        git(root, "config", "user.name", "Test")
        git(root, "config", "merge.conflictStyle", "merge")
        _apply(root, {".devkit/.keep": "", **ancestor})
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "ancestor")
        git(root, "checkout", "-q", "-b", "dev")
        _apply(root, task)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "task")
        git(root, "checkout", "-q", "main")
        _apply(root, base)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "base")
        git(root, "checkout", "-q", "dev")
        git(root, "merge", "-q", "--no-edit", "main", check=False)
        assert git(root, "ls-files", "-u"), "the fixture must stop on conflicts"
        return root

    return build


def spec(slug: str, status: str = "planned") -> str:
    return f"---\nid: SPEC-{slug}\ntitle: {slug}\nstatus: {status}\n---\n\n# [SPEC-{slug}] {slug}\n"


def proposal(slug: str, cites: str, body: str = "") -> str:
    return (
        f"---\nid: PROP-{slug}\ntitle: {slug}\nstatus: draft\ndepends_on:\n  - {cites}\n---\n\n"
        f"# [PROP-{slug}] {slug}\n\nBuilds on [{cites}].\n{body}"
    )


A = "docs/work/proposals/PROP-a/proposal.md"
B = "docs/work/proposals/PROP-b/proposal.md"
C = "docs/work/proposals/PROP-c/proposal.md"
SPEC_A = "specs/2026-12/20261204-a/spec.md"
SPEC_B = "specs/2026-12/20261204-b/spec.md"


def _index_blob(root: Path, path: str) -> str:
    return git(root, "ls-files", "-s", "--", path).split()[1]


def _run(root: Path, *args: str):
    return CliRunner().invoke(cli, ["spec", "proposal", "settle-conflicts", "-w", str(root), *args])


@pytest.mark.contract("CAP-DLV-proposal-handoff#id-only-conflicts")
@pytest.mark.contract("CAP-DLV-proposal-handoff#settled-result")
@pytest.mark.contract("CAP-DLV-proposal-handoff#settlement-report")
def test_modify_delete_yields_to_the_deletion_both_ways(merge: Merge) -> None:
    # The task handed off PROP-a (deleted it, rewrote PROP-b's citation); the base handed off PROP-b likewise.
    root = merge(
        {A: proposal("a", "PROP-b"), B: proposal("b", "PROP-a")},
        {
            A: None,
            SPEC_A: spec("a"),
            B: proposal("b", "PROP-a").replace("PROP-a", "SPEC-a").replace("SPEC-b", "PROP-b"),
        },
        {
            B: None,
            SPEC_B: spec("b"),
            A: proposal("a", "PROP-b").replace("PROP-b", "SPEC-b").replace("SPEC-a", "PROP-a"),
        },
    )
    head = git(root, "rev-parse", "HEAD")
    assert "id: PROP-b" in (root / B).read_text()  # the working tree still declares the handed-off ID
    result = _run(root)
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        f"[SETTLED: {A} kept=task result=deleted]",
        f"[SETTLED: {B} kept=base result=deleted]",
        "[CONFLICTS: settled=2 unsettled=0]",
        "[NEXT_CMD: uv run devkit rules fix]",
    ]
    assert not (root / A).exists() and not (root / B).exists()
    assert git(root, "ls-files", "-u") == ""
    assert git(root, "ls-files", "--", A, B) == ""
    assert git(root, "rev-parse", "HEAD") == head
    assert git(root, "rev-parse", "-q", "--verify", "MERGE_HEAD")


@pytest.mark.contract("CAP-DLV-proposal-handoff#id-only-conflicts")
@pytest.mark.contract("CAP-DLV-proposal-handoff#settled-result")
def test_an_id_rewrite_yields_to_a_real_edit_either_way(merge: Merge) -> None:
    d = "docs/work/proposals/PROP-d/proposal.md"
    ancestor = {C: proposal("c", "PROP-a"), d: proposal("d", "PROP-b")}
    root = merge(
        dict(ancestor),
        # task: hands off a (ID-only on c), edits d for real
        {
            SPEC_A: spec("a"),
            C: ancestor[C].replace("[PROP-a]", "`SPEC-a`").replace("  - PROP-a", "  - SPEC-a"),
            d: ancestor[d].replace("Builds on [PROP-b].", "Builds on [PROP-b] and now on the parser."),
        },
        # base: edits c for real, hands off b (ID-only on d)
        {
            SPEC_B: spec("b"),
            C: ancestor[C].replace("Builds on [PROP-a].", "Builds on [PROP-a], then ships."),
            d: ancestor[d].replace("[PROP-b]", "`SPEC-b`").replace("  - PROP-b", "  - SPEC-b"),
        },
    )
    settled = SettleConflictsUseCase().execute(root)
    assert settled.settled == [SettledPath(C, "base", "content"), SettledPath(d, "task", "content")]
    assert settled.unsettled == [] and not settled.remaining
    assert _index_blob(root, C) == git(root, "rev-parse", f"MERGE_HEAD:{C}")
    assert _index_blob(root, d) == git(root, "rev-parse", f"HEAD:{d}")
    assert (root / C).read_bytes() == git(root, "show", f"MERGE_HEAD:{C}").encode() + b"\n"
    assert "then ships" in (root / C).read_text() and "the parser" in (root / d).read_text()


@pytest.mark.contract("CAP-DLV-proposal-handoff#settled-result")
def test_crossing_rewrites_on_an_adr_line_keep_the_base_side(merge: Merge) -> None:
    adr = "docs/direction/decisions/2026-12/20261203-evidence.md"
    text = "---\nid: ADR-evidence\ntitle: Evidence\nstatus: accepted\n---\n\n# [ADR-evidence] Evidence\n\nSee `PROP-a` and `PROP-b`.\n"
    root = merge(
        {adr: text},
        {SPEC_A: spec("a"), adr: text.replace("`PROP-a`", "`SPEC-a`")},
        {SPEC_B: spec("b"), adr: text.replace("`PROP-b`", "`SPEC-b`")},
    )
    result = _run(root)
    assert result.exit_code == 0, result.output
    assert f"[SETTLED: {adr} kept=base result=content]" in result.stdout
    assert "`PROP-a` and `SPEC-b`" in (root / adr).read_text()


@pytest.mark.contract("CAP-DLV-proposal-handoff#id-only-conflicts")
@pytest.mark.contract("CAP-DLV-proposal-handoff#settlement-report")
def test_other_conflicts_stay_unmerged_with_their_reason(merge: Merge) -> None:
    cap = "docs/behavior/capabilities/x/CAP-X-x.md"
    padr = "docs/work/proposals/PROP-p/proposal.md"
    undeclared = "docs/work/proposals/PROP-u/proposal.md"
    broken = "docs/behavior/usecases/broken.md"
    latin = "docs/behavior/usecases/latin.md"
    added = "docs/added.md"
    text_file = "docs/notes.txt"
    outside = "packages/pkg/README.md"
    completed = "specs/2026-01/20260101-old/notes.md"
    feedback = "specs/2026-01/20260101-old/feedback/FB-x.md"
    old_spec = "specs/2026-01/20260101-old/spec.md"
    ancestor: Files = {
        cap: "---\nid: CAP-X-x\n---\n\nOne line.\n",
        padr: "---\nid: PROP-p\n---\n\nUses `PADR-x`.\n",
        undeclared: "---\nid: PROP-u\n---\n\nAfter [PROP-c].\n",
        broken: "---\nid: [\n---\n\nText.\n",
        latin: b"caf\xe9 [PROP-a]\n",
        text_file: "a\n",
        outside: "See `PROP-a`.\n",
        old_spec: spec("old", "completed"),
        completed: "See `PROP-a`.\n",
        feedback: "See `PROP-a`.\n",
    }
    root = merge(
        ancestor,
        {
            SPEC_A: spec("a"),
            cap: "---\nid: CAP-X-x\n---\n\nTask line.\n",
            padr: "---\nid: PROP-p\n---\n\nUses `ADR-x`.\n",
            undeclared: "---\nid: PROP-u\n---\n\nAfter `SPEC-c`.\n",
            broken: "---\nid: [\n---\n\nTask text.\n",
            latin: b"caf\xe9 `SPEC-a`\n",
            added: "Task.\n",
            text_file: "task\n",
            outside: "See `SPEC-a`.\n",
            completed: "See `SPEC-a`.\n",
            feedback: "See `SPEC-a`.\n",
        },
        {
            cap: "---\nid: CAP-X-x\n---\n\nBase line.\n",
            padr: "---\nid: PROP-p\n---\n\nUses `PADR-x` twice.\n",
            undeclared: "---\nid: PROP-u\n---\n\nAfter [PROP-c], later.\n",
            broken: "---\nid: [\n---\n\nBase text.\n",
            latin: b"caf\xe9 [PROP-a] base\n",
            added: "Base.\n",
            text_file: "base\n",
            outside: "See `PROP-a` here.\n",
            completed: "See `PROP-a` here.\n",
            feedback: "See `PROP-a` here.\n",
        },
    )
    before = {path: (root / path).read_bytes() for path in (cap, padr, undeclared, broken, latin, added, text_file)}
    stages = git(root, "ls-files", "-u")
    result = _run(root)
    assert result.exit_code == 1, result.output
    lines = result.stdout.splitlines()
    assert lines == [
        f"[SETTLED: {feedback} kept=base result=content]",
        f"[UNSETTLED: {added} reason=no-base]",
        f"[UNSETTLED: {cap} reason=content]",
        f"[UNSETTLED: {broken} reason=unreadable]",
        f"[UNSETTLED: {latin} reason=unreadable]",
        f"[UNSETTLED: {text_file} reason=not-markdown]",
        f"[UNSETTLED: {padr} reason=content]",
        f"[UNSETTLED: {undeclared} reason=content]",
        f"[UNSETTLED: {outside} reason=outside-scan]",
        f"[UNSETTLED: {completed} reason=outside-scan]",
        "[CONFLICTS: settled=1 unsettled=9]",
    ]
    assert "SPEC_CONFLICTS_REMAIN" in result.stderr
    assert "NEXT_CMD" not in result.stdout
    for path, data in before.items():
        assert (root / path).read_bytes() == data
    remaining = git(root, "ls-files", "-u")
    assert remaining == "\n".join(line for line in stages.splitlines() if feedback not in line)


@pytest.mark.parametrize("returned_side", ["task", "base"])
def test_returned_on_either_commit_protects_notes_but_not_feedback(merge: Merge, returned_side: str) -> None:
    bundle = "specs/2026-01/20260101-old"
    anchor = f"{bundle}/spec.md"
    notes = f"{bundle}/notes.md"
    feedback = f"{bundle}/feedback/FB-open.md"
    config = ".devkit/config.toml"
    active = "---\nid: SPEC-old\ntitle: Old\napproach: adaptive-dev\nstatus: active\nnamespace: pkg\n---\n"
    original = "See `PROP-a`.\n"
    rewrite = "See `SPEC-a`.\n"
    edit = "See `PROP-a` for details.\n"
    task: Files = {SPEC_A: spec("a"), notes: rewrite, feedback: rewrite}
    base: Files = {notes: edit, feedback: edit}
    returned = task if returned_side == "task" else base
    returned[anchor] = active.replace("active", "returned")
    returned[config] = '[[tool.docs.namespaces]]\nname = "pkg"\npath = "src/pkg"\n'
    root = merge({anchor: active, notes: original, feedback: original}, task, base)
    # The merge checkout cannot override either committed side.
    (root / anchor).write_text(active)
    (root / config).write_text("")
    (root / bundle / "plan.md").write_text("Uncommitted conflicting artifact")
    before = (root / notes).read_bytes(), git(root, "ls-files", "-u", "--", notes)
    result = SettleConflictsUseCase().execute(root)
    assert result.settled == [SettledPath(feedback, "base", "content")]
    assert result.unsettled == [UnsettledPath(notes, "outside-scan")]
    assert (root / feedback).read_text() == edit
    assert ((root / notes).read_bytes(), git(root, "ls-files", "-u", "--", notes)) == before


def test_a_conflicting_marker_cannot_hide_a_live_path(merge: Merge) -> None:
    bundle = "specs/2026-01/20260101-old"
    notes = f"{bundle}/notes.md"
    root = merge(
        {
            f"{bundle}/spec.md": "---\nid: SPEC-old\ntitle: Old\napproach: adaptive-dev\nstatus: returned\n---\n",
            f"{bundle}/envelopes/one.yaml": "invalid: true\n",
            notes: "See `PROP-a`.\n",
        },
        {SPEC_A: spec("a"), notes: "See `SPEC-a`.\n"},
        {notes: "See `PROP-a` for details.\n"},
    )
    (root / bundle / "envelopes/one.yaml").unlink()
    assert SettleConflictsUseCase().execute(root).settled == [SettledPath(notes, "base", "content")]


def test_adaptive_attempt_is_not_evidence_of_a_formal_id_rewrite(merge: Merge) -> None:
    notes = "docs/notes.md"
    root = merge(
        {notes: "See `PROP-a`.\n"},
        {
            SPEC_A: "---\nid: SPEC-a\ntitle: Attempt\napproach: adaptive-dev\nstatus: returned\n---\n",
            notes: "See `SPEC-a`.\n",
        },
        {notes: "See `PROP-a` for details.\n"},
    )
    assert SettleConflictsUseCase().execute(root).unsettled == [UnsettledPath(notes, "content")]


@pytest.mark.contract("CAP-DLV-proposal-handoff#settlement-report")
def test_json_output(merge: Merge) -> None:
    cap = "docs/behavior/capabilities/x/CAP-X-x.md"
    adr = "docs/direction/decisions/2026-12/20261203-e.md"
    text = "---\nid: ADR-e\n---\n\nSee [PROP-a].\n"
    root = merge(
        {cap: "One.\n", adr: text},
        {SPEC_A: spec("a"), cap: "Task.\n", adr: text.replace("[PROP-a]", "`SPEC-a`")},
        {cap: "Base.\n", adr: text.replace(".\n", ", base.\n")},
    )
    result = _run(root, "--format", "json")
    assert result.exit_code == 1, result.output
    document = json.loads(result.stdout)
    assert document["settled"] == [{"path": adr, "kept": "base", "result": "content"}]
    assert document["unsettled"] == [{"path": cap, "reason": "content"}]
    assert document["next_command"] is None
    assert [notice["code"] for notice in document["notices"]] == ["SPEC_CONFLICTS_REMAIN"]


def test_a_rename_is_left_as_a_conflict_type(merge: Merge) -> None:
    old, new = "docs/work/proposals/PROP-r/proposal.md", "docs/work/proposals/PROP-r/renamed.md"
    text = proposal("r", "PROP-a", "".join(f"Line {n} of a long enough body.\n" for n in range(20)))
    root = merge(
        {old: text},
        {SPEC_A: spec("a"), old: None, new: text.replace("[PROP-a]", "`SPEC-a`")},
        {old: text.replace("Builds on [PROP-a].", "Builds on [PROP-a], base.")},
    )
    settled = SettleConflictsUseCase().execute(root)
    assert settled.settled == []
    # Git's rename detection carries the conflict to the new name; the command leaves it there for the Host.
    assert settled.unsettled == [UnsettledPath(path=new, reason="conflict-type")]
    assert settled.remaining is True


@pytest.mark.contract("CAP-DLV-proposal-handoff#settlement-report")
def test_refuses_outside_a_merge(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.email", "test@example.invalid")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / ".devkit").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/a.md").write_text("A\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "init")
    (tmp_path / "docs/a.md").write_text("changed\n")
    with pytest.raises(MergeNotInProgressError):
        SettleConflictsUseCase().execute(tmp_path)
    result = _run(tmp_path)
    assert result.exit_code == 2
    assert "SPEC_MERGE_NOT_IN_PROGRESS" in result.stderr
    assert (tmp_path / "docs/a.md").read_text() == "changed\n"
    assert git(tmp_path, "status", "--porcelain") == "M docs/a.md"


def test_no_conflicts_left_reports_nothing_and_points_to_rules_fix(merge: Merge) -> None:
    root = merge(
        {A: proposal("a", "PROP-b")},
        {A: None},
        {SPEC_B: spec("b"), A: proposal("a", "PROP-b").replace("PROP-b", "SPEC-b")},
    )
    first = SettleConflictsUseCase().execute(root)
    assert first.settled == [SettledPath(A, "task", "deleted")]
    again = SettleConflictsUseCase().execute(root)
    assert again.settled == [] and again.unsettled == [] and again.next_command == "uv run devkit rules fix"
    assert UnsettledPath("x", "content").to_dict() == {"path": "x", "reason": "content"}


def test_a_path_name_that_is_not_utf8_stays_unmerged_and_the_rest_settles(merge: Merge) -> None:
    root = merge(
        {A: proposal("a", "PROP-b")},
        {A: None},
        {SPEC_B: spec("b"), A: proposal("a", "PROP-b").replace("PROP-b", "SPEC-b")},
    )
    blob = git(root, "rev-parse", f"MERGE_HEAD:{A}")
    name = b"docs/caf\xe9.md"
    entries = b"".join(b"100644 %s %d\t%s\0" % (blob.encode(), stage, name) for stage in (1, 2, 3))
    subprocess.run(["git", "-C", str(root), "update-index", "-z", "--index-info"], input=entries, check=True)
    result = _run(root)
    assert result.exit_code == 1, result.output
    assert result.stdout.splitlines()[:2] == [
        f"[SETTLED: {A} kept=task result=deleted]",
        '[UNSETTLED: "docs/caf\\\\xe9.md" reason=unreadable]',  # field_value quotes the escaped name
    ]
