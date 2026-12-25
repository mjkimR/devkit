"""The terminology guidance of the ``development`` bundle: the ``spec-sync`` glossary question
(SPEC-terminology-authoring-guidance). The ``docs`` bundle's Glossary rules and seeded glossary are tested in
``devkit-docs``."""

from __future__ import annotations

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw


@pytest.mark.contract("CAP-DLV-delivery-workflows#living-spec-before-dev-integration")
def test_spec_sync_asks_the_glossary_question_in_step_one() -> None:
    step_one = raw("skills/spec-sync/SKILL.md").split("1. **Impact**", 1)[1].split("2. **Record**", 1)[0]
    assert_rule(step_one, "introduce or rename a domain term", "`docs/reference/background/glossary.md`")
