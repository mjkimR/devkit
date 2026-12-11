"""The installation layouts: the workspace one keeps today's paths, the global one is rooted at the home directory."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.errors import UnsafeWorkspaceError
from devkit_dist.features.distribution.models.layout import GLOBAL_LAYOUT
from devkit_dist.features.distribution.services.installation import transaction, workspace
from devkit_dist.features.distribution.services.installation.workspace import (
    DEPLOYED,
    JOURNAL,
    LOCK,
    METADATA,
    OWNED_PREFIXES,
    WORKSPACE_LAYOUT,
    linked_components,
    owned_path,
    owned_prefix,
)
from devkit_dist.features.project.repositories.receipt import CONFIG_PATH, MANAGED_PATH, RECEIPT_PATH


def test_workspace_layout_keeps_the_workspace_paths() -> None:
    assert (WORKSPACE_LAYOUT.receipt, WORKSPACE_LAYOUT.config, WORKSPACE_LAYOUT.managed) == (
        RECEIPT_PATH,
        CONFIG_PATH,
        MANAGED_PATH,
    )
    assert (WORKSPACE_LAYOUT.journal, WORKSPACE_LAYOUT.lock, WORKSPACE_LAYOUT.deployed) == (JOURNAL, LOCK, DEPLOYED)
    assert OWNED_PREFIXES == (
        ".devkit/managed/",
        ".agents/agents/",
        ".agents/skills/",
        ".claude/agents/",
        ".claude/skills/",
        ".codex/agents/",
    )
    assert {"AGENTS.md", ".devkit/.gitignore", ".devkit/transient/seen-bundles.json", RECEIPT_PATH} <= METADATA


def test_global_layout_is_rooted_at_the_home_directory() -> None:
    assert GLOBAL_LAYOUT.receipt == ".config/devkit/installation.json"
    assert GLOBAL_LAYOUT.journal == ".config/devkit/transient/sync-journal.json"
    assert GLOBAL_LAYOUT.owned_prefixes == (
        ".config/devkit/managed/",
        ".agents/skills/",
        ".claude/agents/",
        ".claude/skills/",
        ".codex/agents/",
        ".gemini/config/agents/",
        ".gemini/config/skills/",
    )
    assert owned_prefix(".gemini/config/skills/a/SKILL.md", GLOBAL_LAYOUT) == ".gemini/config/skills/"
    assert owned_prefix(".gemini/config/skills/a/SKILL.md") is None
    assert owned_prefix(".agents/agents/a.md", GLOBAL_LAYOUT) is None


def test_owned_path_refuses_what_the_layout_does_not_own(tmp_path: Path) -> None:
    with pytest.raises(UnsafeWorkspaceError):
        owned_path(tmp_path, GLOBAL_LAYOUT.receipt, GLOBAL_LAYOUT)
    with pytest.raises(UnsafeWorkspaceError):
        owned_path(tmp_path, ".devkit/managed/x", GLOBAL_LAYOUT)
    assert owned_path(tmp_path, ".claude/skills/a/SKILL.md", GLOBAL_LAYOUT) == tmp_path / ".claude/skills/a/SKILL.md"


def test_linked_components_names_every_link(tmp_path: Path) -> None:
    (tmp_path / "real").mkdir()
    (tmp_path / ".config").symlink_to(tmp_path / "real")
    (tmp_path / ".claude/skills").mkdir(parents=True)
    (tmp_path / ".claude/skills/alpha").symlink_to(tmp_path / "real")
    names = [".config/devkit/installation.json", ".claude/skills/alpha/SKILL.md", ".claude/skills/beta/SKILL.md"]
    assert linked_components(tmp_path, names) == [".claude/skills/alpha", ".config"]
    assert workspace.linked_components(tmp_path, [".codex/agents/x.toml"]) == []


def test_global_transaction_journals_and_recovers_under_its_own_state(tmp_path: Path) -> None:
    from devkit_dist.features.distribution.models.content import Content

    with transaction.project_lock(tmp_path, layout=GLOBAL_LAYOUT):
        transaction.apply_changes(tmp_path, {".claude/skills/a/SKILL.md": Content(b"x", 0o644)}, GLOBAL_LAYOUT)
    assert (tmp_path / ".claude/skills/a/SKILL.md").read_bytes() == b"x"
    assert (tmp_path / ".config/devkit/transient/lock").exists()
    assert not (tmp_path / ".devkit").exists()
    assert not transaction.pending_journal(tmp_path, GLOBAL_LAYOUT)
    transaction.apply_changes(tmp_path, {".claude/skills/a/SKILL.md": None}, GLOBAL_LAYOUT)
    # The emptied asset directory goes; the host's skill directory, an owned prefix, stays.
    assert not (tmp_path / ".claude/skills/a").exists() and (tmp_path / ".claude/skills").is_dir()


def test_a_shared_global_lock_without_state_writes_nothing(tmp_path: Path) -> None:
    (tmp_path / ".config").mkdir()
    with transaction.project_lock(tmp_path, shared=True, layout=GLOBAL_LAYOUT):
        pass
    assert list((tmp_path / ".config").iterdir()) == []
