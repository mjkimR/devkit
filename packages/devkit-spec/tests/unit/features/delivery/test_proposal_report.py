"""The advisories a composed acceptance or handoff prints through ``devkit spec proposal``."""

from __future__ import annotations

from devkit_spec.features.delivery.cli.proposals import _result_advisories


def test_composed_handoff_advisories_are_emitted_once() -> None:
    advisory = {
        "code": "SPEC_PROPOSAL_LINK_UNRESOLVED",
        "message": "a link could not be rewritten",
        "level": "WARNING",
        "advisory": {"actor": "USER", "retry": "SAFE"},
    }
    errors, notices = _result_advisories({"notices": [advisory], "handoff": {"notices": [advisory]}})
    assert errors == [] and len(notices) == 1
