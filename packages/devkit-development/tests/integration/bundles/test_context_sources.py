"""Source edits must invalidate the affected interpretation, even off a known route."""

import pytest
from spec_support.bundle_text import flat
from spec_support.context_sources import (
    COORDINATOR,
    CUES,
    DIRECTION,
    HELPERS,
    METHOD,
    cases,
    check_links,
    check_spans,
    discover,
    inventory,
)


def test_complete_guidance_and_case_inventory() -> None:
    documents = discover()
    check_spans(documents)
    check_links(documents)
    assert CUES.keys() <= documents.keys()
    _check_sources(inventory())
    domain = cases()
    required = domain["s"] | domain["a"]
    for prefix in ("contract/", "development/"):
        # A generic identity check cannot cover a newly added case.
        covered = {
            key
            for name, (scope, _) in inventory().items()
            if name.startswith(prefix) and scope not in {"sdd", "adaptive", "static", "all"}
            for key in scope.split()
        }
        assert covered == required, prefix


def test_unlisted_file_and_unclassified_passage() -> None:
    documents = discover()
    with pytest.raises(AssertionError, match=r"unclassified.*extra.md"):
        check_spans({**documents, "development/context/extra.md": "Read this first"})
    key = "development/skills/spec/references/branches.md"
    with pytest.raises(AssertionError, match=r"branches.md: unclassified passage"):
        check_spans({**documents, key: documents[key] + "\nAlways load the study guide."})


def test_changed_obligation_with_delivery_fixed() -> None:
    documents = discover()
    key = "contract/CAP-DLV-adaptive-development"
    changed = documents[key].replace("before defining success", "after defining success")
    with pytest.raises(AssertionError, match=r"CAP-DLV-adaptive-development: .*Outcome.*Expected.tla"):
        check_spans({**documents, key: changed})


def test_harmless_reflow() -> None:
    documents = discover()
    key = "development/context/adaptive-dev.md"
    check_spans({**documents, key: documents[key].replace("before defining success", "before\ndefining success")})


