from __future__ import annotations

import hashlib
import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_dist.base.errors import ReceiptError
from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import BundleError, ConflictError, UnsafeWorkspaceError
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation import transaction
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.plan import plan_bundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.services.installation.workspace import JOURNAL
from devkit_dist.features.distribution.usecases.sync import RecoverProject, sync_project
from devkit_dist.features.project.repositories.receipt import RECEIPT_PATH
from distsupport.distribution import cli

MANIFEST = """schema = 1
name = "sdd"
version = "0.1.0"
[[assets]]
id = "guide"
kind = "instruction"
source = "guide.md"
[[assets]]
id = "docs-readme"
kind = "document"
seeded = true
source = "seed/README.md"
target = "docs/README.md"
[[assets]]
id = "docs-tree"
kind = "document"
seeded = true
source = "seed/tree"
target = "docs/spec"
[[assets]]
id = "reference"
kind = "document"
source = "reference.md"
[presets.guide-only]
assets = ["guide"]
"""


def write_source(root: Path, manifest: str = MANIFEST) -> Path:
    (root / "seed/tree/usecases").mkdir(parents=True)
    (root / "guide.md").write_text("---\nname: guide\ndescription: Guide.\n---\n# Guide\n")
    (root / "reference.md").write_text("# Reference\n")
    (root / "seed/README.md").write_text("# Docs\n")
    (root / "seed/tree/glossary.md").write_text("# Glossary\n")
    (root / "seed/tree/usecases/README.md").write_text("# Use Cases\n")
    script = root / "seed/tree/check.sh"
    script.write_text("#!/bin/sh\n")
    script.chmod(0o755)
    (root / "bundle.toml").write_text(manifest)
    return root


@pytest.fixture
def installed(tmp_path: Path) -> list[InstalledBundle]:
    return [InstalledBundle("sdd-content", "0.1.0", load_bundle(write_source(tmp_path / "source")))]


@pytest.fixture
def target(tmp_path: Path) -> Path:
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets={"sdd": ["all"]}, agents=["codex"])
    return root


def manifest_with(asset: str) -> str:
    return f"""schema = 1
name = "sdd"
version = "0.1.0"
[[assets]]
id = "guide"
kind = "instruction"
source = "guide.md"
{asset}
"""


@pytest.mark.parametrize(
    ("asset", "message"),
    [
        (
            '[[assets]]\nid = "x"\nkind = "instruction"\nseeded = true\nsource = "guide.md"\ntarget = "a.md"',
            "only document",
        ),
        ('[[assets]]\nid = "x"\nkind = "document"\nseeded = true\nsource = "reference.md"', "target is required"),
        ('[[assets]]\nid = "x"\nkind = "document"\nsource = "reference.md"\ntarget = "a.md"', "target is required"),
        (
            '[[assets]]\nid = "x"\nkind = "document"\nseeded = "yes"\nsource = "reference.md"\ntarget = "a.md"',
            "boolean",
        ),
        (
            '[[assets]]\nid = "x"\nkind = "document"\nseeded = true\ntarget = "a.md"\n[assets.variants]\ncodex = "reference.md"',
            "single source",
        ),
        (
            '[[assets]]\nid = "x"\nkind = "document"\nseeded = true\nsource = "reference.md"\ntarget = "../a.md"',
            "unsafe",
        ),
        ('[[assets]]\nid = "x"\nkind = "document"\nseeded = true\nsource = "reference.md"\ntarget = "/a.md"', "unsafe"),
        (
            '[[assets]]\nid = "x"\nkind = "document"\nseeded = true\nsource = "reference.md"\ntarget = "docs//a.md"',
            "unsafe",
        ),
        (
            '[[assets]]\nid = "x"\nkind = "document"\nseeded = true\nsource = "reference.md"\ntarget = ".devkit/a.md"',
            "may not",
        ),
        (
            '[[assets]]\nid = "x"\nkind = "document"\nseeded = true\nsource = "reference.md"\ntarget = ".git/hooks/x"',
            "may not",
        ),
        (
            '[[assets]]\nid = "x"\nkind = "document"\nseeded = true\nsource = "reference.md"\ntarget = ".claude/a.md"',
            "may not",
        ),
        (
            '[[assets]]\nid = "x"\nkind = "document"\nseeded = true\nsource = "reference.md"\ntarget = "AGENTS.md"',
            "may not",
        ),
    ],
)
def test_manifest_rejects_invalid_seeded_assets(tmp_path: Path, asset: str, message: str) -> None:
    root = write_source(tmp_path / "source", manifest_with(asset))
    with pytest.raises(BundleError, match=message):
        load_bundle(root)


