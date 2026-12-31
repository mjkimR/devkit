"""A previously selected skeleton cannot move a project implicitly."""

from pathlib import Path

import pytest
from devkit_dist.base.docs_layout import GUIDE_PATHS, render_guide
from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import ConflictError, ReceiptStaleError
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.inventory import Seed
from devkit_dist.features.distribution.usecases.sync import _plan_seeds, sync_project
from devkit_dist.features.project.repositories.receipt import RECEIPT_PATH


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
    recorded = {old_path}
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
    for name in GUIDE_PATHS:
        source = bundle / "guides" / name.removeprefix("docs/")
        source.parent.mkdir(parents=True)
        source.write_text("Original")
    (bundle / "bundle.toml").write_text("""schema = 1
name = "docs"
version = "0.1.0"
[[assets]]
id = "area-guides"
kind = "document"
source = "guides"
""")
    return root, [InstalledBundle("docs-content", "0.1.0", load_bundle(bundle))]


def test_guides_follow_installed_sources_without_a_ledger(starter: tuple[Path, list[InstalledBundle]]) -> None:
    root, installed = starter
    name = GUIDE_PATHS[0]
    guide = root / name
    guide.parent.mkdir(parents=True)
    guide.write_text("Original")
    notes = guide.with_name("LOCAL.md")
    notes.write_text("Local")
    overview = root / "docs/README.md"
    overview.write_text("Overview")
    sync_project(root, installed, dry_run=True)
    assert guide.read_text() == "Original"
    sync_project(root, installed)
    for path in GUIDE_PATHS:
        assert (root / path).read_bytes() == render_guide(path, b"Original")
    assert not (root / ".devkit/docs-skeleton.json").exists()
    sync_project(root, installed, locked=True)
    guide.unlink()
    with pytest.raises(ReceiptStaleError):
        sync_project(root, installed, locked=True)
    assert not guide.exists()
    sync_project(root, installed)
    assert guide.read_bytes() == render_guide(name, b"Original")
    (root / RECEIPT_PATH).unlink()
    (installed[0].bundle.root / "guides" / name.removeprefix("docs/")).write_text("New")
    sync_project(root, installed)
    assert guide.read_bytes() == render_guide(name, b"New")
    sync_project(root, installed, deselect=["docs"])
    assert guide.read_bytes() == render_guide(name, b"New")
    assert notes.read_text() == "Local"
    assert overview.read_text() == "Overview"


@pytest.mark.parametrize("kind", ["edited", "foreign", "sibling", "symlink", "directory", "override", "extra"])
def test_guide_conflicts_precede_any_write(starter: tuple[Path, list[InstalledBundle]], kind: str) -> None:
    root, installed = starter
    name = GUIDE_PATHS[-1]
    path = root / name
    path.parent.mkdir(parents=True)
    if kind == "edited":
        path.write_bytes(render_guide(name, b"Original") + b"Edited")
    elif kind == "foreign":
        path.write_bytes(b"Local")
    elif kind == "sibling":
        path.write_bytes(render_guide(GUIDE_PATHS[0], b"Original"))
    elif kind == "symlink":
        path.symlink_to("dangling")
    elif kind == "directory":
        path.mkdir()
    elif kind == "override":
        path = root / ".devkit/overrides/docs/guides" / name.removeprefix("docs/")
        path.parent.mkdir(parents=True)
        path.write_text("override")
    else:
        path = installed[0].bundle.root / "guides/README.md"
        path.write_text("extra")
    before = path.read_bytes() if path.is_file() else None
    with pytest.raises(ConflictError) as error:
        sync_project(root, installed)
    assert error.value.fix and "LOCAL.md" in error.value.fix
    assert not (root / GUIDE_PATHS[0]).exists()
    assert not (root / RECEIPT_PATH).exists()
    assert path.exists() or path.is_symlink()
    if before is not None:
        assert path.read_bytes() == before


@pytest.mark.parametrize("dest", [GUIDE_PATHS[0], GUIDE_PATHS[0].lower(), GUIDE_PATHS[0] + "/nested", "docs/behavior"])
def test_no_seed_can_claim_a_guide(starter: tuple[Path, list[InstalledBundle]], dest: str) -> None:
    root, installed = starter
    bundle = installed[0].bundle.root
    (bundle / "seed.md").write_text("Local")
    with (bundle / "bundle.toml").open("a") as manifest:
        manifest.write(f"""
[[assets]]
id = "other"
kind = "document"
seeded = true
source = "seed.md"
target = "{dest}"
""")
    with pytest.raises(ConflictError, match="overlap"):
        sync_project(root, [InstalledBundle("docs-content", "0.1.0", load_bundle(bundle))])
    assert not (root / "docs").exists()