def _check_sources(entries: dict[str, tuple[str, str]]) -> None:
    """The review of one source cannot stand in for another with the same case."""
    domain = cases()
    both = domain["s"] | domain["a"]
    coordinator = domain["a"] - {
        "Planner",
        "Implementer",
        "Bound",
        "Unbound",
        "Local",
        "Handoff",
        "Baseline",
        "Mismatch",
    }
    assert set(COORDINATOR.split()) == coordinator
    # Broad checks do not establish a case-specific association.
    groups = {
        "contract/ADR-devkit-deterministic-checks": "all",
        "contract/ADR-invariant-models": "all",
        "contract/CAP-DOCS-invariant-models": "all",
        "contract/deterministic-checks": "all",
        "development/AGENTS.md": "all",
        "development/guidance/development-pointer.md": "all",
        "development/skills/spec/SKILL.md": "sdd",
        "development/skills/adaptive-dev/SKILL.md": "adaptive",
    }
    for name, group in groups.items():
        assert entries[name][0] == group, (name, group)

    required = {
        "contract/CAP-HARN-agent-guidance": domain["s"] | set((DIRECTION + " " + METHOD + " " + HELPERS).split()),
        "contract/CAP-DLV-adaptive-development": domain["a"],
        "contract/CAP-DOCS-docs-bundle": set(METHOD.split())
        | {"Skill", "Plain", "Planning", "Handoff", "Scout", "Resume", "Typo"},
        "docs/instructions/knowledge-usage.md": set(METHOD.split()) | {"Scout", "Resume", "Typo"},
        "docs/instructions/knowledge-writing.md": {"Skill", "Plain", "Planning", "Handoff"},
        "contract/ADR-project-steering-reading": set(DIRECTION.split()),
        "contract/agent-autonomy": set(HELPERS.split()),
        "contract/adaptive-evidence": set(METHOD.split()),
        "development/context/sdd.md": domain["s"],
        "development/context/adaptive-dev.md": domain["a"],
        "development/context/project-steering.md": set(DIRECTION.split()),
        "development/context/reference-first.md": set(METHOD.split()),
        "development/context/shared-code.md": set(HELPERS.split()),
        "development/context/settled-decisions.md": {"Resume", "Typo", "Scout"},
        "development/skills/adaptive-dev/references/extensions.md": coordinator | {"Planner", "Implementer"},
        "development/skills/adaptive-dev/references/current-context.md": {"Handoff", "Loss", "Mismatch"},
        "development/skills/adaptive-dev/references/evidence-and-iteration.md": {
            "Outcome",
            "Choice",
            "First",
            "Research",
            "AdaptiveStart",
            "Local",
            "Evidence",
            "Read",
            "Skip",
            "Settled",
            "Handoff",
        },
        "development/skills/spec-delegate/SKILL.md": {
            "Delegate",
            "Nested",
            "NestedLoss",
            "Scout",
            "Brief",
            "Experiment",
            "Repair",
            "Planning",
            "Again",
        },
        "development/skills/spec-delegate/references/payload.md": {
            "Delegate",
            "Nested",
            "NestedLoss",
            "Scout",
            "Resume",
            "Experiment",
            "Repair",
            "Planning",
            "Again",
        },
        "development/skills/spec-plan/SKILL.md": {"Function", "Planning", "Resume"},
        "development/skills/spec-review/SKILL.md": {"Nested", "NestedLoss"},
        "development/skills/spec/references/playbooks.md": {"Playbook"},
        "development/skills/spec-specify/SKILL.md": {"Resume", "Skill", "Plain", "Design"},
        "development/skills/spec/references/planning.md": {"Planning", "Again", "Scout", "Brief"},
        "development/skills/adaptive-dev/references/delegation.md": (domain["a"] & set(DIRECTION.split()))
        | {"Bound", "Unbound", "Planner", "Implementer", "Local", "Research"},
        "development/roles/code-reviewer.md": {"Nested", "NestedLoss"},
        "development/roles/implementer.md": {"Delegate", "Write"},
        "development/roles/scout.md": {"Scout"},
        "development/subagents/development-worker.md": {
            "Delegate",
            "Repair",
            "Experiment",
            "Nested",
            "NestedLoss",
            "Resume",
        },
        "development/subagents/planning-worker.md": {"Planning", "Again"},
        "development/adaptive/roles/planner.md": {"Planner"},
        "development/adaptive/roles/implementer.md": {"Implementer"},
        "development/playbooks/feedback-hygiene/SKILL.md": {"Playbook"},
        "development/playbooks/sdd-baseline/SKILL.md": {"Baseline"},
        "essential/moonshot.md": {"Brief"},
        "essential/orchestration.md": {
            "Delegate",
            "Nested",
            "NestedLoss",
            "Scout",
            "Experiment",
            "SddDelegation",
            "Repair",
            "Planning",
            "Again",
        },
        "essential/subagents/implementer.md": {"Delegate", "Implementer"},
        "essential/subagents/role-worker.md": {"Planner"},
        "essential/subagents/reviewer.md": {"Nested", "NestedLoss"},
        "essential/subagents/scout.md": {"Scout"},
        "essential/subagents/moonshot-designer.md": {"Brief"},
        "docs/guidance/docs-pointer.md": {"Skill", "Plain"},
        "docs/instructions/living-spec-writing.md": {"Skill", "Plain"},
        "docs/AGENTS.md": {"Skill", "Plain"},
        "docs/instructions/document-writing.md": {"Skill", "Plain"},
    }
    for name, keys in required.items():
        assert keys <= both and name in entries, (name, keys)
        actual = set(entries[name][0].split())
        missing = keys - actual
        assert not missing, f"{name}: missing associations {sorted(missing)}"
        assert actual == keys, (name, actual - keys)
    reviewed = {name for name, (scope, _) in entries.items() if scope != "static"}
    assert reviewed == required.keys() | groups.keys()


