"""The ``devkit`` guide bundle shipped inside devkit-dist: distribution guidance only.

The harness guidance (rules, gates, workflows, ``devkit run``) ships with devkit-agt in the ``harness`` bundle
(``ADR-dist-bundles-compatibility``), so a standalone installation deploys no directive it cannot follow. The
generic development subagents, ``role-worker`` among them, ship in devkit-essential's ``essential`` bundle
(``ADR-essential-delegation-package``).
"""

from __future__ import annotations

import re
import tomllib
from importlib import resources
from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.errors import SelectionError
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.usecases.context import GetContext
from devkit_dist.features.distribution.usecases.playbook_get import GetPlaybook
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

INSTRUCTIONS = ["consumption", "in-repo-bundle"]
# Occasional procedures: retrieved with `devkit playbook get`, never listed by get-context.
PLAYBOOKS = ["content-snapshot"]
# Commands of devkit-agt: never a directive of this bundle.
HARNESS_COMMANDS = ("devkit rules", "devkit gate", "devkit workflow", "devkit run", "devkit worktree")


def _root() -> Path:
    path = resources.files("devkit_dist.bundles.devkit").joinpath("bundle")
    assert isinstance(path, Path)
    return path


def test_guide_bundle_is_valid_and_its_default_holds_instructions_and_playbooks() -> None:  # AC-02
    bundle = load_bundle(_root())
    assert bundle.name == "devkit"
    assert bundle.default_preset == "core" and bundle.auto_select
    assert bundle.preset_names == ["all", "core"]
    assert bundle.select(["core"]) == {*INSTRUCTIONS, *PLAYBOOKS} == {asset.id for asset in bundle.assets}
    kinds = {asset.id: asset.kind for asset in bundle.assets}
    assert kinds == {**dict.fromkeys(INSTRUCTIONS, "instruction"), **dict.fromkeys(PLAYBOOKS, "playbook")}
    assert not (_root() / "subagents").exists()
    assert bundle.constitution is not None
    constitution = bundle.constitution.read_text("utf-8")
    assert len(constitution.splitlines()) <= 100
    # get-context returns the instruction catalog next to the constitution; the constitution does not repeat it.
    assert not any(f"`{name}`:" in constitution for name in INSTRUCTIONS)


def test_the_bundle_names_no_harness_command() -> None:
    files = [
        _root() / "AGENTS.md",
        *sorted(_root().glob("instructions/*.md")),
        *sorted(_root().glob("playbooks/**/*.md")),
    ]
    found = {
        str(path.relative_to(_root())): [cmd for cmd in HARNESS_COMMANDS if cmd in path.read_text("utf-8")]
        for path in files
    }
    assert {name: commands for name, commands in found.items() if commands} == {}


def test_a_devkit_only_project_receives_no_subagent(tmp_path: Path) -> None:  # SPEC-generic-subagents AC-04
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"devkit": ["core"]}, agents=["claude-code", "codex", "antigravity"])
    sync_project(target, [InstalledBundle("devkit-dist", "0.1.0", load_bundle(_root()))])
    assert (target / ".devkit/managed/devkit/instructions/consumption.md").is_file()
    for directory in (".claude/agents", ".codex/agents", ".agents/agents", ".devkit/managed/devkit/subagents"):
        assert not (target / directory).exists(), directory


def test_the_constitution_keeps_the_distribution_contracts() -> None:
    constitution = (_root() / "AGENTS.md").read_text("utf-8")
    for directive in (
        "`devkit-playbook`",  # playbooks are explicit
        "`devkit add <bundle>[:<preset>]`",  # selection
        "`devkit remove <bundle>`",
    ):
        assert directive in constitution, directive
    assert_rule(constitution, "instruction body", "only when", "header", "matches")  # instruction bodies on demand
    # The receipt-commit rule is the harness constitution's; `consumption` commits every tracked path for devkit alone.
    assert "installation.json" not in constitution
    assert "Snapshot gates" not in constitution  # the snapshot-gate contract is the harness's


def test_the_consumption_instruction_commits_every_tracked_path() -> None:
    # Without the harness bundle this is the only commit rule a devkit-only project reads.
    text = (_root() / "instructions/consumption.md").read_text("utf-8")
    assert_rule(text, "`.devkit/installation.json`", "yes")
    assert_rule(text, "Commit", "tracked paths", "change")


