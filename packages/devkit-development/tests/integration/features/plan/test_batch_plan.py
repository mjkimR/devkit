"""AC-08: the batch plan, its roles and document targets, and the project-check warning; receipt-mode merge order."""

from __future__ import annotations

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.sync import sync_project

from .conftest import (
    FIXTURE,
    KERNEL,
    PROJECT_TABLE_NO_BATCH,
    git,
    init_repository,
    invoke,
    plan_dir,
    repository_state,
    write,
)


@pytest.fixture
def batch(repo):
    """A batch since the base commit: an owned path, an uncovered path, an ignored path, a changed indexed document
    and the current-context record."""
    base = git(repo, "rev-parse", "HEAD")
    write(repo, "src/engine/physics.py", "changed\n")
    write(
        repo,
        "docs/behavior/capabilities/core/CAP-CORE-engine.md",
        (repo / "docs/behavior/capabilities/core/CAP-CORE-engine.md").read_text() + "\nMore.\n",
    )
    git(repo, "commit", "-qam", "work")
    write(repo, "src/other.py", "uncommitted\n")
    write(repo, "assets/new.png", "untracked\n")
    write(repo, ".devkit/adaptive-dev.md", "# Current context\n")
    return base


@pytest.mark.contract(
    "CAP-DLV-adaptive-kernel#resolved-plan",
    "CAP-DLV-adaptive-kernel#uncovered-paths",
    "CAP-DLV-adaptive-kernel#repository-preservation",
)
def test_batch_lists_checks_roles_and_document_targets(repo, batch, run):
    before = repository_state(repo)

    outcome = run("--tier", "batch", "--base", batch)

    assert repository_state(repo) == before
    document = outcome.document
    assert document["changed"] == [
        ".devkit/adaptive-dev.md",
        "assets/new.png",
        "docs/behavior/capabilities/core/CAP-CORE-engine.md",
        "src/engine/physics.py",
        "src/other.py",
    ]
    assert [check["id"] for check in document["checks"]] == ["project-tests"]
    assert document["checks"][0]["env"]["DEVKIT_ADAPTIVE_BASE"] == batch
    assert document["checks"][0]["env"]["DEVKIT_ADAPTIVE_CHANGED"] == str(plan_dir(repo) / f"batch-{batch}.changed")
    reviewer, documenter = document["roles"]
    assert (reviewer["id"], reviewer["source"], reviewer["base"]) == ("reviewer", "kernel", "reviewer")
    assert reviewer["file"] == ".devkit/managed/development/adaptive/roles/reviewer.md"
    assert [(item["id"], item["extends"], item["file"]) for item in reviewer["overlays"]] == [
        ("project-reviewer", "reviewer", "roles/project-reviewer.md")
    ]
    assert (documenter["id"], documenter["base"], documenter["overlays"]) == ("documenter", "implementer", [])
    assert document["documents"] == [
        {
            "path": "src/engine/physics.py",
            "owners": [{"id": "CAP-CORE-engine", "path": "docs/behavior/capabilities/core/CAP-CORE-engine.md"}],
        }
    ]
    # assets/ is ignored, the changed document is indexed and the current-context record is never a target.
    assert document["uncovered"] == ["src/other.py"]
    assert document["document_index"] is True
    # A project batch check is configured: no warning.
    assert outcome.notice_codes() == []


@pytest.mark.contract("CAP-DLV-adaptive-kernel#resolved-plan", "CAP-DLV-adaptive-kernel#uncovered-paths")
def test_batch_text_output(repo, batch, run):
    lines = run("--tier", "batch", "--base", batch, text=True).stdout.splitlines()

    assert lines[0] == '[CHECK: project-tests tier=batch source=project paths=- timeout=600 argv="just test"]'
    assert lines[1].startswith(f"[ENV: project-tests DEVKIT_ADAPTIVE_BASE={batch} DEVKIT_ADAPTIVE_CHANGED=")
    assert lines[2:5] == [
        "[ROLE: reviewer source=kernel base=reviewer extends=- file=.devkit/managed/development/adaptive/roles/reviewer.md]",
        "[ROLE: project-reviewer source=project base=reviewer extends=reviewer file=roles/project-reviewer.md]",
        "[ROLE: documenter source=kernel base=implementer extends=- "
        "file=.devkit/managed/development/adaptive/roles/documenter.md]",
    ]
    assert lines[5] == (
        "[DOCUMENT: src/engine/physics.py owners=CAP-CORE-engine files=docs/behavior/capabilities/core/CAP-CORE-engine.md]"
    )
    assert lines[6] == "[UNCOVERED: src/other.py]"
    assert lines[7].startswith("[PLAN: tier=batch input=base task=- ")
    assert "checks=1 roles=3 documents=1 uncovered=1 document_index=yes]" in lines[7]
    assert len(lines) == 8


@pytest.mark.contract("CAP-DLV-adaptive-kernel#project-check-warning")
def test_batch_without_project_check_warns(repo, batch, run):
    write(repo, ".devkit/config.toml", PROJECT_TABLE_NO_BATCH)

    outcome = run("--tier", "batch", "--base", batch)

    assert outcome.document["checks"] == []
    assert outcome.notice_codes() == ["ADAPTIVE_PROJECT_CHECK_MISSING"]
    text = run("--tier", "batch", "--base", batch, text=True)
    assert "ADAPTIVE_PROJECT_CHECK_MISSING" in text.stderr
    run("--tier", "batch", "--base", batch, "--strict", expected=1)
    # Only the batch tier warns.
    assert run("--tier", "task", "--base", batch).notice_codes() == []


