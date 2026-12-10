"""Record-only commit guidance retains evidence and combined transaction boundaries."""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import flat, raw

COMMIT_ASSETS = (
    "workflows/sdd-spec-feature.md",
    "workflows/sdd-spec-bugfix.md",
    "subagents/development-worker.md",
    "skills/spec/references/worker-records.md",
    "skills/spec/references/envelope.md",
)


@pytest.mark.contract("CAP-DLV-delivery-workflows#record-commits-per-actor-turn")
def test_feature_record_commit_boundary_and_bugfix_inheritance() -> None:
    text = raw("workflows/sdd-spec-feature.md")
    assert "devkit workflow envelope commit --unit <dir> --file envelopes/<kind>-<NN>.yaml" in text
    for term in (
        "review/reverify",
        "final-report",
        "combined manual",
        "source/document",
        "multiple records",
        "references/envelope.md",
    ):
        assert term in text
    bugfix = raw("workflows/sdd-spec-bugfix.md")
    assert "All other rules of the `sdd-spec-feature` body apply" in bugfix
    assert_rule(bugfix, "Red before Green", "Commit the reproduction test before its fix")


@pytest.mark.contract("CAP-DLV-delivery-workflows#record-commits-per-actor-turn")
def test_feature_commits_records_per_actor_turn_at_the_kept_commit_points() -> None:
    text = raw("workflows/sdd-spec-feature.md")
    assert_rule(
        text,
        "**Commits.**",
        "ordinary Git hooks",
        "no later than another actor reads them",
        "a worker return, a gate request, a review dispatch or integration preparation",
        "Consecutive stage records of one turn may share one commit",
        "code before a review reads it",
        "a reproduction test before its fix (bugfix)",
        "an `answer` record before its fold",
        "a `resolution` with its fix",
        "a wave handoff with its source",
        "after each independent `code-reviewer` or `reconcile-reviewer` return",
        "combined manual commits",
        "Planning returns",
        "acceptance and decision transactions",
        "the Living Spec reflection with its reconcile resolution",
        "problem or emergency work",
        "you may use `devkit workflow envelope commit",
        "sole pending file",
        "`lint-ci-clean`",
    )


@pytest.mark.contract("CAP-DLV-delivery-workflows#record-commits-per-actor-turn")
@pytest.mark.parametrize("path", COMMIT_ASSETS)
def test_no_commit_guidance_directs_a_commit_at_every_stage_boundary(path: str) -> None:
    assert "every stage boundary" not in flat(raw(path)).lower()


@pytest.mark.contract("CAP-DLV-delivery-workflows#record-commits-per-actor-turn")
def test_the_single_envelope_commit_is_an_option_not_the_default() -> None:
    envelopes = raw("skills/spec/references/envelope.md")
    assert_rule(envelopes, "an option, not the default at every eligible site", "per actor turn", '"Commits" bullet')
    assert_rule(envelopes, "final-report is the only pending file", "you may commit it")


@pytest.mark.contract("CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor")
def test_a_closing_reconcile_check_repeats_only_open_or_waived_findings() -> None:
    envelopes = raw("skills/spec/references/envelope.md")
    assert_rule(
        envelopes,
        "new full `reconcile-check`",
        "repeats each earlier finding still open or waived",
        "waived one with its waiver reason",
        "cites the earlier record for each one it resolved",
    )
    assert "repeating each finding's `resolved` or `waived`" not in flat(envelopes)


@pytest.mark.contract("CAP-DLV-delivery-workflows#record-commits-per-actor-turn")
def test_skills_keep_authoring_and_commit_separate() -> None:
    envelopes = raw("skills/spec/references/envelope.md")
    for term in (
        "Authoring remains write-only",
        "read-only",
        "sole pending file",
        "ordinary Git hooks/signing",
        "already_committed",
        "multi-record Planning returns",
        "problem/emergency",
        "no approval, push or merge authority",
        "do not rerun authoring",
        "evidence SHAs",
        "prepare integration after",
        "HEAD",
        "ENVELOPE_COMMIT_UNCERTAIN",
        "source/document",
    ):
        assert term in envelopes
    assert "envelope commit" in raw("skills/spec-review/SKILL.md")
    assert "combined manual commit" in raw("skills/spec-feedback/SKILL.md")


def test_final_report_authoring_example_is_eligible_for_commit() -> None:
    text = raw("workflows/sdd-spec-feature.md")
    example = next(line for line in text.splitlines() if "**Final change report.**" in line)
    assert "--stage final-change-report" in example
    assert '--summary "<verified change and remaining limits>"' in example
