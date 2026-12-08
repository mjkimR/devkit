"""Consumer recommendations keep worker checks separate from Host execution."""

from pathlib import Path

import pytest
from distsupport.bundle_text import bundle_reader
from distsupport.guidance import assert_rule

MAINTENANCE = bundle_reader(Path(__file__).parents[3] / "src/devkit_catalog/maintenance/bundle")


@pytest.mark.contract(
    "CAP-DLV-test-management#independent-groups",
    "CAP-DLV-test-management#worker-ownership",
)
def test_execution_recommendation_preserves_native_worker_and_combined_coverage() -> None:
    execution = MAINTENANCE.raw("playbooks/test-management/references/execution.md")
    assert_rule(execution, "workers run required native checks synchronously", "in their assigned worktree")
    assert_rule(execution, "keep the host's asynchronous launch, wait and cleanup", "out of worker payloads")
    assert_rule(execution, "active host's post-integration asynchronous verification", "`devkit exec`")
    assert_rule(execution, "devkit, a harness, a spec workflow and a verifier subagent are optional")
    assert_rule(execution, "still apply to combined synchronous/ci commands", "suites without e2e")
    assert_rule(execution, "keep existing required commands synchronous", "when the split is unclear")