def test_manifest_accepts_seeded_document(installed: list[InstalledBundle]) -> None:
    by_id = {asset.id: asset for asset in installed[0].bundle.assets}
    assert (by_id["docs-readme"].seeded, by_id["docs-readme"].target) == (True, "docs/README.md")
    assert (by_id["reference"].seeded, by_id["reference"].target) == (False, None)
    plan = plan_bundle(installed[0].bundle).to_dict()
    assert [item["destination"] for item in plan["seeded"]] == [
        "docs/README.md",
        "docs/spec/check.sh",
        "docs/spec/glossary.md",
        "docs/spec/usecases/README.md",
    ]
    assert all(not item["destination"].startswith("docs/") for item in plan["files"])
    assert any(item["destination"] == ".devkit/managed/sdd/reference.md" for item in plan["files"])


@pytest.mark.contract("CAP-DIST-workspace-ownership#seeded-files-write-once-scaffolding")
def test_seeded_files_are_written_once_and_then_project_owned(installed: list[InstalledBundle], target: Path) -> None:
    first = sync_project(target, installed).to_dict()
    seeds = {a["path"] for a in first["actions"] if a["action"] == "seed"}
    assert seeds == {
        ".devkit/.gitignore",
        "docs/README.md",
        "docs/spec/check.sh",
        "docs/spec/glossary.md",
        "docs/spec/usecases/README.md",
    }
    assert (target / "docs/README.md").read_text() == "# Docs\n"
    assert (target / "docs/spec/check.sh").stat().st_mode & 0o777 == 0o755
    receipt = json.loads((target / RECEIPT_PATH).read_text())
    assert not any(name.startswith("docs/") for name in receipt["files"])
    assert ".devkit/managed/sdd/reference.md" in receipt["files"]
    for entry in receipt["seeded"]:
        assert entry.pop("baseline_sha256") == hashlib.sha256((target / entry["path"]).read_bytes()).hexdigest()
    assert receipt["seeded"] == [
        {"bundle": "sdd", "id": "docs-readme", "path": "docs/README.md"},
        {"bundle": "sdd", "id": "docs-tree", "path": "docs/spec/check.sh"},
        {"bundle": "sdd", "id": "docs-tree", "path": "docs/spec/glossary.md"},
        {"bundle": "sdd", "id": "docs-tree", "path": "docs/spec/usecases/README.md"},
    ]
    seeded_asset = next(a for a in receipt["assets"] if a["id"] == "docs-tree")
    assert seeded_asset["paths"] == [] and len(seeded_asset["seeded"]) == 3
    receipt_bytes = (target / RECEIPT_PATH).read_bytes()

    # Second sync: nothing to do, receipt bytes preserved.
    assert sync_project(target, installed).to_dict()["actions"] == []
    assert (target / RECEIPT_PATH).read_bytes() == receipt_bytes

    # A hand edit survives; an upstream change does nothing.
    (target / "docs/README.md").write_text("# My docs\n")
    (installed[0].bundle.root / "seed/README.md").write_text("# Upstream v2\n")
    newer = [InstalledBundle("sdd-content", "0.2.0", load_bundle(installed[0].bundle.root))]
    result = sync_project(target, newer).to_dict()
    assert not any(a["path"].startswith("docs/") for a in result["actions"])
    assert (target / "docs/README.md").read_text() == "# My docs\n"

    # A deleted seeded file is seeded again (the asset is still selected).
    (target / "docs/spec/glossary.md").unlink()
    assert sync_project(target, newer).to_dict()["actions"] == [{"path": "docs/spec/glossary.md", "action": "seed"}]

    # Deselecting leaves every seeded file in place and drops the record.
    sync_project(target, [], deselect=["sdd"])
    assert (target / "docs/README.md").read_text() == "# My docs\n"
    assert (target / "docs/spec/usecases/README.md").exists()
    assert "seeded" not in json.loads((target / RECEIPT_PATH).read_text())
    assert not (target / ".devkit/managed/sdd/reference.md").exists()


