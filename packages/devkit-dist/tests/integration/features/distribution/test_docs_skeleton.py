"""A previously selected skeleton cannot move a project implicitly."""

import json
from hashlib import sha256
from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import ConflictError, UnsafeWorkspaceError
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.inventory import Seed
from devkit_dist.features.distribution.usecases.sync import _plan_seeds, sync_project
from devkit_dist.features.project.models.receipt import SeededRecord


@pytest.mark.parametrize("locked", [True, False])
@pytest.mark.parametrize("mixed", [True, False])
@pytest.mark.parametrize(
    "previous",
    [
        "steering/custom.md",
        "decisions/2026-10/custom.md",
        "_archive/domain/custom.md",
        "_archive/decisions/2026-10/custom.md",
        "roadmap/_archive/custom.md",
        "work/roadmap/_archive/custom.md",
    ],
)
def test_grouped_seed_refuses_legacy_root_before_writing(
    tmp_path: Path, locked: bool, mixed: bool, previous: str
) -> None:
    old = tmp_path / "docs" / previous
    old.parent.mkdir(parents=True)
    old.write_text("keep")
    dest = "docs/reference/background/glossary.yaml"
    target = tmp_path / dest
    if mixed:
        target.parent.mkdir(parents=True)
        target.write_bytes(b"customized")
    selected = {dest: Seed("docs", "docs-skeleton", Content(b"terms: []", 0o644))}
    old_path = "docs/steering/glossary.yaml"
    recorded = {old_path: SeededRecord("docs", "docs-skeleton", old_path)}
    with pytest.raises(ConflictError, match=r"custom\.md") as caught:
        _plan_seeds(tmp_path, selected, recorded, {}, [], locked=locked)
    assert caught.value.code == "SYNC_CONFLICT"
    assert caught.value.fix and "manually" in caught.value.fix
    assert (target.read_bytes() if target.exists() else None) == (b"customized" if mixed else None)
    assert _plan_seeds(tmp_path, {}, recorded, {}, [], locked=locked) == ()
    assert old.read_text() == "keep"
    old.rename(tmp_path / "saved")
    changes: dict[str, Content | None] = {}
    _plan_seeds(tmp_path, selected, recorded, changes, [], locked=locked)
    assert set(changes) == (set() if mixed else {dest})
    if mixed:
        assert target.read_bytes() == b"customized"


@pytest.fixture
def starter(tmp_path: Path) -> tuple[Path, list[InstalledBundle]]:
    root = tmp_path / "project"
    root.mkdir()
    update_config(root, presets={"docs": ["all"]}, agents=["codex"])
    bundle = tmp_path / "bundle"
    (bundle / "seed").mkdir(parents=True)
    (bundle / "seed/README.md").write_text("Original")
    (bundle / "bundle.toml").write_text("""schema = 1
name = "docs"
version = "0.1.0"
[[assets]]
id = "docs-skeleton"
kind = "document"
seeded = true
source = "seed"
target = "docs"
""")
    return root, [InstalledBundle("docs-content", "0.1.0", load_bundle(bundle))]


LEDGER = ".devkit/docs-skeleton.json"
ROOT = "docs/README.md"


def test_full_sync_records_only_actual_creations_and_migrates_known_hashes(
    starter: tuple[Path, list[InstalledBundle]],
) -> None:
    root, installed = starter
    ledger = root / LEDGER
    preview = sync_project(root, installed, dry_run=True).to_dict()
    assert {"path": LEDGER, "action": "create"} in preview["actions"]
    assert not ledger.exists()
    sync_project(root, installed)
    original = {ROOT: sha256(b"Original").hexdigest()}
    assert json.loads(ledger.read_bytes()) == original
    (root / ROOT).write_text("번역")
    (installed[0].bundle.root / "seed/README.md").write_text("Newer")
    ledger.unlink()
    sync_project(root, installed, locked=True)
    assert not ledger.exists()
    sync_project(root, installed)
    assert json.loads(ledger.read_bytes()) == original
    different = {ROOT: "0" * 64, "docs/other.md": "1" * 64}
    ledger.write_text(json.dumps(different))
    assert sync_project(root, installed).to_dict()["actions"] == []
    assert json.loads(ledger.read_bytes()) == different
    assert (root / ROOT).read_text() == "번역"
    (root / ROOT).unlink()
    sync_project(root, installed)
    assert json.loads(ledger.read_bytes()) == {**different, ROOT: sha256(b"Newer").hexdigest()}


def test_preexisting_guide_gets_no_invented_origin(starter: tuple[Path, list[InstalledBundle]]) -> None:
    root, installed = starter
    (root / ROOT).parent.mkdir()
    (root / ROOT).write_text("Original")
    sync_project(root, installed)
    sync_project(root, installed)
    assert not (root / LEDGER).exists()


@pytest.mark.parametrize("kind", ["directory", "symlink", "invalid", "duplicate", "escape"])
def test_unsafe_starter_ledger_stops_sync_before_writes(starter: tuple[Path, list[InstalledBundle]], kind: str) -> None:
    root, installed = starter
    ledger = root / LEDGER
    outside = root.parent / "other.json"
    outside.write_text("{}")
    if kind == "directory":
        ledger.mkdir()
    elif kind == "symlink":
        ledger.symlink_to(outside)
    elif kind == "duplicate":
        pair = f'"docs/a.md":"{"a" * 64}"'
        ledger.write_text("{" + pair + "," + pair + "}")
    elif kind == "escape":
        ledger.write_text(json.dumps({"docs/../other.md": "a" * 64}))
    else:
        ledger.write_text("bad ledger")
    with pytest.raises((ConflictError, UnsafeWorkspaceError)):
        sync_project(root, installed)
    assert not (root / ROOT).exists()
    assert not (root / ".devkit/installation.json").exists()
    assert outside.read_text() == "{}"
