"""The plan-accept use case refuses an invalid mode or effort as caller input (``CAP-DLV-proposal-planning``).

The error classes' directives are pinned by the unit tests of the same name; this test runs the use case against a
workspace.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from devkit_spec.base.errors import ProposalApprovalReplyError
from devkit_spec.features.delivery.usecases.native_plan_accept import PlanAcceptUseCase


# AC-02
@pytest.mark.parametrize(("mode", "effort"), [("accept_later", "medium"), ("accept_and_handoff", None)])
def test_the_cli_use_case_refuses_an_invalid_mode_or_effort_as_input(
    tmp_path: Path, mode: str, effort: str | None
) -> None:
    with pytest.raises(ProposalApprovalReplyError) as caught:
        PlanAcceptUseCase(tmp_path).execute("demo", mode=mode, effort=effort)
    assert caught.value.to_dict()["advisory"]["mode"] == "INPUT_ERROR"