def test_the_in_repo_instruction_owns_the_asset_kind_choice() -> None:
    text = (_root() / "instructions/in-repo-bundle.md").read_text("utf-8")
    header = text.split("---", 2)[1]
    assert "kind" in header
    for kind, path in (
        ("rule", "rules/<slug>/"),
        ("gate", "gates/<slug>/"),
        ("skill", "skills/<slug>/SKILL.md"),
        ("subagent", "subagents/<slug>.md"),
        ("playbook", "playbooks/<slug>.md"),
        ("instruction", "instructions/<slug>.md"),
    ):
        assert_rule(text, f"-> {kind} {path}")  # the decision row names the kind and its source path
    assert_rule(text, "`document`", "`guidance`", "`hook`")


def test_the_snapshot_procedure_is_a_playbook_outside_the_context(tmp_path: Path) -> None:
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"devkit": ["core"]}, agents=[])
    sync_project(target, [InstalledBundle("devkit-dist", "0.1.0", load_bundle(_root()))])
    playbook = GetPlaybook().execute(target, "devkit/content-snapshot")
    assert playbook.id == "content-snapshot"
    for command in ("uv run devkit bundle snapshot", "uv run devkit bundle refresh"):
        assert command in playbook.body, command


def test_a_listed_instruction_leads_to_the_snapshot_playbook() -> None:
    # The playbook has no always-listed header, so the in-repo-bundle header and body name it.
    text = (_root() / "instructions/in-repo-bundle.md").read_text("utf-8")
    header = text.split("---")[1]
    assert_rule(header, "copying a shared content provider into the repository")
    assert_rule(text, "`devkit/content-snapshot` playbook", "playbook get", "once the user confirms")


def test_the_in_repo_example_never_declares_both_devkit_requirements() -> None:
    text = (_root() / "instructions/in-repo-bundle.md").read_text("utf-8")
    blocks = [block for block in re.findall(r"```toml\n(.*?)```", text, re.DOTALL) if "[dependency-groups]" in block]
    groups = [
        dependencies
        for block in blocks
        for table in [tomllib.loads(block)]
        for dependencies in table.get("dependency-groups", {}).values()
    ]
    assert groups, "the example declares a dependency group"
    for dependencies in groups:
        names = {re.split(r"[\s\[@=<>]", dependency, maxsplit=1)[0] for dependency in dependencies}
        assert not {"devkit-dist", "devkit-agt"} <= names
    assert_rule(text, "`devkit-agt`", "instead of", "`devkit-dist`")


@pytest.mark.parametrize("presets", [["core", "run"], ["run"]])
def test_the_run_preset_left_the_bundle(tmp_path: Path, presets: list[str]) -> None:
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"devkit": presets}, agents=[])
    with pytest.raises(SelectionError) as raised:
        sync_project(target, [InstalledBundle("devkit-dist", "0.1.0", load_bundle(_root()))])
    assert raised.value.code == "SELECTION_INVALID"
    assert raised.value.fix == "uv run devkit status --bundles"
    assert raised.value.target_files == (".devkit/config.toml",)
    assert raised.value.details == (
        "uv run devkit sync --preset devkit:all",
        "uv run devkit sync --preset devkit:core",
    )


def test_the_all_preset_deploys_no_run_guidance(tmp_path: Path) -> None:
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"devkit": ["all"]}, agents=[])
    sync_project(target, [InstalledBundle("devkit-dist", "0.1.0", load_bundle(_root()))])
    assert not (target / ".devkit/managed/devkit/instructions/devkit-run.md").exists()
    assert "devkit run" not in (target / "AGENTS.md").read_text()


def test_guide_bundle_context_delivers_constitution_and_headers(tmp_path: Path) -> None:
    bundle = load_bundle(_root())
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"devkit": ["core"]}, agents=[])
    sync_project(target, [InstalledBundle("devkit", "0.1.0", bundle)])
    context = GetContext().execute(target, "devkit").to_dict()
    assert context["constitution"] and "`devkit-playbook`" in context["constitution"]
    headers = {entry["header"].split("\n", 1)[0] for entry in context["instructions"]}
    assert headers == {f"name: {name}" for name in INSTRUCTIONS}
    for entry in context["instructions"]:
        header = entry["header"]
        assert "description: Read before" in header
        assert header.isascii(), header
        assert Path(entry["path"]).is_file()


def test_an_unsynchronized_bundle_names_a_runnable_fix_and_the_synchronized_bundles(tmp_path: Path) -> None:
    target = tmp_path / "consumer"
    target.mkdir()
    update_config(target, presets={"devkit": ["core"]}, agents=[])
    sync_project(target, [InstalledBundle("devkit", "0.1.0", load_bundle(_root()))])
    with pytest.raises(SelectionError) as raised:
        GetContext().execute(target, "nope")
    # One exact command, never a guess such as `devkit add nope` for a name that may not exist.
    assert raised.value.fix == "uv run devkit status --bundles"
    assert raised.value.details == ("synchronized bundles: devkit",)