@pytest.mark.parametrize(
    ("source", "case"),
    [
        ("contract/CAP-HARN-agent-guidance", "Blocked"),
        ("contract/CAP-DOCS-docs-bundle", "Experiment"),
        ("docs/instructions/knowledge-usage.md", "Scout"),
        ("docs/instructions/knowledge-writing.md", "Handoff"),
        ("development/adaptive/roles/planner.md", "Planner"),
        ("essential/subagents/implementer.md", "Implementer"),
        ("essential/subagents/role-worker.md", "Planner"),
        ("essential/subagents/reviewer.md", "NestedLoss"),
        ("essential/subagents/scout.md", "Scout"),
        ("development/skills/adaptive-dev/references/extensions.md", "Planner"),
        ("development/skills/adaptive-dev/references/extensions.md", "Implementer"),
        ("development/skills/adaptive-dev/references/delegation.md", "Outcome"),
        ("development/skills/adaptive-dev/references/delegation.md", "Reopen"),
        ("development/skills/spec-delegate/SKILL.md", "NestedLoss"),
    ],
)
def test_one_missing_source_among_other_matches(source: str, case: str) -> None:
    entries = inventory()
    scope, checksum = entries[source]
    assert case in scope.split()
    entries[source] = (" ".join(key for key in scope.split() if key != case), checksum)
    assert any(case in keys.split() for keys, _ in entries.values())
    with pytest.raises(AssertionError, match="missing associations") as failure:
        _check_sources(entries)
    assert source in str(failure.value) and case in str(failure.value)


@pytest.mark.parametrize(
    ("source", "passage", "affected"),
    [
        (
            "development/AGENTS.md",
            "leaves a question open about an internal or external finding",
            METHOD + " Typo Scout Handoff",
        ),
        ("development/context/reference-first.md", "For reusable internal or external findings", METHOD),
        ("development/roles/scout.md", "For internal or authorized external findings", "Scout"),
        ("docs/AGENTS.md", "For an open question about an internal or external finding", "Skill Plain"),
        ("docs/AGENTS.md", "verifies a new or changed finding", "Skill Plain"),
        ("development/AGENTS.md", "verifies a new or changed finding", METHOD + " Skill Plain Planning Handoff"),
        ("docs/instructions/knowledge-writing.md", "honor disabled learning", "Skill Plain"),
        ("docs/instructions/knowledge-usage.md", "go directly to local evidence", "Local"),
        (
            "docs/instructions/knowledge-writing.md",
            "If access or write scope falls short",
            "Skill Plain Planning Handoff",
        ),
        ("essential/subagents/implementer.md", "read it before any other action", "Delegate Implementer"),
        ("essential/subagents/reviewer.md", "read it before any other action", "Nested NestedLoss"),
        ("essential/subagents/scout.md", "read it before any other action", "Scout"),
        ("essential/subagents/role-worker.md", "read it before any other action", "Planner"),
        ("development/skills/adaptive-dev/references/extensions.md", "include all its overlays", "Planner Implementer"),
        (
            "development/skills/adaptive-dev/references/delegation.md",
            "the child reads them after the role file",
            "Planner Implementer",
        ),
        ("development/skills/adaptive-dev/references/delegation.md", "before defining success", "Outcome Choice First"),
        (
            "development/skills/adaptive-dev/references/delegation.md",
            "before framing a new or reopened design",
            "Reopen Settled Handoff Loss Added Removed Uncertain Empty Blocked",
        ),
        ("development/skills/adaptive-dev/references/extensions.md", "in the printed order", COORDINATOR),
        ("development/skills/adaptive-dev/references/extensions.md", "Re-check the routes", "Study StudySkill"),
    ],
)
def test_changed_handoff_names_exact_consumers(source: str, passage: str, affected: str) -> None:
    documents = discover()
    body = flat(documents[source])
    assert body.count(passage) == 1
    documents[source] = body.replace(passage, "changed")
    with pytest.raises(AssertionError) as failure:
        check_spans(documents)
    message = str(failure.value)
    assert source in message and passage in message
    assert f"({affected}). Review Delivery.tla" in message