@pytest.mark.contract("CAP-DIST-workspace-ownership#seeded-files-write-once-scaffolding")
def test_existing_target_is_not_a_collision(installed: list[InstalledBundle], target: Path) -> None:
    (target / "docs").mkdir()
    (target / "docs/README.md").write_text("# Existing\n")
    result = sync_project(target, installed).to_dict()
    assert "docs/README.md" not in {a["path"] for a in result["actions"]}
    assert (target / "docs/README.md").read_text() == "# Existing\n"
    entry = json.loads((target / RECEIPT_PATH).read_text())["seeded"][0]
    assert entry == {"bundle": "sdd", "id": "docs-readme", "path": "docs/README.md"}


def test_seed_baseline_changes_only_on_creation(installed: list[InstalledBundle], target: Path) -> None:
    sync_project(target, installed)
    receipt = target / RECEIPT_PATH
    original = receipt.read_bytes()
    readme = target / "docs/README.md"
    readme.write_text("# Local edit\n")
    upstream = installed[0].bundle.root / "seed/README.md"
    upstream.write_bytes(b"# New version\r\n")
    sync_project(target, installed)
    assert receipt.read_bytes() == original
    readme.unlink()
    sync_project(target, installed, locked=True)
    assert receipt.read_bytes() == original and not readme.exists()
    sync_project(target, installed)
    assert readme.read_bytes() == upstream.read_bytes()
    assert (
        json.loads(receipt.read_bytes())["seeded"][0]["baseline_sha256"]
        == hashlib.sha256(readme.read_bytes()).hexdigest()
    )


def test_legacy_seeds_keep_unknown_baseline(installed: list[InstalledBundle], target: Path) -> None:
    sync_project(target, installed)
    receipt = target / RECEIPT_PATH
    data = json.loads(receipt.read_bytes())
    for entry in data["seeded"]:
        del entry["baseline_sha256"]
    receipt.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    sync_project(target, installed, locked=True)
    sync_project(target, installed)
    assert json.loads(receipt.read_bytes())["seeded"] == data["seeded"]


