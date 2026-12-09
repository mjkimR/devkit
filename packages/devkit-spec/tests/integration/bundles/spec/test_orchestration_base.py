"""Verify that the spec layer cites the docs bundle's orchestration skill as its base stance."""

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw, text

BASE = "`.devkit/managed/docs/skills/orchestration/SKILL.md`"
SKILLS = ("skills/spec-orchestrate/SKILL.md", "skills/spec-delegate/SKILL.md")
CONTRACTS = ("subagents/planning-worker.md", "subagents/development-worker.md")
REMOVED = (
    "before you rely on its result",
    "read-only scouts concurrently",
    "not the main session's narrative",
    "conflicting files",
)

pytestmark = pytest.mark.contract("CAP-HARN-agent-guidance#orchestration-skill-as-base")


@pytest.mark.parametrize("environment", ["local", "cloud"])
@pytest.mark.parametrize(
    ("path", "owner"), [(path, "skill") for path in SKILLS] + [(path, "contract") for path in CONTRACTS]
)
def test_each_spec_layer_asset_cites_the_base_and_binds_over_it(path: str, owner: str, environment: str) -> None:
    assert_rule(
        raw(path, environment),
        f"Before you delegate, read {BASE} as your base stance.",
        f"This {owner}'s sequencing, scope and delegation rules bind over it where they differ.",
    )


@pytest.mark.parametrize("environment", ["local", "cloud"])
@pytest.mark.parametrize("path", SKILLS + CONTRACTS)
def test_generic_restatements_are_left_to_the_base(path: str, environment: str) -> None:
    body = text(path, environment)
    for phrase in REMOVED:
        assert phrase not in body, (path, phrase)


@pytest.mark.parametrize("environment", ["local", "cloud"])
def test_spec_layer_additions_stay(environment: str) -> None:
    orchestrate = raw("skills/spec-orchestrate/SKILL.md", environment)
    assert_rule(orchestrate, "[waves](references/waves.md)")
    waves = raw("skills/spec-orchestrate/references/waves.md", environment)
    assert_rule(waves, "Host → activity worker → leaf")
    assert_rule(waves, "[WAVE_CHECK: sequential]", "in order")
    assert_rule(orchestrate, "Split by dependency order and independent verification", "horizon=current")
    assert_rule(orchestrate, "one conversation line per unit", "slug, activity, stage, worker state")
    delegate = raw("skills/spec-delegate/SKILL.md", environment)
    assert_rule(delegate, "projected role", "only the payload", "actual change and intent")
    for contract in CONTRACTS:
        body = raw(contract, environment)
        assert_rule(body, "Wait for every nested role before you end the turn.")
        assert_rule(body, "Host → worker → leaf")
    planning = raw("subagents/planning-worker.md", environment)
    assert_rule(
        planning,
        "Launch independent scouts together",
        "scouts' evidence",
        "before",
        "independent challenger",
        "UX review",
        "under your control",
    )
