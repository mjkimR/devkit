"""The plan-accept approval binds source, base and configuration only (``CAP-DLV-proposal-acceptance``)."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest
from devkit_dist.features.project.usecases.configuration import read_effective_config

from devkit_spec.base.errors import ProposalApprovalStaleError
from devkit_spec.features.delivery.usecases.native_plan_accept import _Acceptance, _configuration


def _repo(root: Path) -> Path:
    (root / ".devkit").mkdir(parents=True)
    (root / ".devkit" / "config.toml").write_text('[presentation]\nlanguage = "en"\n')
    (root / ".gitignore").write_text(".devkit/config.local.toml\n")
    for args in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@e", "commit", "-qm", "init"]):
        subprocess.run(["git", *args], cwd=root, check=True)
    return root


def _accepted(root: Path) -> _Acceptance:
    acceptance = _Acceptance(root, "demo")
    acceptance.source = root
    acceptance.snapshot = acceptance._snapshot()
    return acceptance


# AC-06
def test_an_unchanged_snapshot_validates(tmp_path: Path) -> None:
    acceptance = _accepted(_repo(tmp_path / "repo"))
    acceptance.validate(None)  # type: ignore[arg-type]


# AC-06
def test_a_local_configuration_change_makes_the_approval_stale(tmp_path: Path) -> None:
    root = _repo(tmp_path / "repo")
    acceptance = _accepted(root)
    (root / ".devkit" / "config.local.toml").write_text('[presentation]\nlanguage = "ko"\n')
    with pytest.raises(ProposalApprovalStaleError, match="source, base or configuration changed"):
        acceptance.validate(None)  # type: ignore[arg-type]


# AC-06
def test_the_configuration_digest_covers_only_the_effective_configuration(tmp_path: Path) -> None:
    root = _repo(tmp_path / "repo")
    expected = {"config": read_effective_config(root).values}
    digest = hashlib.sha256(json.dumps(expected, sort_keys=True, default=str).encode()).hexdigest()
    assert _configuration(root) == digest
