"""Consumer recommendations keep worker checks separate from Host execution."""

from pathlib import Path

import pytest
from distsupport.bundle_text import bundle_reader
from distsupport.guidance import assert_rule

MAINTENANCE = bundle_reader(Path(__file__).parents[3] / "src/devkit_catalog/maintenance/bundle")


@pytest.mark.contract("CAP-DLV-maintenance-sweep#native-test-checks")
def test_tests_checklist_preserves_native_worker_and_combined_coverage() -> None:
    tests = MAINTENANCE.raw("playbooks/sweep/references/tests.md")
    assert_rule(tests, "required native checks synchronous", "worker's assigned worktree")
    assert_rule(tests, "host's asynchronous launch, wait and cleanup", "out of worker payloads")
    assert_rule(tests, "devkit, a harness, a spec workflow and a verifier subagent are optional")
    assert_rule(tests, "keep the existing required commands synchronous", "split is unclear")
    assert_rule(tests, "never fabricate an e2e tier or empty coverage")
