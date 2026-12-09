"""The retired ``execution_environment`` receipt key: read with its old values, ignored and never written again."""

from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.base.errors import ReceiptError
from devkit_dist.features.distribution.models.errors import ReceiptStaleError
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.usecases import sync
from devkit_dist.features.project.repositories.receipt import RECEIPT_PATH, parse_receipt
from distsupport.distribution import cli, instruction, write_bundle

KEY = "execution_environment"


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    item = write_bundle(
        tmp_path / "source",
        """schema = 1
name = "style"
version = "0.1.0"
[[assets]]
id = "style"
kind = "instruction"
source = "style.md"
""",
        {"style.md": instruction("style", "Plain guidance.\n")},
    )
    root = tmp_path / "project"
    root.mkdir()
    update_config(root, presets={"style": ["all"]}, agents=[])
    sync.sync_project(root, [item])

    @contextmanager
    def found():
        yield [item]

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", found)
    monkeypatch.setattr("devkit_dist.features.distribution.usecases.context.discover_bundles", found)
    return root, item


def _add_key(root: Path, value: object) -> bytes:
    path = root / RECEIPT_PATH
    receipt = json.loads(path.read_text())
    assert KEY not in receipt  # the writer never emits it
    receipt[KEY] = value
    path.write_text(json.dumps(receipt, indent=2) + "\n")
    return path.read_bytes()


@pytest.mark.parametrize("value", ["local", "cloud"])
def test_old_receipt_key_is_read_ignored_and_dropped_by_sync(project, value: str) -> None:
    # SPEC-host-only-delivery-model AC-01.
    root, item = project
    canonical = (root / RECEIPT_PATH).read_bytes()
    legacy = _add_key(root, value)
    assert parse_receipt(legacy) == parse_receipt(canonical)
    for args in (["status"], ["get-context", "style"]):
        result = CliRunner().invoke(cli, [*args, "--format", "json", "-w", str(root)])
        assert result.exit_code == 0, result.output
        assert "RECEIPT_INVALID" not in result.output
    # Assumption 2: the committed receipt differs, so a locked sync refuses until the plain sync is committed.
    with pytest.raises(ReceiptStaleError):
        sync.sync_project(root, [item], locked=True)
    assert (root / RECEIPT_PATH).read_bytes() == legacy
    result = CliRunner().invoke(cli, ["sync", "--format", "json", "-w", str(root)])
    assert result.exit_code == 0, result.output
    assert "RECEIPT_INVALID" not in result.output
    written = json.loads((root / RECEIPT_PATH).read_text())
    assert KEY not in written
    assert parse_receipt((root / RECEIPT_PATH).read_bytes()) == parse_receipt(canonical)
    assert not sync.sync_project(root, [item]).actions


@pytest.mark.parametrize("value", [None, True, 1, "", "CLOUD", "remote", [], {}])
def test_any_other_value_stays_invalid(project, value: object) -> None:
    root, _ = project
    legacy = _add_key(root, value)
    with pytest.raises(ReceiptError):
        parse_receipt(legacy)
    for args in (["sync"], ["status"], ["get-context", "style"]):
        result = CliRunner().invoke(cli, [*args, "--format", "json", "-w", str(root)])
        assert result.exit_code == 2, result.output
        assert json.loads(result.stdout)["error"]["code"] == "RECEIPT_INVALID"
    assert (root / RECEIPT_PATH).read_bytes() == legacy
