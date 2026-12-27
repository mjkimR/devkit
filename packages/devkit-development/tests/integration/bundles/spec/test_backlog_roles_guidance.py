"""Backlog roles, the advisory size estimate and the support-role snapshot as the bundle text states them
(``SPEC-backlog-subagent-roles``, ``SPEC-execution-size-xl-screening``)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw, text
from spec_support.proposals import TODAY

from devkit_spec.features.proposals import CreateProposalUseCase

DELEGATE = "skills/spec-delegate/SKILL.md"
BACKLOG = "skills/spec/references/backlog.md"
XL_BAND = "four or more dependent waves, including a single serial migration"
SIZE_PHRASES = ("decompose first", "decompose before planning", "decompose it before planning", "the-xl-size-gate")


def test_triage_is_delegated_above_five_open_items_on_a_native_host() -> None:
    hygiene = raw("playbooks/feedback-hygiene/SKILL.md")
    assert_rule(hygiene, "more than 5 items", "`triage` role natively", "delegate", "`spec-delegate`")
    assert_rule(hygiene, "`triage`", "clean checkout", "`git status --porcelain` empty")
    assert_rule(hygiene, "`triage`", "otherwise run this step inline", "dirty checkout", "clean task worktree")
    assert_rule(hygiene, "commit", "body names the `triage` role", "when one was used")


@pytest.mark.contract("CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning")
def test_the_decomposer_runs_from_backlog_only_and_the_host_verifies_and_applies() -> None:
    backlog = raw(BACKLOG)
    for rule in (
        (
            "`decomposer`",
            "only from backlog",
            "never on your own initiative",
            "`needs_decompose` draft",
            "planning return is merged",
            "user's request to split",
            "screen found separate goals",
        ),
        ("`triage`", "`decomposer`", "read-only", "no envelope", "applies only what the user decides"),
        ("before", "checkout is clean", "`git status --porcelain` empty"),
        ("after", "`git status --porcelain` is still empty", "`spec-delegate` step 4"),
        ("before applying a split", "`git diff <head> -- docs/work/proposals/prop-<slug>` is empty"),
        ("every existing id", "resolves with `devkit docs resolve`"),
        ("proposed child or milestone slug", "must not resolve"),
        ("never assign the parent's open feedback to a child",),
        ("backlog commit body", "names the role used"),
    ):
        assert_rule(backlog, *rule)
    assert_rule(raw("skills/spec-next/references/next-work.md"), "`needs_decompose` drafts", "`decomposer`")


def test_the_backlog_commit_rule_stays_in_requests_and_decomposition() -> None:
    backlog = raw(BACKLOG)
    requests = backlog.split("## Requests and decomposition", 1)[1].split("\n## ", 1)[0]
    assert_rule(requests, "commit backlog edits", "current checkout")


def test_spec_delegate_names_both_roles_and_their_payload() -> None:
    delegate = raw(DELEGATE)
    assert_rule(delegate, "support role", "`ux-reviewer`", "`triage`", "`decomposer`")
    assert_rule(delegate, "backlog role", "`triage`", "`decomposer`", "returns a message", "no envelope")
    payload = raw("skills/spec-delegate/references/payload.md")
    assert "| `triage` |" in payload and "| `decomposer` |" in payload


def _snapshot_command() -> str:
    block = re.search(r"```bash\n(.*?)```", raw(DELEGATE), re.S)
    assert block is not None
    return block.group(1)


def _sh(root: Path, command: str) -> str:
    return subprocess.run(
        ["sh", "-c", command], cwd=root, capture_output=True, text=True, check=True
    ).stdout.strip()  # fmt: skip


def test_the_support_role_snapshot_sees_a_write_to_an_already_modified_file(tmp_path: Path) -> None:
    # FB-support-role-diff-check-on-dirty-tree: the status code of a dirty path does not change on a second write.
    root = tmp_path
    for command in ("git init -q", "git config user.email t@t", "git config user.name t"):
        _sh(root, command)
    (root / ".gitignore").write_text("probe/\n")
    (root / "f").write_text("a\n")
    _sh(root, "git add -A && git commit -q -m base")
    (root / "f").write_text("a\nb\n")
    (root / "new.txt").write_text("u\n")
    status, index = _sh(root, "git status --short"), _sh(root, "git ls-files -s")
    before = _sh(root, _snapshot_command())
    assert _sh(root, "git status --short") == status and _sh(root, "git ls-files -s") == index
    assert _sh(root, _snapshot_command()) == before  # stable while nothing changes
    with (root / "f").open("a") as handle:
        handle.write("c\n")
    with (root / "new.txt").open("a") as handle:
        handle.write("v\n")
    (root / "probe").mkdir()
    (root / "probe/test_x.py").write_text("x\n")  # an ignored probe path is not a write
    assert _sh(root, "git status --short") == status  # the old check passes
    after = _sh(root, _snapshot_command())
    assert after != before
    assert _sh(root, f"git diff --name-only {before} {after}").splitlines() == ["f", "new.txt"]
    assert _sh(root, "git ls-files -s") == index


def test_the_snapshot_replaces_the_status_comparison() -> None:
    delegate = text(DELEGATE)
    assert "leaves `git status --short` unchanged" not in delegate
    assert_rule(raw(DELEGATE), "`git diff --name-only <before> <after>`", "snapshots", "before and after the run")


@pytest.mark.contract("CAP-DLV-proposal-planning#advisory-execution-estimate")
def test_no_guidance_routes_or_refuses_by_size(tmp_path: Path) -> None:
    (tmp_path / ".devkit").mkdir()
    scaffolded = (tmp_path / CreateProposalUseCase().execute(tmp_path, "x", today=TODAY).path).read_text(
        encoding="utf-8"
    )
    sources = {
        name: raw(name)
        for name in (
            "workflows/sdd-proposal.md",
            BACKLOG,
            "skills/spec/references/planning.md",
            "skills/spec/references/proposals-catalog.md",
            "skills/spec/SKILL.md",
            "skills/spec-next/references/next-work.md",
            "skills/spec-delegate/references/payload.md",
            "templates/proposal.md",
            "subagents/decomposer.md",
        )
    }
    for name, document in {**sources, "scaffolded proposal.md": scaffolded}.items():
        for phrase in SIZE_PHRASES:
            assert phrase not in document.lower(), (name, phrase)
    assert "exit: [anchor-exists]\n" in sources["workflows/sdd-proposal.md"]
    assert "frontmatter(proposal.md size" not in sources["workflows/sdd-proposal.md"]
    assert_rule(sources["workflows/sdd-proposal.md"], "planning starts", "at any `size`", "advisory estimate")


def test_spec_next_eligibility_reads_no_size_but_keeps_its_order() -> None:
    work = raw("skills/spec-next/references/next-work.md")
    assert_rule(work, "snapshot frontmatter", "membership", "ordering fields", "both kinds of `depends_on`")
    assert_rule(
        work,
        "complete milestone set",
        "`docs/packages/<name>/`",
        "`_archive/work/roadmap/`",
        "before filtering history",
    )
    assert_rule(work, "eligible", "no true `needs_decompose`", "at any `size`")
    assert "`size` absent or" not in work
    assert_rule(work, "priority critical/high/medium/low", "size s/m/l/xl (default m)")
    assert_rule(work, "mixed task kinds", "verified, shipped and rolled back separately",
                "backlog.md#size-estimates-and-the-split-screen", "once before planning",
                "never recommend a split for its `size` alone")  # fmt: skip
    assert "predates the bundle/wave bands" not in work and "estimated `XL`" not in work


def test_a_planning_return_is_triggered_by_a_split_never_by_a_size() -> None:
    planning = raw("skills/spec/references/planning.md")
    assert_rule(planning, "must be split", "`needs_decompose: true`", "return it", "`status: draft`",
                "a `size` value never triggers a return")  # fmt: skip
    assert "`size` other than absent" not in planning
    assert_rule(planning, "existing `needs_decompose` checks still apply")


@pytest.mark.contract("CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning")
def test_backlog_screens_by_goals_and_reclassifies_at_any_size() -> None:
    backlog = raw(BACKLOG)
    assert_rule(backlog, "`size` is an optional advisory estimate", "counted in dependent waves", "beyond `s`, leaf count",
                "the orchestrator chooses the leaf count", "no stage reads it", "may revise it")  # fmt: skip
    for band in ("| `S` | One wave with one leaf. |", "| `M` | One wave (the scaffolded default). |",
                 "| `L` | Two or three dependent waves. |"):  # fmt: skip
        assert band in raw(BACKLOG)
    assert_rule(backlog, XL_BAND)
    assert "independent implementation bundles" not in backlog and "independent bundles" not in backlog
    assert_rule(backlog, "`size` decides no split and no eligibility")
    assert_rule(backlog, "before planning, a direct acceptance or a session reclassification", "mixed task kinds",
                "verified, shipped and rolled back separately", "no `size` label, `xl` included, triggers a split",
                "propose a split to the user")  # fmt: skip
    for removed in ("still carries an `XL` label", "revise the label", "bundle/wave bands"):
        assert removed not in backlog, removed
    assert_rule(backlog, "no `needs_decompose`, `supersedes` or depth escalation", "the `size` never prevents it")
    assert "`size: XL`" not in backlog


@pytest.mark.contract("CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning")
def test_backlog_claims_cite_their_source() -> None:
    assert_rule(raw(BACKLOG), "milestone exit item", "decomposer child", "count or a claim about existing code",
                "cite its source", "`path:line` or the count method", "mark it unverified",
                "parent's evidence pointer", "first-turn recheck remains the verification")  # fmt: skip


def test_the_size_bands_reach_the_template_catalog_and_scaffold(tmp_path: Path) -> None:
    template = raw("templates/proposal.md")
    assert "advisory estimate, gates nothing" in template
    bands = template.lower().replace("\n#    ", " ")
    for band in ("s: one wave with one leaf.", "m: one wave.", "l: two or three dependent waves.", XL_BAND):
        assert band in bands
    assert "independent bundles" not in bands and "one bundle" not in bands
    assert_rule(raw("skills/spec/references/proposals-catalog.md"), "`size`", "advisory estimate", "gates nothing",
                "backlog.md#size-estimates-and-the-split-screen")  # fmt: skip
    skill = raw("skills/spec/SKILL.md")
    assert_rule(skill, "`devkit spec proposal new <slug>", "state `planning_effort` at intake")
    assert "estimate `size`" not in skill
    assert_rule(
        raw("skills/spec-delegate/references/payload.md"), "| `decomposer` |", "a screen that found separate goals"
    )
    (tmp_path / ".devkit").mkdir()
    scaffolded = (tmp_path / CreateProposalUseCase().execute(tmp_path, "x", today=TODAY).path).read_text(
        encoding="utf-8"
    )
    assert "advisory estimate, gates nothing: S | M | L | XL (dependent waves)" in scaffolded
    for document in (template, text("skills/spec/references/proposals-catalog.md"), scaffolded, text(BACKLOG)):
        assert "major overhaul" not in document


def test_the_backlog_reference_renders_the_screen() -> None:
    assert "## Size estimates and the split screen" in raw(BACKLOG)
    assert "## The XL size gate" not in raw(BACKLOG)
    assert "## Backlog roles" in raw(BACKLOG)


def test_reclassification_preserves_planning_work_unless_discard_is_requested() -> None:
    backlog = raw("skills/spec/references/backlog.md")
    assert_rule(backlog, "user also requests discarding planning work", "draft with Planning work")
    rejection = raw("skills/spec/references/proposal-rejection.md")
    section = rejection[rejection.index("## Session reclassification of a draft with Planning work") :]
    assert_rule(section, "on the base and on the branch", "still `draft`", "no `padr-*.md`", "normal route")
    assert_rule(section, "one confirmation", "the deletion and the branch")
    assert_rule(section, "open feedback that exists only on the branch")
    assert_rule(section, "compare its tip", "if it moved, stop and ask again")
    order = ("one confirmation", "deletion commit", "compare its tip", "Discard the branch")
    positions = [section.index(step) for step in order]
    assert positions == sorted(positions)
    retirement = raw("skills/spec/references/feedback-retirement.md")
    assert_rule(
        retirement, "draft with Planning work", "done as a session", "from both the base and its planning branch"
    )
