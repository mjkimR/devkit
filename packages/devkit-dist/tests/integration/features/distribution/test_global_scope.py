"""The user-global installation (CAP-DIST-global-scope): ``devkit sync|add|remove|status --global``.

The home directory is the isolated one of the ``distsupport.global_home`` plugin (``global_home``).
"""

from __future__ import annotations

import json
import os
import tomllib
from contextlib import contextmanager
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import PackageError
from devkit_dist.features.distribution.models.layout import GLOBAL_LAYOUT
from devkit_dist.features.distribution.services.installation import transaction
from devkit_dist.features.distribution.services.installation.discovery import Discovered, InstalledBundle
from devkit_dist.features.distribution.usecases import global_sync
from distsupport.distribution import cli, write_bundle

SKILL = "---\nname: {name}\ndescription: A standalone skill.\n---\nBody of {name}.\n"
CONTRACT = """---
role: helper
title: Helper
description: Helps anywhere.
hosts:
  claude-code: native
  codex: native
  antigravity: native
---
Helper prompt.
"""
MANIFEST = """schema = 1
name = "personal"
version = "{version}"
default_preset = "mine"
[[assets]]
id = "alpha"
kind = "skill"
source = "skills/alpha"
global_eligible = true
[[assets]]
id = "beta"
kind = "skill"
source = "skills/beta"
[[assets]]
id = "helper"
kind = "subagent"
source = "subagents/helper.md"
global_eligible = true
[[assets]]
id = "notes"
kind = "document"
source = "docs/notes.md"
[[assets]]
id = "seed"
kind = "document"
source = "docs/seed.md"
seeded = true
target = "docs/seed.md"
[[assets]]
id = "guide"
kind = "instruction"
source = "guide.md"
[presets.mine]
assets = ["alpha", "helper", "notes"]
[presets.plain]
assets = ["beta"]
[presets.seeded]
assets = ["seed"]
[presets.full]
assets = ["alpha", "guide"]
"""
FILES = {
    "skills/alpha/SKILL.md": SKILL.format(name="alpha"),
    "skills/beta/SKILL.md": SKILL.format(name="beta"),
    "subagents/helper.md": CONTRACT,
    "docs/notes.md": "Notes.\n",
    "docs/seed.md": "Seed.\n",
    "guide.md": "---\nname: guide\ndescription: Read first.\n---\nBody.\n",
}
AUTO = """schema = 1
name = "auto"
version = "0.1.0"
default_preset = "mine"
auto_select = true
[[assets]]
id = "gamma"
kind = "skill"
source = "skills/gamma"
global_eligible = true
[presets.mine]
assets = ["gamma"]
"""
DESTINATIONS = (
    ".claude/skills/alpha/SKILL.md",
    ".agents/skills/alpha/SKILL.md",
    ".gemini/config/skills/alpha/SKILL.md",
    ".claude/agents/helper.md",
    ".codex/agents/helper.toml",
    ".gemini/config/agents/helper.md",
)
CONFIG = GLOBAL_LAYOUT.config
RECEIPT = GLOBAL_LAYOUT.receipt


