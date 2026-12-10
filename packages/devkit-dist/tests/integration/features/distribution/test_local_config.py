from __future__ import annotations

import json
import subprocess
from contextlib import contextmanager
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit.advisory import ActionMode, Level
from devkit_dist.features.distribution.models.errors import ConflictError, ReceiptStaleError
from devkit_dist.features.distribution.services.installation import transaction
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.local_render import (
    LOCAL_RENDER,
    LocalChangedError,
    LocalNotIgnoredError,
    LocalRenderForbiddenError,
    LocalRenderStaleError,
)
from devkit_dist.features.distribution.usecases import sync
from devkit_dist.features.distribution.usecases.context import GetContext
from devkit_dist.features.distribution.usecases.status import get_project_status
from devkit_dist.features.project.repositories.local_config import LOCAL_CONFIG_PATH
from devkit_dist.features.project.repositories.receipt import load_receipt
from distsupport.distribution import cli, instruction, write_bundle


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


@pytest.fixture
def fixture(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    item = write_bundle(
        tmp_path / "source",
        """schema = 1
name = "style"
version = "0.1.0"
[variables.language]
type = "string"
default = "en"
[[assets]]
id = "style"
kind = "instruction"
source = "style.md.jinja"
""",
        {"style.md.jinja": instruction("style", "Language: {{ vars.language }}\n")},
    )
    root = tmp_path / "project"
    root.mkdir()
    git(root, "init", "-q")
    update_config(root, presets={"style": ["all"]}, agents=[])
    sync.sync_project(root, [item])

    @contextmanager
    def found():
        yield [item]

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", found)
    return root, item


def local(root: Path, text: str = '[bundles.style.variables]\nlanguage="ko"\n') -> None:
    (root / LOCAL_CONFIG_PATH).write_text(text)


def tracked_state(root: Path) -> dict[str, bytes]:
    return {p: (root / p).read_bytes() for p in (".devkit/config.toml", ".devkit/installation.json", "AGENTS.md")}


def test_personal_render_locked_restore_stale_and_removal(fixture) -> None:
    root, item = fixture
    canonical = tracked_state(root)
    canonical_receipt = load_receipt(root)
    local(root)
    sync.sync_project(root, [item], locked=True)
    output = root / ".devkit/managed/style/style.md"
    assert "Language: ko" in output.read_text()
    assert tracked_state(root) == canonical
    assert load_receipt(root) == canonical_receipt
    assert GetContext().execute(root, "style").instructions
    assert get_project_status(root, [item]).ok
    ledger = json.loads((root / LOCAL_RENDER).read_text())
    assert list(ledger["files"]) == [".devkit/managed/style/style.md"]
    output.unlink()
    sync.sync_project(root, [item], locked=True)
    assert "Language: ko" in output.read_text()
    local(root, '[bundles.style.variables]\nlanguage="ja"\n')
    with pytest.raises(LocalRenderStaleError) as stale:
        GetContext().execute(root, "style")
    assert stale.value.mode is ActionMode.AUTO
    fix = stale.value.fix or ""
    assert fix.index("devkit sync --locked") < fix.index("RECEIPT_STALE") < fix.index("plain `uv run devkit sync`")
    with pytest.raises(LocalRenderStaleError):
        get_project_status(root, [item])
    sync.sync_project(root, [item], locked=True)  # the fix's first step restores without a committed change
    assert GetContext().execute(root, "style").instructions
    assert tracked_state(root) == canonical
    local(root, '[bundles.style.variables]\nlanguage="es"\n')
    with pytest.raises(LocalRenderStaleError):
        GetContext().execute(root, "style")
    sync.sync_project(root, [item])
    output.write_text("hand edit")
    with pytest.raises(ConflictError):
        sync.sync_project(root, [item])
    output.unlink()
    sync.sync_project(root, [item])
    (root / LOCAL_CONFIG_PATH).unlink()
    sync.sync_project(root, [item])
    assert "Language: en" in output.read_text()
    assert not (root / LOCAL_RENDER).exists()
    assert tracked_state(root) == canonical


def test_effective_inventory_is_planned_again_only_for_changed_local_inputs(
    fixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, item = fixture
    calls = []
    real = sync.desired_inventory
    monkeypatch.setattr(
        sync, "desired_inventory", lambda *args, **kw: calls.append(kw["variables"]) or real(*args, **kw)
    )
    sync.sync_project(root, [item], dry_run=True)
    assert len(calls) == 1  # without local values the effective plan is the canonical one
    local(root, '[shared]\nadapter="local"\n')
    sync.sync_project(root, [item], dry_run=True)
    assert len(calls) == 2
    local(root)
    result = sync.sync_project(root, [item], dry_run=True)
    assert calls[2:] == [{}, {"style": {"language": "ko"}}]
    assert [action.path for action in result.actions] == [".devkit/managed/style/style.md", LOCAL_RENDER]


@pytest.mark.parametrize("case", ["tracked-local", "negated-local", "tracked-output", "unignored-output"])
def test_ignore_and_index_refusal_preserve_state(fixture, case: str) -> None:
    root, item = fixture
    local(root)
    if case == "tracked-local":
        git(root, "add", "-f", LOCAL_CONFIG_PATH)
    elif case == "negated-local":
        with (root / ".devkit/.gitignore").open("a") as f:
            f.write("!/config.local.toml\n")
    elif case == "tracked-output":
        git(root, "add", "-f", ".devkit/managed/style/style.md")
    else:
        (root / ".devkit/.gitignore").write_text("/config.local.toml\n/transient/\n")
    before = tracked_state(root)
    with pytest.raises(LocalNotIgnoredError):
        sync.sync_project(root, [item])
    assert tracked_state(root) == before
    assert not (root / LOCAL_RENDER).exists()


@pytest.mark.parametrize("flag", ["--cloud", "--local"])
@pytest.mark.parametrize("extra", [[], ["--dry-run"], ["--locked"]])
def test_removed_render_flags_are_unknown_options(fixture, flag: str, extra: list[str]) -> None:
    # SPEC-host-only-delivery-model AC-02: Click's own unknown-option error, nothing written.
    root, _ = fixture
    before = tracked_state(root)
    result = CliRunner().invoke(cli, ["sync", "-w", str(root), *extra, flag])
    assert result.exit_code == 2, result.output
    assert "No such option" in result.output and flag in result.output
    assert tracked_state(root) == before
    assert not (root / LOCAL_CONFIG_PATH).exists() and not (root / LOCAL_RENDER).exists()


def test_shared_writer_keeps_local_bytes_and_inspection_names_sources(fixture) -> None:
    root, _ = fixture
    local(root, '# personal\n[presentation]\nlanguage="en"\n')
    before = (root / LOCAL_CONFIG_PATH).read_bytes()
    update_config(root, agents=[])
    assert (root / LOCAL_CONFIG_PATH).read_bytes() == before
    result = CliRunner().invoke(cli, ["config", "show", "-w", str(root)])
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["sources"]["presentation.language"] == LOCAL_CONFIG_PATH


def test_ignore_append_and_locked_refusal(fixture) -> None:
    root, item = fixture
    text = "# custom\n/managed/\n/transient/\n/custom/\n"
    (root / ".devkit/.gitignore").write_text(text)
    preview = sync.sync_project(root, [item], dry_run=True)
    assert any(a.path == ".devkit/.gitignore" for a in preview.actions)
    assert (root / ".devkit/.gitignore").read_text() == text
    with pytest.raises(ReceiptStaleError):
        sync.sync_project(root, [item], locked=True)
    assert (root / ".devkit/.gitignore").read_text() == text
    sync.sync_project(root, [item])
    assert (root / ".devkit/.gitignore").read_text() == text + "/config.local.toml\n"


def test_input_race_aborts_before_writes(fixture, monkeypatch: pytest.MonkeyPatch) -> None:
    root, item = fixture
    before = tracked_state(root)
    original = sync._build_receipt

    def race(*args, **kwargs):
        result = original(*args, **kwargs)
        local(root)
        return result

    monkeypatch.setattr(sync, "_build_receipt", race)
    with pytest.raises(LocalChangedError) as changed:
        sync.sync_project(root, [item])
    assert changed.value.mode is ActionMode.AUTO
    assert tracked_state(root) == before
    assert not (root / LOCAL_RENDER).exists()


def test_transaction_failure_rolls_back_personal_and_shared(fixture, monkeypatch: pytest.MonkeyPatch) -> None:
    root, _ = fixture
    local(root)
    before = tracked_state(root)
    output = (root / ".devkit/managed/style/style.md").read_bytes()
    original = transaction.atomic_write

    def fail(root, name, content):
        if name == LOCAL_RENDER and content is not None:
            raise OSError("injected transaction failure")
        return original(root, name, content)

    monkeypatch.setattr(transaction, "atomic_write", fail)
    result = CliRunner().invoke(cli, ["sync", "--agent", "codex", "-w", str(root)])
    assert result.exit_code != 0
    assert not (root / LOCAL_RENDER).exists()
    assert (root / ".devkit/managed/style/style.md").read_bytes() == output
    assert tracked_state(root) == before


def test_guidance_personalization_refused(fixture) -> None:
    root, item = fixture
    source = item.bundle.root
    with (source / "bundle.toml").open("a") as f:
        f.write('\n[[assets]]\nid="pointer"\nkind="guidance"\nsource="pointer.md.jinja"\n')
    (source / "pointer.md.jinja").write_text("- Language {{ vars.language }}\n")
    from dataclasses import replace

    from devkit_dist.features.distribution.services.bundles import load_bundle

    item = replace(item, bundle=load_bundle(source))
    sync.sync_project(root, [item])
    before = tracked_state(root)
    local(root)
    with pytest.raises(LocalRenderForbiddenError):
        sync.sync_project(root, [item])
    assert tracked_state(root) == before


def test_missing_ledger_and_post_sync_warning(fixture, monkeypatch: pytest.MonkeyPatch) -> None:
    root, item = fixture
    local(root)
    sync.sync_project(root, [item])
    (root / LOCAL_RENDER).unlink()
    with pytest.raises(LocalRenderStaleError):
        GetContext().execute(root, "style")
    from devkit_dist.features.distribution.models.errors import OrphanLeftNotice

    monkeypatch.setattr(sync, "run_post_sync", lambda *args: [OrphanLeftNotice("post-sync warning")])
    result = sync.sync_project(root, [item])
    assert result.notices
    assert (root / LOCAL_RENDER).exists()


def test_executable_asset_personalization_refused(fixture) -> None:
    root, item = fixture
    source = item.bundle.root
    with (source / "bundle.toml").open("a") as stream:
        stream.write('\n[[assets]]\nid="policy"\nkind="workflow"\nsource="policy.md.jinja"\n')
    (source / "policy.md.jinja").write_text(
        '---\nid: policy\ntitle: "{{ vars.language }}"\nschema_version: 1\nstages:\n  - id: check\n    exit: [anchor-exists]\n---\n'
    )
    from dataclasses import replace

    from devkit_dist.features.distribution.models.errors import BundleError
    from devkit_dist.features.distribution.services.bundles import load_bundle

    before = tracked_state(root)
    local(root)
    with pytest.raises(BundleError, match="templates require"):
        replace(item, bundle=load_bundle(source))
    assert tracked_state(root) == before


def test_skill_native_projection_and_initial_sync(tmp_path: Path) -> None:
    item = write_bundle(
        tmp_path / "source",
        """schema = 1
name = "response-style"
version = "0.1.0"
[variables.language]
type = "string"
default = "en"
[[assets]]
id = "response-style"
kind = "skill"
source = "skills/response-style"
""",
        {"skills/response-style/SKILL.md.jinja": instruction("response-style", "Language: {{ vars.language }}\n")},
    )
    root = tmp_path / "consumer"
    root.mkdir()
    git(root, "init", "-q")
    (root / ".gitignore").write_text(".agents/\n")
    update_config(root, presets={"response-style": ["all"]}, agents=["codex"])
    local(root, '[bundles.response-style.variables]\nlanguage="ko"\n')
    sync.sync_project(root, [item])
    native = root / ".agents/skills/response-style/SKILL.md"
    assert "Language: ko" in native.read_text()
    canonical = tracked_state(root)
    git(root, "add", "-f", str(native.relative_to(root)))
    local(root, '[bundles.response-style.variables]\nlanguage="ja"\n')
    with pytest.raises(LocalNotIgnoredError):
        sync.sync_project(root, [item])
    assert tracked_state(root) == canonical


@pytest.mark.parametrize("locked", [False, True])
@pytest.mark.parametrize("case", ["equal-tracked", "equal-unignored", "removed-tracked", "removed-unignored"])
def test_every_ledger_mutation_requires_ignored_untracked_state(fixture, locked: bool, case: str) -> None:
    root, item = fixture
    local(root)
    sync.sync_project(root, [item])
    if case.startswith("removed"):
        (root / LOCAL_CONFIG_PATH).unlink()
    else:
        local(root, '[bundles.style.variables]\nlanguage="en"\n')
    if case.endswith("-tracked"):
        git(root, "add", "-f", LOCAL_RENDER)
    else:
        (root / ".devkit/.gitignore").write_text("/managed/\n/config.local.toml\n")
    before = (root / LOCAL_RENDER).read_bytes()
    output = (root / ".devkit/managed/style/style.md").read_bytes()
    with pytest.raises(LocalNotIgnoredError):
        sync.sync_project(root, [item], locked=locked)
    assert (root / LOCAL_RENDER).read_bytes() == before
    assert (root / ".devkit/managed/style/style.md").read_bytes() == output


@pytest.mark.parametrize("tracked", [False, True])
def test_canonical_restoration_checks_prior_personal_outputs(fixture, tracked: bool) -> None:
    root, item = fixture
    local(root)
    sync.sync_project(root, [item])
    path = ".devkit/managed/style/style.md"
    if tracked:
        git(root, "add", "-f", path)
    else:
        (root / ".devkit/.gitignore").write_text("/transient/\n/config.local.toml\n")
    (root / LOCAL_CONFIG_PATH).unlink()
    before = (root / path).read_bytes()
    with pytest.raises(LocalNotIgnoredError):
        sync.sync_project(root, [item])
    assert (root / path).read_bytes() == before


def test_input_snapshot_precedes_selection_save(fixture) -> None:
    from devkit_dist.features.distribution.services.installation.config import prepare_config_update

    root, item = fixture
    before = (root / ".devkit/installation.json").read_bytes()
    changed = (root / ".devkit/config.toml").read_text() + '\n[presentation]\nlanguage="ko"\n'

    def save():
        update = prepare_config_update(root, agents=[])
        (root / ".devkit/config.toml").write_text(changed)
        return update

    with pytest.raises(LocalChangedError):
        sync.sync_project(root, [item], save=save)
    assert (root / ".devkit/config.toml").read_text() == changed
    assert (root / ".devkit/installation.json").read_bytes() == before
    assert not (root / LOCAL_CONFIG_PATH).exists()


@pytest.mark.parametrize("evidence", ["missing", "malformed"])
@pytest.mark.parametrize("tracked", [False, True])
def test_restoration_keeps_personal_ownership_when_render_evidence_is_lost(
    fixture, evidence: str, tracked: bool
) -> None:
    root, item = fixture
    local(root)
    sync.sync_project(root, [item])
    path = ".devkit/managed/style/style.md"
    if tracked:
        git(root, "add", "-f", path)
    else:
        (root / ".devkit/.gitignore").write_text("/transient/\n/config.local.toml\n")
    (root / LOCAL_CONFIG_PATH).unlink()
    ledger = root / LOCAL_RENDER
    if evidence == "missing":
        ledger.unlink()
    else:
        ledger.write_text("broken")
    before = (root / path).read_bytes()
    with pytest.raises(LocalNotIgnoredError):
        sync.sync_project(root, [item])
    assert (root / path).read_bytes() == before


def test_shared_render_changes_do_not_acquire_personal_provenance(fixture) -> None:
    root, item = fixture
    path = ".devkit/managed/style/style.md"
    git(root, "add", "-f", path)
    config = root / ".devkit/config.toml"
    config.write_text(config.read_text() + '\n[bundles.style.variables]\nlanguage="ja"\n')
    sync.sync_project(root, [item])
    assert "Language: ja" in (root / path).read_text()
    assert json.loads((root / ".devkit/transient/deployed.json").read_text())["personal"] == []


@pytest.mark.parametrize("override", [None, "auto", "en", "free text"])
def test_presentation_inheritance_and_canonical_receipt(fixture, override: str | None) -> None:
    from dataclasses import replace

    from devkit_dist.features.distribution.services.bundles import load_bundle

    root, item = fixture
    manifest = item.bundle.root / "bundle.toml"
    manifest.write_text(
        manifest.read_text().replace('default = "en"', 'default = "en"\ndefault_from = "presentation.language"')
    )
    item = replace(item, bundle=load_bundle(item.bundle.root))
    shared = root / ".devkit/config.toml"
    shared.write_text(
        shared.read_text()
        + '[presentation]\nlanguage="en"\n'
        + (f'[bundles.style.variables]\nlanguage="{override}"\n' if override is not None else "")
    )
    sync.sync_project(root, [item])
    canonical = tracked_state(root)
    local(root, '[presentation]\nlanguage="ko"\n')
    sync.sync_project(root, [item], locked=True)
    output = root / ".devkit/managed/style/style.md"
    assert f"Language: {override if override is not None else 'ko'}" in output.read_text()
    assert tracked_state(root) == canonical
    assert GetContext().execute(root, "style").instructions
    local(root, '[presentation]\nlanguage="unsupported"\n')
    with pytest.raises(LocalRenderStaleError):
        GetContext().execute(root, "style")
    synced = sync.sync_project(root, [item], locked=True)
    assert f"Language: {override if override is not None else 'en'}" in output.read_text()
    warned = [notice for notice in synced.notices if notice.code == "PRESENTATION_LANGUAGE_UNSUPPORTED"]
    assert [(notice.level, notice.target_files) for notice in warned] == [(Level.WARNING, (LOCAL_CONFIG_PATH,))]
    assert warned[0].fix is not None and "auto, en, ko" in warned[0].fix and LOCAL_CONFIG_PATH in warned[0].fix
    result = CliRunner().invoke(cli, ["config", "show", "-w", str(root)])
    assert result.exit_code == 0, result.output
    shown = json.loads(result.stdout)
    assert shown["presentation_language"] == {
        "requested": "unsupported",
        "resolved": "en",
        "fallback": True,
        "source": LOCAL_CONFIG_PATH,
    }
    assert [notice["code"] for notice in shown["notices"]] == ["PRESENTATION_LANGUAGE_UNSUPPORTED"]
    strict = CliRunner().invoke(cli, ["config", "show", "--strict", "-w", str(root)])
    assert strict.exit_code == 1, strict.output
    status = CliRunner().invoke(cli, ["status", "-w", str(root)])
    assert "PRESENTATION_LANGUAGE_UNSUPPORTED" in [notice["code"] for notice in json.loads(status.stdout)["notices"]]
    text = CliRunner().invoke(cli, ["sync", "--locked", "-w", str(root)])
    assert text.exit_code == 0, text.output
    assert "PRESENTATION_LANGUAGE_UNSUPPORTED" in text.stderr and "auto, en, ko" in text.stderr


def _bare_project(root: Path, shared: str = "schema = 1\n", local: str | None = None) -> Path:
    (root / ".devkit").mkdir(parents=True)
    (root / ".devkit/config.toml").write_text(shared)
    if local is not None:
        (root / LOCAL_CONFIG_PATH).write_text(local)
    return root


def test_an_mcp_table_is_an_unknown_configuration_key(tmp_path: Path) -> None:
    # SPEC-remove-mcp AC-04: no removed-key handling; the table gets the treatment of any unknown key.
    shared = CliRunner().invoke(
        cli, ["config", "show", "-w", str(_bare_project(tmp_path / "shared", "[mcp]\nregister = false\n"))]
    )
    assert shared.exit_code == 2, shared.output
    error = json.loads(shared.stdout)["error"]
    assert error["code"] == "CONFIG_INVALID" and error["message"] == "config: unknown fields: ['mcp']"
    local = CliRunner().invoke(
        cli, ["config", "show", "-w", str(_bare_project(tmp_path / "local", local="[mcp]\nregister = false\n"))]
    )
    assert local.exit_code == 2, local.output
    error = json.loads(local.stdout)["error"]
    assert error["code"] == "CONFIG_LOCAL_KEY_FORBIDDEN" and error["message"].endswith("forbidden keys: ['mcp']")
    plain = CliRunner().invoke(cli, ["config", "show", "-w", str(_bare_project(tmp_path / "plain"))])
    assert plain.exit_code == 0, plain.output
    shown = json.loads(plain.stdout)
    assert "mcp" not in shown["configuration"] and not any(key.startswith("mcp.") for key in shown["sources"])


def test_an_execution_table_is_an_unknown_configuration_key(tmp_path: Path) -> None:
    # SPEC-host-only-delivery-model AC-03: the removed render keys get the treatment of any unknown key.
    table = '[execution]\nenvironment = "local"\n'
    local = CliRunner().invoke(cli, ["config", "show", "-w", str(_bare_project(tmp_path / "local", local=table))])
    assert local.exit_code == 2, local.output
    error = json.loads(local.stdout)["error"]
    assert error["code"] == "CONFIG_LOCAL_KEY_FORBIDDEN" and error["message"].endswith("forbidden keys: ['execution']")
    shared = CliRunner().invoke(cli, ["config", "show", "-w", str(_bare_project(tmp_path / "shared", table))])
    assert shared.exit_code == 2, shared.output
    error = json.loads(shared.stdout)["error"]
    assert error["code"] == "CONFIG_INVALID" and error["message"] == "config: unknown fields: ['execution']"


def test_config_show_has_no_execution_field(tmp_path: Path) -> None:
    # SPEC-host-only-delivery-model AC-04: no render dimension in the configuration report.
    root = _bare_project(tmp_path, local='[presentation]\nlanguage = "en"\n')
    result = CliRunner().invoke(cli, ["config", "show", "--format", "json", "-w", str(root)])
    assert result.exit_code == 0, result.output
    shown = json.loads(result.stdout)
    assert "execution_environment" not in shown
    assert "execution" not in shown["configuration"]
    assert not any(key.startswith("execution.") for key in shown["sources"])


LEFTOVER_TABLES = '\n[maintenance]\nhistory_branch = "devkit/history"\n\n[shared]\nadapter = 7\nnested = { a = 1 }\n'


def _codes(payload: dict) -> list[tuple[str, list[str], str]]:
    return [
        (notice["code"], notice["advisory"]["target_files"], notice["message"])
        for notice in payload["notices"]
        if notice["code"] == "CONFIG_TABLE_DEPRECATED"
    ]


def _exits(root: Path) -> list[int]:
    runner = CliRunner()
    return [
        runner.invoke(cli, args).exit_code
        for args in (
            ["config", "show", "--format", "json", "-w", str(root)],
            ["status", "-w", str(root)],
            ["status", "--bundles", "-w", str(root)],
            ["sync", "--check", "--format", "json", "-w", str(root)],
            ["config", "show", "--strict", "-w", str(root)],
            ["sync", "--check", "--strict", "-w", str(root)],
        )
    ]


def test_leftover_maintenance_and_shared_tables_are_a_deprecated_pass_through(fixture) -> None:
    """SPEC-cli-prune-dist AC-03: accepted, never read, one CONFIG_TABLE_DEPRECATED notice per table and file."""
    root, _item = fixture
    before = _exits(root)
    assert before == [0, 0, 0, 0, 0, 0]
    config = root / ".devkit/config.toml"
    config.write_text(config.read_text() + LEFTOVER_TABLES)
    local(root, '[shared]\nadapter = "Not A Slug"\n')
    assert _exits(root) == before
    expected = [
        ("CONFIG_TABLE_DEPRECATED", [".devkit/config.toml"], "[maintenance]"),
        ("CONFIG_TABLE_DEPRECATED", [".devkit/config.toml"], "[shared]"),
        ("CONFIG_TABLE_DEPRECATED", [LOCAL_CONFIG_PATH], "[shared]"),
    ]
    runner = CliRunner()
    shown = json.loads(runner.invoke(cli, ["config", "show", "--format", "json", "-w", str(root)]).stdout)
    status = json.loads(runner.invoke(cli, ["status", "-w", str(root)]).stdout)
    listing = json.loads(runner.invoke(cli, ["status", "--bundles", "-w", str(root)]).stdout)
    checked = json.loads(runner.invoke(cli, ["sync", "--check", "--format", "json", "-w", str(root)]).stdout)
    for payload in (shown, status, listing, checked):
        found = _codes(payload)
        assert [(code, targets) for code, targets, _ in found] == [(code, targets) for code, targets, _ in expected]
        assert all(table in message for (_, _, message), (_, _, table) in zip(found, expected, strict=True))
        assert all(error["code"] != "CONFIG_INVALID" for error in payload.get("errors", []))
    notice = next(item for item in shown["notices"] if item["code"] == "CONFIG_TABLE_DEPRECATED")
    assert notice["level"] == "NOTICE"
    assert notice["advisory"]["fix"] == "Remove the [maintenance] table from .devkit/config.toml"
    assert not {"maintenance", "shared"} & shown["configuration"].keys()
    assert not any(key.split(".")[0] in {"maintenance", "shared"} for key in shown["sources"])
    text = runner.invoke(cli, ["sync", "--check", "-w", str(root)])
    assert text.stderr.count("(CONFIG_TABLE_DEPRECATED)") == 3


def test_a_local_maintenance_table_stays_forbidden(tmp_path: Path) -> None:
    """SPEC-cli-prune-dist: the local overlay accepts only the [shared] table it accepted before."""
    root = _bare_project(tmp_path, local="[maintenance]\nenabled = true\n")
    result = CliRunner().invoke(cli, ["config", "show", "-w", str(root)])
    assert result.exit_code == 2, result.output
    assert json.loads(result.stdout)["error"]["code"] == "CONFIG_LOCAL_KEY_FORBIDDEN"
