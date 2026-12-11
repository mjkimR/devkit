from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit.advisory import Level
from devkit_dist.base.errors import ConfigError, ReceiptError
from devkit_dist.features.distribution.models.content import Content
from devkit_dist.features.distribution.models.errors import ConflictError, DistributionError, ReceiptStaleError
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation import guidance_block, transaction
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.workspace import AGENTS_FILE, JOURNAL
from devkit_dist.features.distribution.usecases.sync import RecoverProject, sync_project
from devkit_dist.features.project.repositories.receipt import CONFIG_PATH, RECEIPT_PATH
from distsupport.distribution import cli

START, END = guidance_block.START, guidance_block.END


@pytest.fixture
def installed(tmp_path: Path) -> list[InstalledBundle]:
    root = tmp_path / "source"
    (root / "playbooks").mkdir(parents=True)
    (root / "playbooks/on-call.md").write_text("---\nname: on-call\ndescription: Handle an incident.\n---\n# On call\n")
    (root / "guide.md").write_text("---\nname: guide\ndescription: Team guide.\n---\n# Guide\n")
    (root / "bundle.toml").write_text("""schema = 1
name = "team"
version = "0.1.0"
[[assets]]
id = "guide"
kind = "instruction"
source = "guide.md"
[[assets]]
id = "on-call"
kind = "playbook"
source = "playbooks/on-call.md"
[presets.minimal]
assets = ["guide"]
""")
    return [InstalledBundle("team-content", "0.1.0", load_bundle(root))]


@pytest.fixture
def target(tmp_path: Path) -> Path:
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets={"team": ["all"]}, agents=["codex"])
    return root


def write_config(root: Path, *, presets: str = 'team = "all"', extra: str = "") -> None:
    (root / CONFIG_PATH).write_text(f'schema = 1\nagents = ["codex"]\n{extra}\n[presets]\n{presets}\n')


def block_of(root: Path) -> str | None:
    path = root / AGENTS_FILE
    return guidance_block.extract(path.read_text()) if path.exists() else None


def test_block_is_created_with_the_selection(installed: list[InstalledBundle], target: Path) -> None:
    result = sync_project(target, installed).to_dict()
    assert {"path": AGENTS_FILE, "action": "create"} in result["actions"]
    text = (target / AGENTS_FILE).read_text()
    assert text.startswith(START + "\n") and text.endswith(END + "\n")
    assert "Before using assets of `team`, run" in text
    assert "Entry skill" not in text  # the host lists skill descriptions itself
    assert "`devkit sync` manages this block: edit only outside its markers" in text
    assert "Managed by" not in text  # one line states the managed-file rule
    assert len(text.encode()) < 1024
    receipt = json.loads((target / RECEIPT_PATH).read_text())
    assert receipt["guidance_block"] == guidance_block.digest(block_of(target) or "")
    assert AGENTS_FILE not in receipt["files"]
    # Deterministic: a second sync is a no-op and preserves the receipt bytes.
    before = (target / RECEIPT_PATH).read_bytes()
    assert sync_project(target, installed).to_dict()["actions"] == []
    assert (target / RECEIPT_PATH).read_bytes() == before


def test_block_follows_selection_changes(installed: list[InstalledBundle], target: Path) -> None:
    sync_project(target, installed)
    update_config(target, presets={"team": ["minimal"]})
    result = sync_project(target, installed).to_dict()
    assert all(action["path"] != AGENTS_FILE for action in result["actions"])  # the bundle list did not change
    sync_project(target, [], deselect=["team"])
    text = (target / AGENTS_FILE).read_text()
    assert "No bundle is selected" in text and "`team`" not in text
    assert "guidance_block" in json.loads((target / RECEIPT_PATH).read_text())


def test_block_names_the_get_context_rule_only_with_a_selection(installed: list[InstalledBundle], target: Path) -> None:
    sync_project(target, installed)
    text = (target / AGENTS_FILE).read_text()
    assert "Before using assets of `team`, run `uv run devkit get-context <bundle>`" in text
    assert "unselected source bundle" not in text  # bundle authors read it in the authoring instruction