@pytest.fixture
def bundles(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[InstalledBundle]:
    found = [
        write_bundle(tmp_path / "personal", MANIFEST.format(version="0.1.0"), FILES, package="personal-content"),
        write_bundle(
            tmp_path / "auto", AUTO, {"skills/gamma/SKILL.md": SKILL.format(name="gamma")}, package="auto-content"
        ),
    ]

    @contextmanager
    def discovered():
        yield found

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", discovered)
    return found


@pytest.fixture
def cwd(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A working directory that is no devkit workspace; global commands must leave it alone."""
    path = tmp_path / "elsewhere"
    path.mkdir()
    monkeypatch.chdir(path)
    return path


def run(*args: str) -> Result:
    return CliRunner().invoke(cli, list(args))


def configure(home: Path, text: str) -> None:
    (home / CONFIG).parent.mkdir(parents=True, exist_ok=True)
    (home / CONFIG).write_text(text)


def error(result: Result) -> dict:
    """The error's fields with its advisory's (``fix``, ``target_files``, ``details``) on one level."""
    return flat(json.loads(result.output)["error"])


def flat(entry: dict) -> dict:
    return {**entry, **entry.get("advisory", {})}


def files_under(path: Path) -> set[str]:
    return {item.relative_to(path).as_posix() for item in path.rglob("*") if item.is_file()}


def test_sync_deploys_eligible_assets_to_every_host(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    result = run("sync", "--global")
    assert result.exit_code == 0, result.output
    for name in DESTINATIONS:
        assert (global_home / name).is_file(), name
    assert (global_home / ".config/devkit/managed/personal/docs/notes.md").is_file()
    assert (global_home / ".config/devkit/managed/personal/subagents/helper.md").is_file()
    receipt = json.loads((global_home / RECEIPT).read_text())
    assert set(DESTINATIONS) <= set(receipt["files"])
    assert all(not name.startswith("/") for name in receipt["files"])
    assert not (tmp_path / "xdg").exists() and list(cwd.iterdir()) == []
    assert not any(path.name == "AGENTS.md" for path in global_home.rglob("*"))
    assert not (global_home / ".agents/agents").exists()

    configure(global_home, 'schema = 1\nagents = ["claude-code"]\n[presets]\npersonal = "mine"\n')
    assert run("sync", "--global").exit_code == 0
    assert (global_home / ".claude/skills/alpha/SKILL.md").is_file()
    assert not (global_home / ".agents/skills/alpha").exists()
    assert not (global_home / ".codex/agents/helper.toml").exists()
    assert not (global_home / ".gemini/config/agents/helper.md").exists()
    assert (global_home / ".gemini/config/skills").is_dir()  # a host directory is never pruned


@pytest.mark.parametrize(
    "args",
    [
        ("sync", "--global", "--workspace-root", "."),
        ("sync", "--global", "--locked"),
        ("add", "--global", "--workspace-root", ".", "personal"),
        ("remove", "--global", "--workspace-root", ".", "personal"),
        ("status", "--global", "--workspace-root", "."),
    ],
)
def test_global_refuses_incompatible_flags(
    args: tuple[str, ...], bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    result = run(*args, "--format", "json") if args[0] != "status" else run(*args)
    assert result.exit_code == 2, result.output
    payload = error(result)
    assert payload["code"] == "ARGUMENT_INVALID"
    assert "--global" in payload["target_files"]
    assert list(global_home.iterdir()) == [] and list(cwd.iterdir()) == []


@pytest.mark.parametrize(
    ("selection", "refused"),
    [
        ("personal:plain", "personal:beta (global_eligible is not set)"),
        ("personal:seeded", "personal:seed (seeded document)"),
        ("personal:full", "personal:guide (instruction assets are never installed globally)"),
    ],
)
def test_ineligible_selections_are_refused_before_any_write(
    selection: str, refused: str, bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    result = run("add", "--global", selection, "--format", "json")
    assert result.exit_code == 2, result.output
    payload = error(result)
    assert payload["code"] == "GLOBAL_ASSET_INELIGIBLE"
    assert refused in payload["details"]
    assert list(global_home.iterdir()) == []

    configure(global_home, f'schema = 1\n[presets]\npersonal = "{selection.split(":")[1]}"\n')
    before = (global_home / CONFIG).read_bytes()
    result = run("sync", "--global", "--format", "json")
    assert error(result)["code"] == "GLOBAL_ASSET_INELIGIBLE"
    assert (global_home / CONFIG).read_bytes() == before
    assert files_under(global_home) == {CONFIG}


def test_a_skill_receiving_the_context_prerequisite_is_refused(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "full"\n')
    details = error(run("sync", "--global", "--format", "json"))["details"]
    assert any(item.startswith("personal:alpha (it would receive the context prerequisite") for item in details)


def test_selection_is_explicit_and_carries_no_workspace_content(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    result = run("sync", "--global", "--format", "json")
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert set(data["selection"]["presets"]) == {"personal"}
    assert not (global_home / ".claude/skills/gamma").exists()
    codes = {notice["code"] for notice in data["notices"]}
    assert not codes & {"BUNDLE_AUTO_SELECTED", "BUNDLE_UNSELECTED", "PROJECTION_NOT_IGNORED"}
    assert not (global_home / ".git").exists()


def test_unknown_global_tables_are_refused(bundles: list[InstalledBundle], global_home: Path, cwd: Path) -> None:
    configure(global_home, 'schema = 1\nguidance_block = false\n[presets]\npersonal = "mine"\n')
    for args in (("sync", "--global", "--format", "json"), ("status", "--global")):
        result = run(*args)
        assert result.exit_code == 2, result.output
        payload = error(result)
        assert payload["code"] == "CONFIG_INVALID" and "guidance_block" in payload["message"]


def test_add_and_remove_maintain_the_global_selection(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    assert run("add", "--global", "personal", "--dry-run").exit_code == 0
    assert list(global_home.iterdir()) == []
    result = run("add", "--global", "personal")
    assert result.exit_code == 0, result.output
    assert tomllib.loads((global_home / CONFIG).read_text()) == {"schema": 1, "presets": {"personal": "mine"}}
    (global_home / ".claude/skills/unrelated").mkdir()
    before = (global_home / CONFIG).read_bytes()
    assert run("remove", "--global", "personal", "--dry-run").exit_code == 0
    assert (global_home / ".claude/skills/alpha/SKILL.md").is_file()
    assert (global_home / CONFIG).read_bytes() == before
    result = run("remove", "--global", "personal")
    assert result.exit_code == 0, result.output
    assert tomllib.loads((global_home / CONFIG).read_text()) == {"schema": 1, "presets": {}}
    for name in DESTINATIONS:
        assert not (global_home / name).exists(), name
    assert not (global_home / ".claude/skills/alpha").exists()
    assert (global_home / ".claude/skills/unrelated").is_dir() and (global_home / ".claude/agents").is_dir()
    assert not (global_home / ".config/devkit/managed/personal").exists()
    result = run("remove", "--global", "personal", "--format", "json")
    assert error(result)["code"] == "SELECTION_INVALID"
    assert error(result)["fix"] == "devkit status --global --bundles"


def test_ownership_conflicts_offer_only_global_fixes(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    (global_home / ".claude/skills/alpha").mkdir(parents=True)
    (global_home / ".claude/skills/alpha/SKILL.md").write_text("mine\n")
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    result = run("sync", "--global", "--format", "json")
    assert result.exit_code == 2
    payload = error(result)
    assert payload["code"] == "SYNC_CONFLICT" and "unowned destinations" in payload["message"]
    assert not (global_home / RECEIPT).exists()

    (global_home / ".claude/skills/alpha/SKILL.md").unlink()
    assert run("sync", "--global").exit_code == 0
    edited = global_home / ".claude/skills/alpha/SKILL.md"
    edited.write_text("edited\n")
    payload = error(run("sync", "--global", "--format", "json"))
    assert payload["code"] == "SYNC_CONFLICT" and "edited" in payload["message"]
    assert "devkit sync --global" in payload["fix"] and "override" not in payload["fix"]
    assert "uv run" not in json.dumps(payload)

    configure(global_home, "schema = 1\n[presets]\n")
    result = run("sync", "--global", "--format", "json")
    assert result.exit_code == 0, result.output
    assert "ORPHAN_LEFT" in {notice["code"] for notice in json.loads(result.output)["notices"]}
    assert edited.read_text() == "edited\n"


def test_symbolic_links_below_home_stop_the_sync(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path, tmp_path: Path
) -> None:
    elsewhere = tmp_path / "dotfiles"
    (elsewhere / "devkit").mkdir(parents=True)
    (elsewhere / "devkit/config.toml").write_text('schema = 1\n[presets]\npersonal = "mine"\n')
    (global_home / ".config").symlink_to(elsewhere)
    (global_home / ".claude/skills").mkdir(parents=True)
    (global_home / ".claude/skills/alpha").symlink_to(tmp_path / "legacy-alpha")
    result = run("sync", "--global", "--format", "json")
    assert result.exit_code == 2
    payload = error(result)
    assert payload["code"] == "WORKSPACE_UNSAFE"
    assert set(payload["target_files"]) == {"~/.config", "~/.claude/skills/alpha"}
    assert (global_home / ".config").is_symlink() and (global_home / ".claude/skills/alpha").is_symlink()
    assert files_under(elsewhere) == {"devkit/config.toml"}

    (global_home / ".config").unlink()
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    payload = error(run("sync", "--global", "--format", "json"))
    assert payload["code"] == "WORKSPACE_UNSAFE" and payload["target_files"] == ["~/.claude/skills/alpha"]
    assert not (global_home / RECEIPT).exists()


def test_transactions_check_and_recover(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    before = files_under(global_home)
    check = run("sync", "--global", "--check", "--format", "json")
    assert check.exit_code == 1
    assert flat(json.loads(check.output)["errors"][0])["fix"] == "devkit sync --global"
    assert run("sync", "--global", "--dry-run").exit_code == 0
    assert files_under(global_home) == before
    assert run("sync", "--global").exit_code == 0
    assert run("sync", "--global", "--check").exit_code == 0

    # An interruption after the journal is written leaves it in place.
    original = transaction.atomic_write
    calls = []

    def fail(root: Path, name: str, content: Content | None) -> None:
        calls.append(name)
        if len(calls) == 2:
            raise KeyboardInterrupt
        original(root, name, content)

    configure(global_home, "schema = 1\n[presets]\n")
    with monkeypatch.context() as patch:
        patch.setattr(transaction, "atomic_write", fail)
        with pytest.raises(KeyboardInterrupt):
            global_sync.sync_global(global_home, bundles)
    assert (global_home / GLOBAL_LAYOUT.journal).is_file()
    payload = error(run("sync", "--global", "--format", "json"))
    assert payload["code"] == "TRANSACTION_PENDING" and payload["fix"] == "devkit sync --global --recover"
    assert payload["target_files"] == [f"~/{GLOBAL_LAYOUT.journal}"]
    journaled = json.loads((global_home / GLOBAL_LAYOUT.journal).read_text())["changes"]
    recovered = run("sync", "--global", "--recover")
    assert recovered.exit_code == 0, recovered.output
    assert calls[0] == GLOBAL_LAYOUT.journal and recovered.output.strip() == f"[RECOVER: files={len(journaled)}]"
    assert not (global_home / GLOBAL_LAYOUT.journal).exists()
    assert (global_home / ".claude/skills/alpha/SKILL.md").is_file()


def test_subagents_cite_their_absolute_managed_contract(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path, tmp_path: Path
) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    assert run("sync", "--global").exit_code == 0
    contract = global_home / ".config/devkit/managed/personal/subagents/helper.md"
    projection = (global_home / ".claude/agents/helper.md").read_text()
    assert f"Role contract: `{contract}`." in projection and contract.is_file()
    assert projection.rstrip().endswith("Helper prompt.")
    assert str(contract) in (global_home / ".codex/agents/helper.toml").read_text()

    workspace = tmp_path / "project"
    workspace.mkdir()
    result = run("add", "--workspace-root", str(workspace), "personal")
    assert result.exit_code == 0, result.output
    assert (
        "Role contract: `.devkit/managed/personal/subagents/helper.md`."
        in (workspace / ".claude/agents/helper.md").read_text()
    )


def test_an_older_bundle_reports_the_downgrade(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    newer = write_bundle(tmp_path / "newer", MANIFEST.format(version="0.2.0"), FILES, package="personal-content")

    @contextmanager
    def discovered():
        yield [newer]

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", discovered)
    assert run("add", "--global", "personal").exit_code == 0

    @contextmanager
    def older():
        yield bundles

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", older)
    result = run("sync", "--global", "--format", "json")
    assert result.exit_code == 0, result.output
    notices = [flat(item) for item in json.loads(result.output)["notices"] if item["code"] == "GLOBAL_BUNDLE_DOWNGRADE"]
    assert len(notices) == 1
    assert "personal 0.2.0 -> 0.1.0" in notices[0]["message"]
    assert notices[0]["details"][0] == "personal 0.2.0 -> 0.1.0"
    assert notices[0]["details"][-1].startswith("environment running devkit: ")
    assert notices[0].get("fix") is None


def test_status_reports_only_the_global_installation(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    assert run("sync", "--global").exit_code == 0
    (global_home / ".codex/agents/helper.toml").unlink()
    result = run("status", "--global")
    assert result.exit_code == 1, result.output
    data = json.loads(result.output)
    assert set(data) == {"receipt", "schema", "selection", "files", "pending_journal", "tool", "errors", "notices"}
    assert data["files"]["missing"] == [".codex/agents/helper.toml"]
    assert flat(data["errors"][0])["fix"] == "devkit sync --global"
    listing = run("status", "--global", "--bundles")
    assert listing.exit_code == 0, listing.output
    entries = {entry["bundle"]: entry["selected"] for entry in json.loads(listing.output)["installed"]}
    assert entries == {"personal": ["mine"], "auto": None}


def test_no_configuration_means_nothing_to_do(bundles: list[InstalledBundle], global_home: Path, cwd: Path) -> None:
    result = run("sync", "--global")
    assert result.exit_code == 0, result.output
    assert list(global_home.iterdir()) == []


def test_an_interrupted_first_add_is_pending(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = transaction.atomic_write
    calls = []

    def fail(root: Path, name: str, content: Content | None) -> None:
        calls.append(name)
        if len(calls) == 2:
            raise KeyboardInterrupt
        original(root, name, content)

    with monkeypatch.context() as patch:
        patch.setattr(transaction, "atomic_write", fail)
        assert run("add", "--global", "personal").exit_code != 0
    assert (global_home / GLOBAL_LAYOUT.journal).is_file()
    assert not (global_home / CONFIG).exists() and not (global_home / RECEIPT).exists()
    for args in (("sync", "--global"), ("sync", "--global", "--check")):
        payload = error(run(*args, "--format", "json"))
        assert payload["code"] == "TRANSACTION_PENDING", args
    assert run("sync", "--global", "--recover").exit_code == 0
    assert files_under(global_home) == {GLOBAL_LAYOUT.lock}


@pytest.mark.parametrize(
    ("args", "config"),
    [
        (("add", "--global", "nosuch"), None),
        (("add", "--global", "personal:nopreset"), None),
        (("sync", "--global", "--preset", "personal:nopreset"), None),
        (("sync", "--global", "--recover", "--dry-run"), None),
        (("sync", "--global"), 'schema = 1\n[presets]\nnosuch = "default"\n'),
        (
            ("sync", "--global"),
            'schema = 1\n[presets]\npersonal = "mine"\n[subagents.roles."nosuch:helper"]\nlevel = "deep"\n',
        ),
        (("status", "--global"), None),
    ],
)
def test_global_advisories_name_only_global_commands_and_paths(
    args: tuple[str, ...], config: str | None, bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    if config is not None:
        configure(global_home, config)
    if args[0] == "status":
        configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
        (global_home / RECEIPT).write_text("{not json")
    result = run(*args) if args[0] == "status" else run(*args, "--format", "json")
    assert result.exit_code == 2, result.output
    payload = error(result)
    text = json.dumps(payload)
    assert "uv run" not in text and "uv sync" not in text and ".devkit/" not in text, text
    commands = [item for item in [payload.get("fix") or "", *payload.get("details", ())] if "`devkit " in item]
    commands += [item for item in [payload.get("fix") or ""] if item.startswith("devkit ")]
    assert all("--global" in item for item in commands), commands
    assert all(target.startswith(("~/", "-", "SELECTIONS")) for target in payload["target_files"]), payload


def test_a_corrupt_global_receipt_names_the_global_file(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    (global_home / RECEIPT).write_text("{not json")
    payload = error(run("sync", "--global", "--format", "json"))
    assert payload["code"] == "RECEIPT_INVALID"
    assert payload["target_files"] == [f"~/{RECEIPT}"] and payload["message"].startswith(f"~/{RECEIPT}: ")
    assert payload["fix"] == f"Move ~/{RECEIPT} aside, then run `devkit sync --global`"


@pytest.mark.parametrize(
    ("args", "agents"),
    [
        (("--agent", "codex"), {".agents/skills/alpha/SKILL.md"}),
        (("--no-agents",), set()),
        (("--preset", "personal:mine", "--agent", "claude-code"), {".claude/skills/alpha/SKILL.md"}),
    ],
)
def test_sync_accepts_the_selection_flags(
    args: tuple[str, ...], agents: set[str], bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    result = run("sync", "--global", *args)
    assert result.exit_code == 0, result.output
    skills = {
        name
        for name in files_under(global_home)
        if name.endswith("/alpha/SKILL.md") and not name.startswith(".config/")
    }
    assert skills == agents
    saved = tomllib.loads((global_home / CONFIG).read_text())
    assert saved["agents"] == [] if "--no-agents" in args else saved["agents"] == [args[-1]]


def test_no_save_applies_the_selection_for_one_run(
    bundles: list[InstalledBundle], global_home: Path, cwd: Path
) -> None:
    result = run("sync", "--global", "--preset", "personal", "--no-save")
    assert result.exit_code == 0, result.output
    assert (global_home / ".claude/skills/alpha/SKILL.md").is_file()
    assert not (global_home / CONFIG).exists()


def test_check_and_dry_run_write_nothing(bundles: list[InstalledBundle], global_home: Path, cwd: Path) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    check = run("sync", "--global", "--check", "--format", "json")
    assert check.exit_code == 1 and json.loads(check.output)["errors"][0]["code"] == "NOT_SYNCHRONIZED"
    assert files_under(global_home) == {CONFIG}
    dry_run = run("sync", "--global", "--dry-run", "--format", "json")
    assert dry_run.exit_code == 0 and json.loads(dry_run.output)["actions"], dry_run.output
    assert files_under(global_home) == {CONFIG}
    assert run("status", "--global").exit_code == 0
    assert files_under(global_home) == {CONFIG}


@pytest.mark.parametrize("home", ["relative", "//"])
def test_the_home_directory_is_absolute_and_cited_normalized(
    home: str, bundles: list[InstalledBundle], global_home: Path, cwd: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    given = Path(os.path.relpath(global_home, cwd)) if home == "relative" else Path("//" + str(global_home).lstrip("/"))
    monkeypatch.setattr("devkit_dist.features.distribution.repositories.home.user_home", lambda: given)
    result = run("sync", "--global", "--format", "json")
    if home == "relative":
        assert error(result)["code"] == "ARGUMENT_INVALID"
        return
    assert result.exit_code == 0, result.output
    projection = (global_home / ".claude/agents/helper.md").read_text()
    assert f"Role contract: `{global_home}/.config/devkit/managed/personal/subagents/helper.md`." in projection


def test_text_sync_names_the_global_installation(bundles: list[InstalledBundle], global_home: Path, cwd: Path) -> None:
    configure(global_home, 'schema = 1\n[presets]\npersonal = "mine"\n')
    assert run("sync", "--global").exit_code == 0
    assert "[OK: the global installation matches the selection]" in run("sync", "--global").output


@pytest.mark.parametrize("args", [("add", "--global", "broken"), ("sync", "--global")])
def test_an_unusable_bundle_is_fixed_in_the_tool_environment(
    args: tuple[str, ...], bundles: list[InstalledBundle], global_home: Path, cwd: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    broken = PackageError(
        "broken: cannot read content resources: ImportError: x",
        fix="Upgrade or uninstall the package broken-content (`uv remove broken-content`)",
    )

    @contextmanager
    def discovered():
        yield Discovered(bundles, {"broken": broken})

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", discovered)
    configure(global_home, 'schema = 1\n[presets]\nbroken = "default"\n')
    payload = error(run(*args, "--format", "json"))
    assert payload["code"] == "BUNDLE_PACKAGE_INVALID"
    assert "uv remove" not in json.dumps(payload)
    assert "`uv tool install` it again without `--with broken-content`" in payload["fix"]
