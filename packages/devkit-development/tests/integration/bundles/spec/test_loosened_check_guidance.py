"""Reviews verify and name every change that loosens a check, under both development approaches."""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw


@pytest.mark.parametrize(
    ("asset", "record"),
    [
        pytest.param(
            "skills/spec-review/SKILL.md",
            "in the summary, or in the report of a `session`",
            marks=pytest.mark.contract("CAP-DLV-delivery-workflows#loosened-checks-verified"),
        ),
        pytest.param(
            "adaptive/roles/reviewer.md",
            "in your return",
            marks=pytest.mark.contract("CAP-DLV-adaptive-development#loosened-checks-verified"),
        ),
    ],
)
def test_a_review_verifies_and_names_a_loosened_check(asset: str, record: str) -> None:
    assert_rule(
        raw(asset),
        "loosens a check",
        "raised limit",
        "exclusion",
        "disabled or downgraded rule",
        "suppression",
        "removed, skipped or weakened test",
        "verify its reason",
        "name the change",
        record,
        "cannot verify as a finding",
    )


@pytest.mark.contract("CAP-DLV-delivery-workflows#loosened-checks-verified")
def test_a_split_review_keeps_an_owner_and_carries_the_loosening() -> None:
    review = raw("skills/spec-review/SKILL.md")
    step = review[review.index("### Step 3: Checks") : review.index("### Step 4")]
    assert_rule(step, "loosens a check")
    lens = raw("skills/spec/references/lens-fan-out.md")
    assert_rule(lens, "`edge`: step 3")
    assert_rule(lens, "carry every loosened check", "envelope summary", "message for a session")