@pytest.mark.contract("CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md")
def test_bytes_outside_markers_are_preserved(installed: list[InstalledBundle], target: Path) -> None:
    agents = target / AGENTS_FILE
    agents.write_text("# My project\n\nHouse rules.\n")
    sync_project(target, installed)
    text = agents.read_text()
    assert text.startswith("# My project\n\nHouse rules.\n\n" + START)
    agents.write_text(text.replace("House rules.", "House rules, revised.") + "\n## Appendix\n")
    update_config(target, presets={"team": ["minimal"]})
    sync_project(target, installed)
    text = agents.read_text()
    assert text.startswith("# My project\n\nHouse rules, revised.\n\n" + START)
    assert text.endswith(END + "\n\n## Appendix\n")
    assert text.count(START) == 1


@pytest.mark.contract("CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md")
def test_hand_edited_block_blocks_all_writes(installed: list[InstalledBundle], target: Path) -> None:
    sync_project(target, installed)
    agents = target / AGENTS_FILE
    edited = agents.read_text().replace("## devkit", "## devkit (edited)")
    agents.write_text(edited)
    receipt = (target / RECEIPT_PATH).read_bytes()
    update_config(target, presets={"team": ["minimal"]})
    with pytest.raises(ConflictError, match="user-modified guidance block") as raised:
        sync_project(target, installed)
    assert agents.read_text() == edited
    assert (target / RECEIPT_PATH).read_bytes() == receipt
    assert (target / ".devkit/managed/team/playbooks/on-call.md").exists()
    # A checkout of AGENTS.md is not the only recovery: it would discard a merged block in a Git-ignored receipt setup.
    assert "for example `git checkout" not in (raised.value.fix or "")
    assert "outside" in (raised.value.fix or "")


@pytest.mark.contract("CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md")
def test_merged_block_identical_to_the_sync_rendering_is_adopted(
    installed: list[InstalledBundle], target: Path
) -> None:
    from devkit_dist.features.distribution.usecases.status import get_project_status

    sync_project(target, installed)
    merged = (target / AGENTS_FILE).read_text()  # what a branch's sync wrote
    # The base checkout's Git-ignored receipt records an older block; the merge brings only AGENTS.md.
    sync_project(target, installed, deselect=["team"])
    assert block_of(target) != guidance_block.extract(merged)
    (target / AGENTS_FILE).write_text(merged)
    assert get_project_status(target, installed).guidance_block == "ok"
    # The receipt is still behind: a check sees the digest to record, and a locked sync refuses to write it.
    check = sync_project(target, installed, dry_run=True).to_dict()
    assert {"path": RECEIPT_PATH, "action": "update"} in check["actions"]
    with pytest.raises(ReceiptStaleError):
        sync_project(target, installed, locked=True)
    result = sync_project(target, installed).to_dict()
    assert all(action["path"] != AGENTS_FILE for action in result["actions"])
    assert (target / AGENTS_FILE).read_text() == merged
    recorded = json.loads((target / RECEIPT_PATH).read_text())["guidance_block"]
    assert recorded == guidance_block.digest(guidance_block.extract(merged) or "")


