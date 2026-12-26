"""Lens fan-out guidance: one review, reconcile or challenge pass may run as concurrent read-only lens leaves.

``skills/spec/references/lens-fan-out.md`` owns the procedure at every effort; ``spec-delegate`` owns the
batch snapshot and the lens brief; the role contracts accept a lens (``SPEC-parallel-review-fanout``).
"""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw

LOOP = "skills/spec/references/review-loop.md"
LENS = "skills/spec/references/lens-fan-out.md"
FANOUT = "CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass"
BATCH = "CAP-DLV-delivery-roles#read-only-lens-batch"


def _lens_section() -> str:
    lens = raw(LENS)
    assert lens.startswith("# Lens fan-out")
    return lens


# AC-03
@pytest.mark.contract(FANOUT)
def test_the_lens_section_applies_at_every_effort_and_leaves_the_split_to_the_orchestrator() -> None:
    assert_rule(raw(LOOP), "[lens fan-out](lens-fan-out.md)", "every effort")
    lens = _lens_section()
    assert_rule(lens, "every effort", "`code-reviewer`", "`reconcile-reviewer`", "`challenger`", "same role")
    assert_rule(lens, "own judgment", "no size or scope threshold", "one whole-scope reviewer is always a valid pass")
    assert_rule(lens, "procedure items it owns", "together own every item")


@pytest.mark.contract(FANOUT)
def test_only_the_coordinator_loads_the_review_pattern_for_a_split() -> None:
    assert_rule(
        _lens_section(),
        "If you split the pass",
        ".devkit/managed/essential/orchestration/review-lenses.md",
        "directly as the coordinator",
        "This procedure takes precedence",
        "without the pattern document",
    )


# AC-03
@pytest.mark.parametrize(
    ("role", "tokens"),
    [
        (
            "`code-reviewer`",
            (
                "Steps 1-2",
                "plan commitments",
                "several waves may slice `contract` by area",
                "Step 3",
                "`drift`: Step 4",
                "Step 4 unless `drift` runs",
            ),
        ),
        ("`reconcile-reviewer`", ("`contracts`", "`formal`", "every target or waiver in `reconcile.md`")),
        (
            "`challenger`",
            (
                "items 3-5",
                "items 1, 2, 6 and 7",
                "`Replaces` draft",
                "proportionality in both directions",
                "reversibility",
                "fit with the stated purpose",
            ),
        ),
    ],
)
def test_the_recommended_lens_sets_cover_each_role_procedure(role: str, tokens: tuple[str, ...]) -> None:
    assert_rule(_lens_section(), f"| {role} |", *tokens)


# AC-04
@pytest.mark.contract(FANOUT)
def test_merging_keeps_severity_provenance_and_markers() -> None:
    lens = _lens_section()
    assert_rule(lens, "same violated contract, trigger and failure condition", "highest severity", "`(lens: <name>)`")
    assert_rule(lens, "distinct failure conditions", "separate findings", "one location", "cancels no finding")
    assert_rule(lens, "conflicting evidence", "contested-P1")
    assert_rule(lens, "`recurs:` at the start of `issue`", "`Decision needed:` at the start of `suggested_action`")
    assert_rule(lens, "any of its evidence paths", "round's diff")
    assert_rule(lens, "one `review`, `reconcile-check` or `challenger` envelope", "`assumptions`", "without findings")


# AC-05
@pytest.mark.contract(FANOUT)
def test_a_split_is_one_pass_and_one_round() -> None:
    lens = _lens_section()
    assert_rule(lens, "one pass and one round", "`round <N>;`", "cap", "recurrence", "recovery")
    assert_rule(lens, "at `high`", "fresh lens leaves together", "every fix of the batch", "what it affects")
    assert_rule(lens, "`reverify --from`", "whole-reflection `reconcile-check`")


# AC-06
@pytest.mark.contract(FANOUT)
def test_an_incomplete_fan_out_is_never_a_pass() -> None:
    lens = _lens_section()
    assert_rule(lens, "spec-delegate", "steps 2-4")
    assert_rule(lens, "before merging", "valid batch comparison", "`completed`", "every lens", "`diff_scope`")
    assert_rule(lens, "`needs_input`", "missing input", "hold the pass", "zero findings")
    assert_rule(lens, "no subset", "before choosing a retry")


@pytest.mark.contract(FANOUT, BATCH)
def test_only_a_valid_batch_allows_a_missing_lens_retry() -> None:
    lens = _lens_section()
    assert_rule(
        lens,
        "termination cannot be confirmed",
        "`diff_scope`",
        "snapshot",
        "discard the whole batch",
        "confirmed termination",
        "restarting the whole pass",
    )
    assert_rule(
        lens,
        "times out",
        "otherwise valid batch",
        "only the missing lens",
        "identical verified input",
        "original starting snapshot",
        "after the retry",
        "discard the whole batch",
    )
    assert_rule(
        lens, "newly pinned range", "one whole-scope reviewer", "sequentially", "independent review is required"
    )


