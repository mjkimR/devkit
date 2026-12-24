"""Reviews verify and name every change that loosens a check, under both development approaches."""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw


@pytest.mark.parametrize(
    "asset",
    [
        pytest.param(
            "skills/spec-review/SKILL.md",
            marks=pytest.mark.contract("CAP-DLV-delivery-workflows#loosened-checks-verified"),
        ),
        pytest.param(
            "adaptive/roles/reviewer.md",
            marks=pytest.mark.contract("CAP-DLV-adaptive-development#loosened-checks-verified"),
        ),
    ],
)
def test_a_review_verifies_and_names_a_loosened_check(asset: str) -> None:
    assert_rule(
        raw(asset),
        "loosens a check",
        "raised limit",
        "exclusion",
        "disabled or downgraded rule",
        "suppression",
        "verify its reason",
        "name the change",
        "cannot verify as a finding",
    )