@pytest.mark.contract("CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md")
def test_remove_after_a_merged_block_rewrites_it(
    monkeypatch: pytest.MonkeyPatch, installed: list[InstalledBundle], target: Path, tmp_path: Path
) -> None:
    from devkit_dist.features.distribution.usecases import commands as operations
    from devkit_dist.features.distribution.usecases.commands import RemoveSelection
    from distsupport.distribution import instruction, write_bundle

    extra = write_bundle(
        tmp_path / "extra-source",
        'schema = 1\nname = "extra"\nversion = "0.1.0"\n[[assets]]\nid = "guide"\nkind = "instruction"\n'
        'source = "guide.md"\n',
        {"guide.md": instruction("guide")},
        package="extra",
    )
    bundles = [*installed, extra]

    @contextmanager
    def found():
        yield bundles

    monkeypatch.setattr(operations, "discover_bundles", found)
    update_config(target, presets={"team": ["all"], "extra": ["all"]})
    sync_project(target, bundles)
    merged = (target / AGENTS_FILE).read_text()  # the branch selected both bundles
    sync_project(target, bundles, deselect=["extra"])  # the base checkout's receipt records the older block
    remaining = block_of(target)
    (target / AGENTS_FILE).write_text(merged)
    RemoveSelection().execute(target, ("extra",))
    assert block_of(target) == remaining
    recorded = json.loads((target / RECEIPT_PATH).read_text())["guidance_block"]
    assert recorded == guidance_block.digest(remaining or "")
    assert "extra" not in (target / CONFIG_PATH).read_text()


def test_a_one_run_selection_never_widens_what_a_recorded_block_may_match(
    installed: list[InstalledBundle], target: Path
) -> None:
    sync_project(target, installed, deselect=["team"])
    unselected = (target / AGENTS_FILE).read_text()  # the block of a selection the configuration never names
    sync_project(target, installed)
    (target / AGENTS_FILE).write_text(unselected)
    with pytest.raises(ConflictError, match="user-modified guidance block"):
        sync_project(target, installed, presets={"team": ["minimal"]})


def test_removed_block_is_written_again(installed: list[InstalledBundle], target: Path) -> None:
    sync_project(target, installed)
    (target / AGENTS_FILE).write_text("# Only mine\n")
    result = sync_project(target, installed).to_dict()
    assert {"path": AGENTS_FILE, "action": "update"} in result["actions"]
    assert (target / AGENTS_FILE).read_text().startswith("# Only mine\n\n" + START)
    (target / AGENTS_FILE).unlink()
    assert {"path": AGENTS_FILE, "action": "create"} in sync_project(target, installed).to_dict()["actions"]


@pytest.mark.contract("CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md")
def test_unowned_or_malformed_block_is_rejected(installed: list[InstalledBundle], target: Path) -> None:
    (target / AGENTS_FILE).write_text(f"{START}\nhand written\n{END}\n")
    with pytest.raises(ConflictError, match="unowned guidance block"):
        sync_project(target, installed)
    assert not (target / RECEIPT_PATH).exists()
    (target / AGENTS_FILE).write_text(f"{START}\n{END}\n{START}\n{END}\n")
    with pytest.raises(DistributionError, match="malformed guidance block"):
        sync_project(target, installed)
    (target / AGENTS_FILE).write_text(f"{END}\n{START}\n")
    with pytest.raises(DistributionError, match="malformed guidance block"):
        sync_project(target, installed)


def test_opt_out_removes_block_and_stops_recording(installed: list[InstalledBundle], target: Path) -> None:
    (target / AGENTS_FILE).write_text("# My project\n")
    sync_project(target, installed)
    write_config(target, extra="guidance_block = false")
    result = sync_project(target, installed).to_dict()
    assert {"path": AGENTS_FILE, "action": "update"} in result["actions"]
    assert (target / AGENTS_FILE).read_text() == "# My project\n"
    assert "guidance_block" not in json.loads((target / RECEIPT_PATH).read_text())
    assert sync_project(target, installed).to_dict()["actions"] == []
    # A file that held only the block is removed.
    write_config(target)
    (target / AGENTS_FILE).unlink()
    sync_project(target, installed)
    write_config(target, extra="guidance_block = false")
    assert {"path": AGENTS_FILE, "action": "remove"} in sync_project(target, installed).to_dict()["actions"]
    assert not (target / AGENTS_FILE).exists()


