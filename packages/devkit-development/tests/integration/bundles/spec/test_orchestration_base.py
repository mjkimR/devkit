"""Verify that the spec layer cites the `essential` bundle's orchestration stance document as its base stance."""

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw, text

BASE = "`.devkit/managed/essential/orchestration.md`"
SKILLS = ("skills/spec-orchestrate/SKILL.md", "skills/spec-delegate/SKILL.md")
CONTRACTS = ("subagents/planning-worker.md", "subagents/development-worker.md")
REMOVED = (
    "before you rely on its result",
    "read-only scouts concurrently",
    "not the main session's narrative",
    "conflicting files",
)

pytestmark = pytest.mark.contract("CAP-HARN-agent-guidance#orchestration-stance-as-base")


@pytest.mark.parametrize(
    ("path", "owner"), [(path, "skill") for path in SKILLS] + [(path, "contract") for path in CONTRACTS]
)
def test_each_spec_layer_asset_cites_the_base_and_binds_over_it(path: str, owner: str) -> None:
    assert_rule(
        raw(path),
        f"Before you delegate, read {BASE} as your base stance.",
        f"This {owner}'s sequencing, scope and delegation rules bind over it where they differ.",
    )


@pytest.mark.parametrize("path", SKILLS + CONTRACTS)
def test_generic_restatements_are_left_to_the_base(path: str) -> None:
    body = text(path)
    for phrase in REMOVED:
        assert phrase not in body, (path, phrase)


@pytest.mark.contract("CAP-DLV-delivery-roles#delegation-authority")
@pytest.mark.contract("CAP-DLV-delivery-roles#direct-document-discovery")
def test_spec_layer_additions_stay() -> None:
    orchestrate = raw("skills/spec-orchestrate/SKILL.md")
    assert_rule(orchestrate, "[waves](references/waves.md)")
    waves = raw("skills/spec-orchestrate/references/waves.md")
    assert_rule(waves, "Host → activity worker → leaf")
    assert_rule(waves, "[WAVE_CHECK: sequential]", "in order")
    assert_rule(orchestrate, "Split by dependency order and independent verification", "horizon=current")
    assert_rule(orchestrate, "one conversation line per unit", "slug, activity, stage, worker state")
    delegate = raw("skills/spec-delegate/SKILL.md")
    assert_rule(delegate, "Planning and Development", "no fixed SDD delegation depth", "benefit")
    assert_rule(delegate, "assignment", "role contract", "host limits", "leads only on user request")
    assert_rule(
        delegate, "document discovery", "Host or current activity worker", "directly", "without an intermediary"
    )
    assert_rule(delegate, "independent", "together", "wait for all scouts", "each return", "checks and records")
    assert_rule(delegate, "search locally", "effort rules", "no Scout in low Planning")
    assert "specialist" not in delegate
    assert_rule(delegate, "one activity owner", "assignments", "evidence", "verification")
    for path in (
        *SKILLS,
        *CONTRACTS,
        "skills/spec-orchestrate/references/waves.md",
        "skills/spec/references/planning.md",
        "skills/spec/references/lens-fan-out.md",
    ):
        body = text(path).lower()
        assert "limit delegation to" not in body, path
        assert "deepest chain" not in body, path
    assert_rule(delegate, "projected role", "only the payload", "actual change and intent")
    for contract in CONTRACTS:
        body = raw(contract)
        assert_rule(body, "Wait for every nested role before you end the turn.")
        assert_rule(body, "document discovery", "`spec-delegate`", "each handoff", "assign Scouts directly")
        assert_rule(body, "Host → worker → leaf")
    planning = raw("subagents/planning-worker.md")
    assert_rule(
        planning,
        "Launch independent scouts together",
        "scouts' evidence",
        "before",
        "independent challenger",
        "UX review",
        "under your control",
    )