@pytest.mark.contract(FANOUT)
def test_contract_lens_owns_scope_extensions_and_edge_owns_checks() -> None:
    row = next(line for line in _lens_section().splitlines() if line.startswith("| `code-reviewer` |"))
    contract, edge = row.split("`edge`:")
    assert_rule(contract, "`contract`", "Steps 1-2", "scope extensions")
    assert_rule(edge, "Step 3", "missing or stale checks")
    assert "scope extensions" not in edge


@pytest.mark.contract("CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts")
def test_only_dev_integration_requires_a_final_change_report() -> None:
    completion = raw("skills/spec/SKILL.md").split("## Completion", 1)[1]
    assert_rule(completion, "`session`", "chat or the PR body", "skip Unit records and steps")
    assert_rule(completion, "3. For `dev-integration`", "final change report", "`spec-integrate`")
    assert completion.lower().count("final change report") == 1
    assert_rule(completion, "Development or a session", "code review", "commit", "integration outcomes", "authority")


# AC-07
@pytest.mark.contract(BATCH)
def test_one_snapshot_pair_brackets_a_lens_batch() -> None:
    delegate = raw("skills/spec-delegate/SKILL.md")
    assert_rule(delegate, "lens leaves", "once before the first dispatch", "write nothing", "termination is confirmed")
    assert_rule(delegate, "lens batch", "unchanged HEAD", "empty comparison", "fails the whole batch")
    assert_rule(delegate, "cannot be confirmed fails the batch")
    assert_rule(delegate, "rerun of a missing lens", "own snapshot pair", "equal the batch's first")


# AC-08
@pytest.mark.contract(FANOUT, BATCH)
def test_lens_briefs_carry_identical_inputs_and_a_lens_probe_path() -> None:
    payload = raw("skills/spec-delegate/references/payload.md")
    assert_rule(
        payload,
        "same role, stage, `activity-effort`, `diff_scope` base and head",
        "shared contracts",
        "earlier-round evidence and check results",
        "lens name",
        "procedure items it owns",
    )
    assert_rule(payload, "missing or stale checks before dispatch")
    assert_rule(payload, "whole `diff_scope` range", "outside its lens")
    assert_rule(payload, "`code-reviewer` lens", "round's probe path", "<probe path>/review-NN/", "no sibling")
    assert_rule(payload, "| `code-reviewer` |", "lens leaf", "lens's subdirectory")
    assert_rule(payload, "lens rerun", "fresh subdirectory", "never the failed attempt's")


# AC-09
@pytest.mark.parametrize(
    ("role", "owns"),
    [("code-reviewer", "`spec-review` Steps"), ("reconcile-reviewer", "procedure findings"), ("challenger", "items")],
)
def test_reviewer_contracts_accept_a_lens_without_narrowing_evidence(role: str, owns: str) -> None:
    body = raw(f"roles/{role}.md")
    assert_rule(body, "payload names a lens", owns, "follow evidence across", "outside your lens")


# AC-09
@pytest.mark.contract(BATCH)
def test_a_code_review_lens_keeps_its_probes_to_itself() -> None:
    body = raw("roles/code-reviewer.md")
    assert_rule(
        body,
        "payload names a lens",
        "lens's subdirectory",
        "never read a sibling lens's or an earlier attempt's probes",
    )


# AC-10
@pytest.mark.parametrize("worker", ["development-worker", "planning-worker"])
def test_worker_contracts_keep_lens_leaves_as_siblings(worker: str) -> None:
    body = raw(f"subagents/{worker}.md")
    assert_rule(body, "lens leaves", "lens-fan-out.md", "siblings", "for example", "Host → worker → leaf")
    assert_rule(body, "lens leaves", "one `spec-delegate` snapshot pair", "wait for every leaf", "one merged")


# AC-10
def test_effort_and_stage_skills_route_to_the_lens_section() -> None:
    effort = raw("skills/spec/references/effort.md")
    assert_rule(effort, "lens leaves", "one pass", "[lens fan-out](lens-fan-out.md)")
    review = raw("skills/spec-review/SKILL.md")
    assert_rule(review, "lens leaves", "one envelope", "`references/lens-fan-out.md`")
    sync = raw("skills/spec-sync/SKILL.md")
    assert_rule(sync, "`reconcile-reviewer`", "lens leaves", "one `reconcile-check`", "`references/lens-fan-out.md`")