def test_opt_out_leaves_an_edited_block_with_a_warning(installed: list[InstalledBundle], target: Path) -> None:
    sync_project(target, installed)
    agents = target / AGENTS_FILE
    edited = agents.read_text().replace("## devkit", "## mine")
    agents.write_text(edited)
    write_config(target, extra="guidance_block = false")
    result = sync_project(target, installed)
    (notice,) = result.notices
    assert (notice.code, notice.level, notice.target_files) == ("ORPHAN_LEFT", Level.WARNING, (AGENTS_FILE,))
    assert agents.read_text() == edited
    assert all(action.path != AGENTS_FILE for action in result.actions)
    assert "guidance_block" not in json.loads((target / RECEIPT_PATH).read_text())
    assert sync_project(target, installed).to_dict()["notices"] == []


def test_opt_out_from_the_start_writes_nothing(installed: list[InstalledBundle], target: Path) -> None:
    write_config(target, extra="guidance_block = false")
    sync_project(target, installed)
    assert not (target / AGENTS_FILE).exists()
    assert "guidance_block" not in json.loads((target / RECEIPT_PATH).read_text())


def test_invalid_config_and_receipt_values(installed: list[InstalledBundle], target: Path) -> None:
    write_config(target, extra='guidance_block = "no"')
    with pytest.raises(ConfigError, match="guidance_block must be a boolean"):
        sync_project(target, installed)
    write_config(target)
    sync_project(target, installed)
    receipt = json.loads((target / RECEIPT_PATH).read_text())
    receipt["guidance_block"] = "short"
    (target / RECEIPT_PATH).write_text(json.dumps(receipt))
    with pytest.raises(ReceiptError, match="guidance_block: expected a lowercase hex SHA-256"):
        sync_project(target, installed)
    receipt["guidance_block"] = "a" * 64
    receipt["files"][AGENTS_FILE] = {"sha256": "a" * 64, "mode": 0o644}
    (target / RECEIPT_PATH).write_text(json.dumps(receipt))
    with pytest.raises(ReceiptError, match="receipt cannot own installation metadata"):
        sync_project(target, installed)


def test_block_write_is_journaled_and_rolled_back(
    installed: list[InstalledBundle], target: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (target / AGENTS_FILE).write_text("# My project\n")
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
    assert (target / AGENTS_FILE).read_text() == "# My project\n"
    assert not (target / JOURNAL).exists()
    monkeypatch.setattr(transaction, "atomic_write", original)
    assert RecoverProject().execute(target) == 0


def test_cli_check_reports_stale_block(
    installed: list[InstalledBundle], target: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    @contextmanager
    def found():
        yield installed

    monkeypatch.setattr("devkit_dist.features.distribution.usecases.commands.discover_bundles", found)
    runner = CliRunner()
    assert runner.invoke(cli, ["sync", "--workspace-root", str(target)]).exit_code == 0
    assert runner.invoke(cli, ["sync", "--workspace-root", str(target), "--check"]).exit_code == 0
    (target / AGENTS_FILE).unlink()
    result = runner.invoke(cli, ["sync", "--workspace-root", str(target), "--check"])
    assert result.exit_code == 1 and f"[CHANGE: create {AGENTS_FILE}]" in result.stdout
    result = runner.invoke(cli, ["sync", "--workspace-root", str(target), "--check", "--format", "json"])
    assert result.exit_code == 1
    assert {"path": AGENTS_FILE, "action": "create"} in json.loads(result.output)["actions"]
    assert not (target / AGENTS_FILE).exists()
    assert runner.invoke(cli, ["sync", "--workspace-root", str(target)]).exit_code == 0
    assert (target / AGENTS_FILE).exists()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (None, "B\n"),
        ("", "B\n"),
        ("x", "x\n\nB\n"),
        ("x\n", "x\n\nB\n"),
        ("x\n\n", "x\n\nB\n"),
        ("a\nOLD\nb\n", "a\nB\nb\n"),
    ],
)
def test_compose_and_strip(text: str | None, expected: str) -> None:
    block = f"{START}\nbody\n{END}"
    source = text.replace("OLD", f"{START}\nold\n{END}") if text else text
    composed = guidance_block.compose(source, block)
    assert composed == expected.replace("B", block)
    stripped = guidance_block.strip(composed)
    if text in (None, ""):
        assert stripped is None
    elif text == "a\nOLD\nb\n":
        assert stripped == "a\nb\n"
    else:
        assert stripped == "x\n"