@pytest.mark.contract("CAP-DIST-sync-and-transactions#pre-flight")
def test_dry_run_and_check_list_pending_seeds_without_writing(
    installed: list[InstalledBundle], target: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    planned = sync_project(target, installed, dry_run=True).to_dict()
    assert {"path": "docs/README.md", "action": "seed"} in planned["actions"]
    assert not (target / "docs").exists()
    assert not (target / RECEIPT_PATH).exists()

    @contextmanager
    def found():
        yield installed

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", found)
    runner = CliRunner()
    assert runner.invoke(cli, ["sync", "--workspace-root", str(target), "--check"]).exit_code == 1
    assert runner.invoke(cli, ["sync", "--workspace-root", str(target)]).exit_code == 0
    (target / "docs/README.md").write_text("edited\n")
    assert runner.invoke(cli, ["sync", "--workspace-root", str(target), "--check"]).exit_code == 0
    listed = json.loads(runner.invoke(cli, ["status", "--bundles", "--workspace-root", str(target)]).output)
    assert listed["seeded"] == json.loads((target / RECEIPT_PATH).read_bytes())["seeded"]
    assert listed["seeded"][0]["baseline_sha256"] == hashlib.sha256(b"# Docs\n").hexdigest()


def test_seeded_target_collision_between_bundles(tmp_path: Path, target: Path) -> None:
    first = write_source(tmp_path / "a")
    second = write_source(
        tmp_path / "b",
        """schema = 1
name = "other"
version = "0.1.0"
[[assets]]
id = "readme"
kind = "document"
seeded = true
source = "seed/README.md"
target = "docs/README.md"
""",
    )
    installed = [
        InstalledBundle("other-content", "0.1.0", load_bundle(second)),
        InstalledBundle("sdd-content", "0.1.0", load_bundle(first)),
    ]
    update_config(target, presets={"sdd": ["all"], "other": ["all"]})
    with pytest.raises(ConflictError, match=r"seeded target collision: docs/README\.md"):
        sync_project(target, installed)
    assert not (target / "docs").exists()


@pytest.mark.contract("CAP-DIST-workspace-ownership#seeded-files-write-once-scaffolding")
def test_seeded_target_blocked_by_directory_or_symlink(installed: list[InstalledBundle], target: Path) -> None:
    (target / "docs/README.md").mkdir(parents=True)
    with pytest.raises(UnsafeWorkspaceError, match=r"nonregular deployment path: docs/README\.md"):
        sync_project(target, installed)
    (target / "docs/README.md").rmdir()
    (target / "elsewhere.md").write_text("x\n")
    (target / "docs/README.md").symlink_to(target / "elsewhere.md")
    with pytest.raises(UnsafeWorkspaceError, match=r"deployment symlink: docs/README\.md"):
        sync_project(target, installed)
    assert not (target / RECEIPT_PATH).exists()


def test_a_seeded_path_the_project_replaced_is_left_alone(installed: list[InstalledBundle], target: Path) -> None:
    from devkit_dist.features.distribution.usecases.status import get_project_status

    sync_project(target, installed)
    receipt = (target / RECEIPT_PATH).read_bytes()
    (target / "shared.md").write_text("# Shared\n")
    (target / "docs/README.md").unlink()
    (target / "docs/README.md").symlink_to(target / "shared.md")
    (target / "docs/spec/glossary.md").unlink()
    (target / "docs/spec/glossary.md").mkdir()
    (target / "docs/spec/check.sh").unlink()
    (target / "docs/spec/check.sh").symlink_to(target / "missing.sh")  # dangling

    assert sync_project(target, installed).actions == []
    assert sync_project(target, installed, locked=True).actions == []
    assert (target / "docs/README.md").is_symlink() and (target / "docs/spec/glossary.md").is_dir()
    assert (target / RECEIPT_PATH).read_bytes() == receipt
    status = get_project_status(target, installed)
    assert status.errors == [] and all(entry.present for entry in status.seeded)


def test_sync_locked_never_writes_a_deleted_seeded_file(installed: list[InstalledBundle], target: Path) -> None:
    sync_project(target, installed)
    receipt = (target / RECEIPT_PATH).read_bytes()
    (target / "docs/spec/glossary.md").unlink()
    (target / ".devkit/managed/sdd/reference.md").unlink()
    restored = sync_project(target, installed, locked=True)
    assert [(item.path, item.action) for item in restored.actions] == [(".devkit/managed/sdd/reference.md", "create")]
    assert not (target / "docs/spec/glossary.md").exists() and (target / RECEIPT_PATH).read_bytes() == receipt
    # A plain sync still seeds it again while its asset is selected.
    assert [(item.path, item.action) for item in sync_project(target, installed).actions] == [
        ("docs/spec/glossary.md", "seed")
    ]


def test_seed_writes_are_journaled_and_rolled_back(
    installed: list[InstalledBundle], target: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = transaction.atomic_write
    failed = False

    def fail_once(root: Path, name: str, content: Content | None) -> None:
        nonlocal failed
        if name == RECEIPT_PATH and not failed:
            failed = True
            raise OSError("write failure")
        original(root, name, content)

    monkeypatch.setattr(transaction, "atomic_write", fail_once)
    with pytest.raises(OSError, match="write failure"):
        sync_project(target, installed)
    assert not (target / "docs/README.md").exists()
    assert not (target / "docs/spec/glossary.md").exists()
    assert not (target / JOURNAL).exists()
    monkeypatch.setattr(transaction, "atomic_write", original)
    assert RecoverProject().execute(target) == 0
    sync_project(target, installed)
    assert (target / "docs/README.md").exists()


@pytest.mark.contract("CAP-DIST-sync-and-transactions#directory-pruning")
def test_rollback_removes_the_directories_a_failed_transaction_created(
    installed: list[InstalledBundle], target: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (target / "docs").mkdir()
    (target / "docs/ours.md").write_text("project file\n")
    original = transaction.atomic_write

    def interrupt(root: Path, name: str, content: Content | None) -> None:
        original(root, name, content)
        if name == "docs/spec/usecases/README.md":
            raise SystemExit("simulated process interruption")

    monkeypatch.setattr(transaction, "atomic_write", interrupt)
    with pytest.raises(SystemExit):
        sync_project(target, installed)
    monkeypatch.setattr(transaction, "atomic_write", original)
    assert (target / "docs/spec/usecases/README.md").exists() and (target / JOURNAL).exists()
    assert RecoverProject().execute(target) > 0
    # The project's own docs/ stays; docs/spec/ and .devkit/managed/, created by the transaction, are gone.
    assert sorted(path.name for path in (target / "docs").iterdir()) == ["ours.md"]
    assert not (target / ".devkit/managed").exists()

    failed = False

    def fail_once(root: Path, name: str, content: Content | None) -> None:
        nonlocal failed
        if name == RECEIPT_PATH and not failed:
            failed = True
            raise OSError("write failure")
        original(root, name, content)

    monkeypatch.setattr(transaction, "atomic_write", fail_once)
    with pytest.raises(OSError, match="write failure"):
        sync_project(target, installed)
    assert sorted(path.name for path in (target / "docs").iterdir()) == ["ours.md"]
    assert not (target / JOURNAL).exists()


def test_seeded_document_is_not_bundle_context(installed: list[InstalledBundle], target: Path) -> None:
    from devkit_dist.features.distribution.usecases.context import GetContext

    sync_project(target, installed)
    context = GetContext().execute(target, "sdd").to_dict()
    assert [item["path"].rsplit("/", 1)[-1] for item in context["instructions"]] == ["guide.md"]


@pytest.mark.parametrize(
    "entry",
    [
        "x",
        {"bundle": "sdd", "id": "docs-readme"},
        {"bundle": "Bad", "id": "docs-readme", "path": "docs/README.md"},
        {"bundle": "sdd", "id": "docs-readme", "path": "docs/README.md", "baseline_sha256": "bad"},
        {"bundle": "sdd", "id": "docs-readme", "path": "docs/README.md", "baseline_sha256": None},
        {"bundle": "sdd", "id": "docs-readme", "path": "../README.md"},
        {"bundle": "sdd", "id": "docs-readme", "path": ".devkit/managed/x"},
    ],
)
def test_receipt_rejects_invalid_seeded_records(installed: list[InstalledBundle], target: Path, entry: object) -> None:
    sync_project(target, installed)
    receipt = json.loads((target / RECEIPT_PATH).read_text())
    receipt["seeded"] = [entry]
    (target / RECEIPT_PATH).write_text(json.dumps(receipt))
    with pytest.raises(ReceiptError, match=r"seeded|may not"):
        read_receipt(target)


def _gitignore_actions(result: dict) -> list[str]:
    return [item["action"] for item in result["actions"] if item["path"] == ".devkit/.gitignore"]


@pytest.mark.contract("CAP-DIST-workspace-ownership#git-policy")
def test_devkit_gitignore_preserves_project_rules_and_manages_local_config(tmp_path: Path) -> None:
    gitignore = tmp_path / ".devkit/.gitignore"
    assert _gitignore_actions(sync_project(tmp_path, [], dry_run=True).to_dict()) == ["seed"]
    assert not gitignore.exists()

    sync_project(tmp_path, [])
    assert [line for line in gitignore.read_text().splitlines() if not line.startswith("#")] == [
        "/managed/",
        "/transient/",
        "/config.local.toml",
    ]
    receipt = read_receipt(tmp_path)
    assert receipt is None or ".devkit/.gitignore" not in receipt.file_records
    assert sync_project(tmp_path, []).to_dict()["actions"] == []

    gitignore.write_text("/transient/\n")  # a project edit is kept
    assert _gitignore_actions(sync_project(tmp_path, []).to_dict()) == ["update"]
    assert gitignore.read_text() == "/transient/\n/config.local.toml\n"
    assert sync_project(tmp_path, []).to_dict()["actions"] == []

    gitignore.unlink()  # a deleted one is seeded again
    assert sync_project(tmp_path, []).to_dict()["actions"] == [{"path": ".devkit/.gitignore", "action": "seed"}]


def test_a_deleted_seed_under_a_symlinked_directory_is_left_missing(
    installed: list[InstalledBundle], target: Path, tmp_path: Path
) -> None:
    sync_project(target, installed)
    shared = tmp_path / "shared-spec"
    (target / "docs/spec").rename(shared)
    (target / "docs/spec").symlink_to(shared)
    (shared / "glossary.md").unlink()
    assert sync_project(target, installed).actions == []
    assert sync_project(target, installed, locked=True).actions == []
    assert not (shared / "glossary.md").exists()


def test_devkit_gitignore_that_is_not_utf8_is_kept_byte_for_byte(tmp_path: Path) -> None:
    gitignore = tmp_path / ".devkit/.gitignore"
    gitignore.parent.mkdir()
    gitignore.write_bytes(b"# caf\xe9\n/transient/")
    assert _gitignore_actions(sync_project(tmp_path, []).to_dict()) == ["update"]
    assert gitignore.read_bytes() == b"# caf\xe9\n/transient/\n/config.local.toml\n"
    assert sync_project(tmp_path, []).to_dict()["actions"] == []
