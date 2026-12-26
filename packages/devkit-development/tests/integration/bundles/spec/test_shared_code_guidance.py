"""Every text that plans, partitions or implements code names the shared code context (SPEC-shared-code-catalog AC-11)."""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import BUNDLE, raw

CONTEXT = "context/shared-code.md"
DEPLOYED = f"`.devkit/managed/development/{CONTEXT}`"
READERS = {
    "context/sdd.md": ("before you plan or write code", "`session` task"),
    "context/adaptive-dev.md": ("before you partition or write code",),
    "skills/spec-plan/SKILL.md": ("record its reuse decisions",),
    "skills/spec/references/direction-axes.md": ("code symbol",),
    "skills/adaptive-dev/references/discovery.md": ("code symbol",),
    "roles/implementer.md": ("does not fit", "report the difference", "no local copy", "marker decision"),
    "adaptive/roles/implementer.md": ("does not fit", "report the difference", "no local copy", "marker decision"),
    "adaptive/roles/planner.md": ("`path#symbol`", "brief", "`extend` move"),
}


@pytest.mark.contract("CAP-HARN-agent-guidance#reuse-before-planning")
@pytest.mark.contract("CAP-DLV-adaptive-development#reuse-decisions")
@pytest.mark.parametrize("reader", READERS)
def test_a_reader_names_the_context_with_its_condition(reader: str) -> None:
    assert (BUNDLE / CONTEXT).is_file()
    assert_rule(raw(reader), DEPLOYED, *READERS[reader])


@pytest.mark.contract("CAP-DLV-delivery-roles#reuse-decisions-in-leaf-briefs")
def test_a_leaf_brief_carries_the_reuse_decision() -> None:
    assert_rule(raw("skills/spec-orchestrate/references/waves.md"), "each leaf", "reuse decision", "`path#symbol`")


def test_the_context_holds_the_table_the_move_and_the_marker_decision() -> None:
    context = raw(CONTEXT)
    for decision in ("`use`", "`extend`", "`separate`"):
        assert_rule(context, "| ", decision)
    assert_rule(context, "published interface", "new package", "ask the user before the work starts")
    assert_rule(context, "ask the user before the work starts", "unless a decision of the user in force already covers")
    assert_rule(context, "search for the old definition")
    assert_rule(context, "merges copies", "deciding is required; marking is not")
    assert_rule(context, "in doubt", "different features or packages", "one-line reason", "commit message")