@pytest.mark.parametrize(
    "source", ["none", "constitution", "constitution-template", "instruction", "instruction-template", "documents"]
)
def test_context_requirement_agrees_across_entry_paths(tmp_path: Path, source: str) -> None:
    from devkit_dist.features.distribution.usecases.context import GetContext
    from devkit_dist.features.distribution.usecases.playbook_get import GetPlaybook
    from distsupport.distribution import instruction, write_bundle

    manifest = 'schema = 1\nname = "team"\nversion = "0.1.0"\n'
    files = {
        "skills/release/SKILL.md": instruction("release"),
        "run.md": "---\nname: run\ndescription: Run it.\naliases: [old-run]\n---\nRun.\n",
    }
    if source == "documents":
        manifest += 'context_documents = "docs/context"\n'
    if source.startswith("constitution"):
        files["AGENTS.md.jinja" if source.endswith("template") else "AGENTS.md"] = "Shared context.\n"
    manifest += '[[assets]]\nid = "release"\nkind = "skill"\nsource = "skills/release"\n'
    manifest += '[[assets]]\nid = "run"\nkind = "playbook"\nsource = "run.md"\n'
    if source.startswith("instruction"):
        filename = "guide.md.jinja" if source.endswith("template") else "guide.md"
        files[filename] = instruction("guide")
        manifest += f'[[assets]]\nid = "guide"\nkind = "instruction"\nsource = "{filename}"\n'
    manifest += '[presets.bare]\nassets = ["release", "run"]\n'
    item = write_bundle(tmp_path / "source", manifest, files)
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets={"team": ["all"]}, agents=["codex"])

    for preset in ["all", "bare", "all"]:
        update_config(root, presets={"team": [preset]})
        sync_project(root, [item])
        required = source not in {"none", "instruction", "instruction-template"} or (
            source.startswith("instruction") and preset == "all"
        )
        text = (root / AGENTS_FILE).read_text()
        skill = (root / ".agents/skills/release/SKILL.md").read_text()
        assert ("get-context <bundle>" in text) is required
        assert ("<!-- DEVKIT:CONTEXT -->" in skill) is required
        for selector in ["team/run", "team/old-run"]:
            context = GetPlaybook().execute(root, selector).to_dict()["context"]
            assert context == {
                "bundle": "team",
                "argv": ["uv", "run", "devkit", "get-context", "team"],
                "policy": "once-per-agent-context",
                "required": required,
            }
        if source == "documents":
            assert GetContext().execute(root, "team").documents == []
            directory = root / "docs/context"
            directory.mkdir(parents=True, exist_ok=True)
            assert GetContext().execute(root, "team").documents == []
            doc = directory / "guide.md"
            doc.write_text("---\ntitle: Runtime\nsummary: Runtime discovery.\n---\n")
            assert len(GetContext().execute(root, "team").documents) == 1
            doc.rename(directory / "README.md")


