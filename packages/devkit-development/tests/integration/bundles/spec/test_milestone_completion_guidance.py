"""Shipped close-review procedure covers concrete decisions without a semantic evaluator."""

import pytest
from distsupport.guidance import assert_rule, states_rule
from spec_support.bundle_text import raw, text

# Scenario input and expected decision are human-review fixtures. Assertions below check that the
# deployed instruction states the decision's required evidence and action; they do not decide delivery.
# Each scenario lists its rules; a rule is the tokens one paragraph or list item must state together.
PROCEDURE = "skills/spec/references/milestone-completion.md"
SCENARIOS = [
    (
        "fresh planned/active candidate",
        PROCEDURE,
        (
            ("`status: done`", "one backlog commit", "from `planned` or `active`"),
            ("exit condition met", "agreed scope"),
        ),
    ),
    (
        "open legacy document lacks confirmations",
        PROCEDURE,
        (
            ("missing or previously confirmed assertions", "authorize nothing"),
            ("missing user confirmation", "separately", "evidence gaps"),
        ),
    ),
    (
        "empty members after unfinished handoff",
        PROCEDURE,
        (("empty membership", "proves nothing"), ("unfinished handed-off work", "blocks the close")),
    ),
    (
        "mixed membership and returned scope",
        PROCEDURE,
        (
            ("only direct proposals", "neutral requests", "no workspace as a member"),
            ("`proposals` list", "devkit docs list proposal --history --all-namespaces"),
            ("former IDs", "return links", "shared-backlog", "completed outcome", "reachable verification file"),
            ("returned attempt's successor", "authorized disposition", "age or milestone closure"),
        ),
    ),
    (
        "rejected/cancelled/reassigned work",
        PROCEDURE,
        (
            ("retained rejected member", "explicit scope disposition"),
            ("rejection or reassignment alone", "proves no delivery"),
            ("update the goal or exit condition", "scope shrank"),
        ),
    ),
    (
        "inconclusive required inspection",
        PROCEDURE,
        (("missing or inconclusive", "keep the milestone open", "name the remaining check"),),
    ),
    (
        "semantic scope changed",
        PROCEDURE,
        (("semantic scope changes", "reset both completion assertions to pending"),),
    ),
    (
        "unchanged interrupted approval",
        PROCEDURE,
        (("before writing", "recheck the evidence", "interruption alone", "does not invalidate", "confirmation"),),
    ),
    (
        "changed interrupted candidate",
        PROCEDURE,
        (("cannot be re-established after a pause", "present the candidate again"),),
    ),
    (
        "repeat close and historical done",
        PROCEDURE,
        (
            ("closing an unchanged `done` milestone", "writes nothing"),
            ("existing `done` records", "stay as they are"),
        ),
    ),
    (
        "done scope extension or dropped",
        PROCEDURE,
        (
            ("extend a `done` milestone", "reopen it to `active`", "another milestone"),
            ("`dropped` milestone", "no close candidate"),
            ("theme milestone", "not such an extension"),
        ),
    ),
]


@pytest.mark.parametrize(("scenario", "source", "required"), SCENARIOS, ids=[row[0] for row in SCENARIOS])
def test_close_review_scenarios(scenario: str, source: str, required: tuple[tuple[str, ...], ...]) -> None:
    backlog = text("skills/spec/references/backlog.md")
    assert "[milestone completion](milestone-completion.md)" in backlog
    document = raw(source)
    for rule in required:
        assert states_rule(document, *rule), f"{scenario}: {rule}"


def test_plain_assertions_and_entrypoints() -> None:
    # The docs bundle's milestone template and its plain completion assertions are tested in devkit-docs.
    assert "milestone-completion.md" in text("skills/spec-next/references/next-work.md")
    procedure = raw(PROCEDURE)
    assert_rule(procedure, "existing `done` records stay as they are", "unless merged")
    assert_rule(procedure, "`proposals` list", "--all-namespaces -n 0", "rejected members included")
    assert "refs MS-<slug> --direction in" not in procedure
    assert_rule(
        procedure,
        "`plan-`/`dev-` activity",
        "without switching another task's checkout",
        "report the base commit",
        "persist no descendant graph",
    )


def test_normal_handoff_adds_no_milestone_ceremony() -> None:
    procedure = raw(PROCEDURE)
    assert_rule(
        procedure, "semantic scope changes reset both completion assertions to pending", "normal handoff does not"
    )
    for entrypoint in ("skills/spec/SKILL.md", "skills/spec-next/SKILL.md", "skills/spec/references/worktree.md"):
        assert "membership invalidation]" not in text(entrypoint)


def test_granularity_is_a_recommendation() -> None:
    template = text("skills/spec/references/roadmap-catalog.md")
    catalog = raw("skills/spec/references/roadmap-catalog.md")
    assert_rule(catalog, "prefer a broader theme", "only sequences one proposal")
    assert_rule(catalog, "exit conditions are recommended", "prefer observable phase-level outcomes")
    assert "SHOULD NOT" not in template and "SHOULD represent" not in template


def test_merge_procedure() -> None:
    backlog = raw("skills/spec/references/backlog.md")
    assert_rule(
        backlog,
        "on the user's decision",
        "small milestones of any status",
        "broader theme milestone",
        "merged ids in the theme's `aliases`",
        "delete the merged files",
        "`devkit rules fix`",
        "remove `depends_on` edges",
    )
    assert_rule(
        backlog,
        "after a merge",
        "remaining scope to draft proposals",
        "`planned` or `active` while scope remains",
        "close it only through [milestone completion](milestone-completion.md)",
    )
    assert_rule(raw(PROCEDURE), "merging into a broader theme milestone", "not such an extension")
    catalog = raw("skills/spec/references/roadmap-catalog.md")
    assert_rule(
        catalog, "merge follow [backlog](backlog.md) milestones", "[milestone completion](milestone-completion.md)"
    )


@pytest.mark.contract(
    "CAP-HARN-agent-guidance#milestone-code-sweep-offer",
    "CAP-HARN-agent-guidance#non-blocking-anti-rot-findings",
)
def test_close_review_runs_a_non_blocking_anti_rot_review() -> None:
    """The candidate reviews planned direction and offers the `kit-code-sweep` skill without a gate."""
    procedure = raw(PROCEDURE)
    assert_rule(
        procedure,
        "`devkit rules check -p hygiene`",
        "`spec_planned_inventory`",
        "`status: planned` documents",
        "if the `kit-code-sweep` skill is projected",
        "offer the user to invoke it",
        "docs drift area",
    )
    assert "maintenance" not in procedure
    assert_rule(
        procedure,
        "stale planned item or drift",
        "feedback or follow-up work",
        "keeps no milestone open",
        "adds no gate",
    )
