"""Source edits must invalidate the affected interpretation, even off a known route."""

import pytest
from spec_support.context_sources import (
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
    required = {
        "contract/CAP-HARN-agent-guidance": domain["s"] | set((DIRECTION + " " + METHOD + " " + HELPERS).split()),
        "contract/CAP-DLV-adaptive-development": domain["a"],
        "contract/ADR-project-steering-reading": set(DIRECTION.split()),
        "contract/agent-autonomy": set(HELPERS.split()),
        "contract/adaptive-evidence": set(METHOD.split()),
        "development/context/sdd.md": domain["s"],
        "development/context/adaptive-dev.md": domain["a"],
        "development/context/project-steering.md": set(DIRECTION.split()),
        "development/context/reference-first.md": set(METHOD.split()),
        "development/context/shared-code.md": set(HELPERS.split()),
        "development/context/settled-decisions.md": {"Resume", "Typo", "Scout"},
        "development/skills/adaptive-dev/references/extensions.md": coordinator,
        "development/skills/spec-specify/SKILL.md": {"Resume", "Skill", "Plain", "Design"},
        "development/skills/spec/references/planning.md": {"Planning", "Again", "Scout", "Brief"},
        "development/skills/adaptive-dev/references/delegation.md": {"Bound", "Unbound", "Planner", "Implementer"},
        "development/roles/code-reviewer.md": {"Nested", "NestedLoss"},
        "development/roles/implementer.md": {"Delegate", "Write"},
        "development/roles/scout.md": {"Scout"},
        "development/subagents/development-worker.md": {"Delegate", "Repair"},
        "development/adaptive/roles/planner.md": {"Planner"},
        "development/adaptive/roles/implementer.md": {"Implementer"},
        "development/playbooks/feedback-hygiene/SKILL.md": {"Playbook"},
        "development/playbooks/sdd-baseline/SKILL.md": {"Baseline"},
        "essential/subagents/moonshot-designer.md": {"Brief"},
        "docs/AGENTS.md": {"Skill", "Plain"},
        "docs/instructions/document-writing.md": {"Skill", "Plain"},
    }
    for name, keys in required.items():
        assert keys <= both and name in entries, (name, keys)
        missing = keys - set(entries[name][0].split())
        assert not missing, f"{name}: missing associations {sorted(missing)}"


@pytest.mark.parametrize(
    ("source", "case"),
    [("contract/CAP-HARN-agent-guidance", "Blocked"), ("development/adaptive/roles/planner.md", "Planner")],
)
def test_one_missing_source_among_other_matches(source: str, case: str) -> None:
    entries = inventory()
    scope, checksum = entries[source]
    entries[source] = (" ".join(key for key in scope.split() if key != case), checksum)
    assert any(case in keys.split() for keys, _ in entries.values())
    with pytest.raises(AssertionError, match="missing associations") as failure:
        _check_sources(entries)
    assert source in str(failure.value) and case in str(failure.value)