def test_mixed_context_sources_and_manifest_validation(tmp_path: Path) -> None:
    from devkit_dist.features.distribution.models.errors import NotSynchronizedError
    from devkit_dist.features.distribution.usecases.playbook_get import GetPlaybook
    from distsupport.distribution import write_bundle

    items = []
    for name, context in [("empty", ""), ("docs", 'context_documents = "missing"\n')]:
        items.append(
            write_bundle(
                tmp_path / name,
                f'schema = 1\nname = "{name}"\nversion = "0.1.0"\n{context}'
                '[[assets]]\nid = "run"\nkind = "playbook"\nsource = "run.md"\n',
                {"run.md": "---\nname: run\ndescription: Run.\n---\nRun.\n"},
            )
        )
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets={"empty": ["all"], "docs": ["all"]}, agents=[])
    sync_project(root, items)
    text = (root / AGENTS_FILE).read_text()
    assert "Before using assets of `docs`, run" in text and "`empty`" not in text
    assert "after context loss; other installed bundles need no load." in text
    assert GetPlaybook().execute(root, "empty/run").context_required is False
    assert GetPlaybook().execute(root, "docs/run").context_required is True
    manifest = root / ".devkit/managed/empty/bundle.toml"
    manifest.write_text(manifest.read_text() + "# modified\n")
    with pytest.raises(NotSynchronizedError):
        GetPlaybook().execute(root, "empty/run")


OPT_OUT = "A skill without a context prerequisite needs no load."


def _opt_out_bundle(tmp_path: Path, *, context: bool = True, exempt: bool = True) -> InstalledBundle:
    from distsupport.distribution import instruction, write_bundle

    files = {
        "skills/stance/SKILL.md": instruction("stance"),
        "skills/release/SKILL.md": instruction("release"),
    }
    switch = "context_prerequisite = false\n" if exempt else ""
    manifest = 'schema = 1\nname = "team"\nversion = "0.1.0"\n'
    manifest += f'[[assets]]\nid = "stance"\nkind = "skill"\nsource = "skills/stance"\n{switch}'
    manifest += '[[assets]]\nid = "release"\nkind = "skill"\nsource = "skills/release"\ninvocation = "user"\n'
    release = ["release"]
    if context:
        files["guide.md"] = instruction("guide")
        manifest += '[[assets]]\nid = "guide"\nkind = "instruction"\nsource = "guide.md"\n'
        release.append("guide")
    manifest += f"[presets.release]\nassets = {json.dumps(release)}\n"
    return write_bundle(tmp_path / "source", manifest, files)


def _context_line(root: Path) -> str:
    return next(
        line
        for line in (block_of(root) or "").splitlines()
        if line.startswith(("- Before using assets of", "- No installed bundle"))
    )


@pytest.mark.contract("CAP-DIST-agent-projections#skill-context-opt-out")
def test_opted_out_skill_deploys_without_the_prerequisite(tmp_path: Path) -> None:
    item = _opt_out_bundle(tmp_path)
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets={"team": ["all"]}, agents=["claude-code", "codex"])
    sync_project(root, [item])
    source = item.bundle.root
    stance = (source / "skills/stance/SKILL.md").read_bytes()
    for rel in [
        ".devkit/managed/team/skills/stance/SKILL.md",
        ".claude/skills/stance/SKILL.md",
        ".agents/skills/stance/SKILL.md",
    ]:
        data = (root / rel).read_bytes()
        assert b"<!-- DEVKIT:CONTEXT -->" not in data, rel
        assert data == stance, rel
    for rel in [
        ".devkit/managed/team/skills/release/SKILL.md",
        ".claude/skills/release/SKILL.md",
        ".agents/skills/release/SKILL.md",
    ]:
        assert b"<!-- DEVKIT:CONTEXT -->" in (root / rel).read_bytes(), rel
    assert b"disable-model-invocation: true" in (root / ".claude/skills/release/SKILL.md").read_bytes()
    assert "allow_implicit_invocation: false" in (root / ".agents/skills/release/agents/openai.yaml").read_text()
    assert "<!-- DEVKIT:CONTEXT -->" in (root / ".agents/skills/release/SKILL.md").read_text()
    # sync, sync --check and status plan from the same inventory: a second sync changes nothing.
    assert sync_project(root, [item]).to_dict()["actions"] == []