@pytest.mark.contract("CAP-DLV-adaptive-kernel#uncovered-paths")
def test_batch_paths_use_the_index_of_the_workspace(repo, run):
    document = run(
        "--tier", "batch", "--paths", "src/engine/a.py", "--paths", "src/x.py", "--paths", "assets/b.png"
    ).document
    assert [target["path"] for target in document["documents"]] == ["src/engine/a.py"]
    assert document["uncovered"] == ["src/x.py"]
    assert document["changed_file"] is None
    assert not plan_dir(repo).exists()


@pytest.mark.contract("CAP-DLV-adaptive-kernel#uncovered-paths")
def test_batch_deleted_documents_are_documents(repo, run):
    """A document removed in a commit or the worktree is still a document: neither an owner target, even when a
    current document's entrypoints name it, nor uncovered. A removed non-document path stays uncovered."""
    write(repo, "docs/adr/ADR-old.md", "---\nid: ADR-old\nstatus: accepted\n---\n\n# Old\n")
    write(repo, "specs/2026-01/20260101-old/spec.md", "---\nid: SPEC-old\nstatus: completed\n---\n\n# Old\n")
    write(repo, "docs/remarks/note.md", "remark\n")
    write(repo, "docs/.hidden.md", "---\nid: ADR-hidden\n---\n")
    write(
        repo,
        "docs/behavior/capabilities/core/CAP-CORE-index.md",
        "---\nid: CAP-CORE-index\nstatus: active\nentrypoints: [docs/adr/ADR-old.md]\n---\n\n# Index\n",
    )
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "documents")
    base = git(repo, "rev-parse", "HEAD")
    git(repo, "rm", "-q", "docs/adr/ADR-old.md", "src/old.py", "docs/remarks/note.md", "docs/.hidden.md")
    git(repo, "commit", "-qm", "remove")
    (repo / "specs/2026-01/20260101-old/spec.md").unlink()

    document = run("--tier", "batch", "--base", base).document

    assert document["changed"] == [
        "docs/.hidden.md",
        "docs/adr/ADR-old.md",
        "docs/remarks/note.md",
        "specs/2026-01/20260101-old/spec.md",
        "src/old.py",
    ]
    assert document["documents"] == []
    assert document["uncovered"] == ["docs/.hidden.md", "docs/remarks/note.md", "src/old.py"]


@pytest.mark.contract(
    "CAP-DLV-adaptive-kernel#unsynced-bundle-input",
    "CAP-DLV-adaptive-kernel#resolved-plan",
    "CAP-DLV-adaptive-kernel#project-check-warning",
)
def test_bundle_paths_read_no_project_and_are_byte_identical(tmp_path, monkeypatch):
    outside = tmp_path / "outside"
    outside.mkdir()
    monkeypatch.chdir(outside)
    arguments = (
        "--tier",
        "batch",
        "--bundle",
        str(FIXTURE),
        "--paths",
        "src/engine/physics.gd",
        "--paths",
        "assets/a.png",
        "--paths",
        ".devkit/adaptive-dev.md",
    )

    first, second = invoke(*arguments), invoke(*arguments)

    assert first.stdout == second.stdout
    document = first.document
    assert [check["id"] for check in document["checks"]] == ["headless-smoke"]
    assert document["checks"][0]["argv"] == ["python3", f"{FIXTURE}/scripts/smoke.py"]
    assert document["checks"][0]["env"] == {}
    assert [role["id"] for role in document["roles"]] == ["reviewer", "documenter"]
    assert [overlay["id"] for overlay in document["roles"][0]["overlays"]] == ["engine-reviewer"]
    assert document["roles"][0]["overlays"][0]["file"] == f"{FIXTURE}/roles/engine-reviewer.md"
    # No index: no owners, and every path no docs.ignore prefix covers is uncovered.
    assert document["document_index"] is False
    assert document["documents"] == []
    assert document["uncovered"] == ["src/engine/physics.gd"]
    # The bundle has no project table: the batch names no project verification.
    assert first.notice_codes() == ["ADAPTIVE_PROJECT_CHECK_MISSING"]
    assert list(outside.iterdir()) == []


@pytest.fixture
def synced(tmp_path):
    """A synced Git project selecting the kernel and the fixture domain bundle, plus a project batch check."""
    root = init_repository(tmp_path / "synced")
    installed = [
        InstalledBundle(f"pkg-{index}", "0.1.0", load_bundle(source)) for index, source in enumerate((KERNEL, FIXTURE))
    ]
    update_config(root, agents=["claude-code"], presets={item.bundle.name: ["core"] for item in installed})
    sync_project(root, installed)
    config = root / ".devkit/config.toml"
    config.write_text(
        config.read_text() + '\n[[tool.devkit-adaptive.checks.batch]]\nid = "project-tests"\nargv = ["just", "test"]\n'
    )
    write(root, "src/engine/physics.gd", "base\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "base")
    return root


@pytest.mark.contract("CAP-DLV-adaptive-kernel#resolved-plan", "CAP-DLV-adaptive-kernel#project-check-warning")
def test_receipt_mode_lists_bundle_checks_before_project_checks(synced):
    base = git(synced, "rev-parse", "HEAD")
    write(synced, "src/engine/physics.gd", "changed\n")

    outcome = invoke("--tier", "batch", "--base", base, root=synced)

    document = outcome.document
    assert [(check["id"], check["source"]) for check in document["checks"]] == [
        ("headless-smoke", "fixture-domain"),
        ("project-tests", "project"),
    ]
    assert document["checks"][0]["argv"] == ["python3", ".devkit/managed/fixture-domain/scripts/smoke.py"]
    assert [overlay["id"] for overlay in document["roles"][0]["overlays"]] == ["engine-reviewer"]
    assert outcome.notice_codes() == []
    task = invoke("--tier", "task", "--base", base, root=synced).document
    assert [check["id"] for check in task["checks"]] == ["engine-lint", "manual-uid-guard"]