@pytest.mark.contract("CAP-DIST-agent-projections#skill-context-opt-out")
@pytest.mark.contract("CAP-DIST-manifest-spec#skill-context-switch")
def test_a_project_override_keeps_the_manifest_context_switch(tmp_path: Path) -> None:
    from devkit_dist.features.distribution.services.installation.overrides import override_rel
    from distsupport.distribution import instruction

    item = _opt_out_bundle(tmp_path)
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets={"team": ["all"]}, agents=["claude-code", "codex"])
    sync_project(root, [item])
    overrides = {}
    for skill in ["stance", "release"]:
        path = root / override_rel("team", f"skills/{skill}/SKILL.md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(instruction(skill, "Overridden by the project.\n"))
        overrides[skill] = path.read_bytes()
    sync_project(root, [item])
    for host in [".claude/skills", ".agents/skills"]:
        stance = (root / host / "stance/SKILL.md").read_bytes()
        assert stance == overrides["stance"], host
        assert b"<!-- DEVKIT:CONTEXT -->" not in stance, host
        release = (root / host / "release/SKILL.md").read_bytes()
        assert b"Overridden by the project." in release, host
        assert b"<!-- DEVKIT:CONTEXT -->" in release, host
    assert sync_project(root, [item]).to_dict()["actions"] == []


@pytest.mark.contract("CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md")
@pytest.mark.parametrize(
    ("context", "exempt", "preset", "sentence", "context_line"),
    [
        (True, True, "all", True, True),
        (True, False, "all", False, True),
        (True, True, "release", False, True),  # the opted-out skill is not selected
        (False, True, "all", False, False),  # no context source: the no-load-required form
    ],
)
def test_root_block_names_the_opt_out_only_for_a_selected_exempt_skill(
    tmp_path: Path, context: bool, exempt: bool, preset: str, sentence: bool, context_line: bool
) -> None:
    item = _opt_out_bundle(tmp_path, context=context, exempt=exempt)
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets={"team": [preset]}, agents=["codex"])
    sync_project(root, [item])
    line = _context_line(root)
    assert ("get-context <bundle>" in line) is context_line
    assert line.endswith("after context loss. " + OPT_OUT) is sentence
    assert (OPT_OUT in (root / AGENTS_FILE).read_text()) is sentence
    if not context_line:
        assert line == "- No installed bundle needs a context load."
    assert sync_project(root, [item]).to_dict()["actions"] == []
    sync_project(root, [], deselect=["team"])
    text = (root / AGENTS_FILE).read_text()
    assert "No bundle is selected" in text and OPT_OUT not in text


def test_render_places_the_opt_out_in_the_context_form_only() -> None:
    assert OPT_OUT in guidance_block.render(["team"], context_bundles=["team"], context_exempt=True)
    assert OPT_OUT not in guidance_block.render(["team"], context_bundles=["team"])
    assert OPT_OUT not in guidance_block.render(["team"], context_bundles=[], context_exempt=True)
    assert OPT_OUT not in guidance_block.render([], context_bundles=[], context_exempt=True)


def test_render_names_only_context_bundles_and_states_the_managed_rule_once() -> None:
    def context_line(bundles: list[str], context: list[str]) -> str:
        return guidance_block.render(bundles, context_bundles=context).splitlines()[3]

    mixed = context_line(["docs", "style"], ["docs"])
    assert mixed.startswith("- Before using assets of `docs`, run ") and "`style`" not in mixed
    assert mixed.endswith("again after context loss; other installed bundles need no load.")
    assert context_line(["docs", "spec"], ["docs", "spec"]).endswith("again after context loss.")
    assert context_line(["style"], []) == "- No installed bundle needs a context load."
    assert context_line([], []).startswith("- No bundle is selected.")
    block = guidance_block.render(["docs"], ["- Fragment."], context_bundles=["docs"])
    assert block.splitlines()[-3:] == [
        "- `devkit sync` manages this block: edit only outside its markers, and never edit `.devkit/managed/` or"
        " projected agent files; change the source bundle or use `devkit override`.",
        "- Fragment.",
        END,
    ]
    assert block.count("devkit sync") == 1
