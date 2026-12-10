import tomllib
from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).parents[3]
SOURCE = PACKAGE / "src"
PROJECT = tomllib.loads((PACKAGE / "pyproject.toml").read_text())["project"]
ENTRY_POINTS: dict[str, str] = PROJECT["entry-points"]["devkit.bundles"]
DEVKIT_PROJECT = tomllib.loads((PACKAGE.parent / "devkit/pyproject.toml").read_text())["project"]


def _bundle_root(module: str) -> Path:
    return SOURCE.joinpath(*module.split(".")) / "bundle"


@pytest.mark.parametrize("name", sorted(ENTRY_POINTS))
def test_registered_bundle_loads_under_its_entry_point_name(name: str) -> None:
    bundle = load_bundle(_bundle_root(ENTRY_POINTS[name]))
    assert bundle.name == name
    manifest = tomllib.loads((_bundle_root(ENTRY_POINTS[name]) / "bundle.toml").read_text())
    assert bundle.version == manifest["version"]


@pytest.mark.parametrize("name", sorted(ENTRY_POINTS))
def test_catalog_bundle_is_opt_in_with_a_default_preset(name: str) -> None:
    bundle = load_bundle(_bundle_root(ENTRY_POINTS[name]))
    assert not bundle.auto_select, "catalog bundles are deployed only once a project selects them"
    assert bundle.default_preset is not None, "`devkit add <bundle>` must work without naming a preset"


def test_every_bundle_directory_is_registered() -> None:
    found = {path.parent for path in SOURCE.rglob("bundle/bundle.toml")}
    assert found == {_bundle_root(module) for module in ENTRY_POINTS.values()}


def test_catalog_names_do_not_collide_with_devkit_builtins() -> None:
    assert not set(ENTRY_POINTS) & set(DEVKIT_PROJECT["entry-points"]["devkit.bundles"])


@pytest.mark.parametrize("language", ["auto", "ko"])
def test_response_style_deploys_configured_language(tmp_path: Path, language: str) -> None:
    from devkit_dist.features.distribution.services.installation.config import update_config
    from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
    from devkit_dist.features.distribution.usecases.sync import sync_project

    bundle = load_bundle(_bundle_root(ENTRY_POINTS["response-style"]))
    update_config(tmp_path, agents=["codex", "claude-code", "antigravity"], presets={"response-style": ["all"]})
    path = tmp_path / ".devkit/config.toml"
    path.write_text(path.read_text() + f'\n[bundles.response-style.variables]\nlanguage = "{language}"\n')
    sync_project(tmp_path, [InstalledBundle("devkit-catalog", PROJECT["version"], bundle)])
    target = tmp_path / ".devkit/managed/response-style/skills/response-style/SKILL.md"
    text = target.read_text()
    assert "{{" not in text and "{%" not in text
    guidance = (tmp_path / "AGENTS.md").read_text()
    assert_rule(guidance, "read and apply", "`response-style`")
    assert ".devkit/managed/response-style/instructions/" not in guidance
    assert ("Use ko as the default" if language == "ko" else "Use the language of the user's current request") in text
    assert "default conversation language" not in guidance
    assert "→ **Core sentence.** Explanation" in guidance
    assert "# Reply style" in text
    assert "→ **Core sentence.** Supporting explanation." in text
    assert_rule(text, "workflow formats", "precedence")
    assert_rule(text, "only", "artifact", "without framing")
    assert_rule(text, "work report", "finished", "remains")
    assert_rule(text, "repository and task language", "deliverables")
    assert (
        "unless the user explicitly requests another language" in text
        if language == "ko"
        else ("unless they explicitly request another language" in text)
    )
    for directory in (".agents/skills", ".claude/skills"):
        projected = tmp_path / directory / "response-style/SKILL.md"
        assert projected.is_file()
        assert projected.read_text() == text
    assert not (tmp_path / ".devkit/managed/response-style/instructions/response-style.md").exists()


def test_response_style_has_one_bounded_guidance_pointer() -> None:
    root = _bundle_root(ENTRY_POINTS["response-style"])
    pointers = list((root / "guidance").glob("*.md"))
    assert len(pointers) == 1
    pointer = pointers[0].read_bytes()
    assert pointer.endswith(b"\n")
    assert len(pointer) <= 300


SWEEP = (
    "SKILL.md",
    "references/cli-surface.md",
    "references/refactor.md",
    "references/performance.md",
    "references/tests.md",
    "references/docs-drift.md",
)


@pytest.mark.contract("CAP-DLV-maintenance-sweep#one-sweep-playbook")
def test_maintenance_ships_one_sweep_playbook_with_only_the_all_preset() -> None:  # SPEC-maintenance-sweep AC-01
    bundle = load_bundle(_bundle_root(ENTRY_POINTS["maintenance"]))
    assert bundle.default_preset == "all"
    assert not bundle.presets
    assert [(asset.id, asset.kind, asset.sources) for asset in bundle.assets] == [
        ("sweep", "playbook", (("common", "playbooks/sweep"),))
    ]
    playbooks = _bundle_root(ENTRY_POINTS["maintenance"]) / "playbooks"
    assert {path.relative_to(playbooks).as_posix() for path in playbooks.rglob("*") if path.is_file()} == {
        f"sweep/{name}" for name in SWEEP
    }


@pytest.mark.contract("CAP-DLV-maintenance-sweep#one-sweep-playbook")
def test_maintenance_selection_deploys_and_finds_the_sweep(tmp_path: Path) -> None:  # SPEC-maintenance-sweep AC-01
    from devkit_dist.features.distribution.services.installation.config import update_config
    from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
    from devkit_dist.features.distribution.usecases.playbook_get import GetPlaybook
    from devkit_dist.features.distribution.usecases.playbook_search import SearchPlaybooks
    from devkit_dist.features.distribution.usecases.sync import sync_project

    bundle = load_bundle(_bundle_root(ENTRY_POINTS["maintenance"]))
    installed = [InstalledBundle("devkit-catalog", PROJECT["version"], bundle)]
    update_config(tmp_path, agents=["codex"], presets={})
    sync_project(tmp_path, installed)
    assert not (tmp_path / ".devkit/managed/maintenance").exists()
    update_config(tmp_path, agents=["codex"], presets={"maintenance": ["all"]})
    sync_project(tmp_path, installed)
    root = tmp_path / ".devkit/managed/maintenance"
    assert {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()} == {
        "bundle.toml",
        *(f"playbooks/sweep/{name}" for name in SWEEP),
    }
    result = SearchPlaybooks().execute(tmp_path, "sweep", mode="lexical")
    assert any(item.id == "sweep" and item.bundle == "maintenance" for item in result.results)
    exact = GetPlaybook().execute(tmp_path, "maintenance/sweep")
    assert exact.name == "sweep"
    assert exact.body.strip()
    assert not (tmp_path / "materials").exists()
    assert not (root / "skills").exists()


def _collapsed(text: str) -> str:
    return " ".join(text.split())


@pytest.mark.contract("CAP-CLI-agent-cli-toolkit#opt-in-bundle")
def test_cli_tool_deploys_its_guide_and_rules_only_when_selected(tmp_path: Path) -> None:  # SPEC-cli-toolkit AC-12
    from devkit_agt.features.rules import RuleRegistry, resolve_managed_rules
    from devkit_dist.features.distribution.services.installation.config import update_config
    from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
    from devkit_dist.features.distribution.usecases.sync import sync_project

    installed = [
        InstalledBundle("devkit-catalog", PROJECT["version"], load_bundle(_bundle_root(ENTRY_POINTS["cli-tool"])))
    ]
    update_config(tmp_path, agents=["codex"])
    sync_project(tmp_path, installed)
    assert not (tmp_path / ".devkit/managed/cli-tool").exists()

    update_config(tmp_path, agents=["codex"], presets={"cli-tool": ["all"]})
    sync_project(tmp_path, installed)
    managed = tmp_path / ".devkit/managed/cli-tool"
    assert (managed / "instructions/cli-tool-structure.md").is_file()
    rules = resolve_managed_rules(tmp_path)
    registry = RuleRegistry()
    registry.discover_from_packages(rules.packages)
    assert not rules.errors and not registry.errors
    assert {rule.id for rule in registry.get_all()} == {
        "RULE-cli-tool-layout",
        "RULE-cli-tool-layers",
        "RULE-cli-tool-command-boundary",
        "RULE-cli-tool-library-output",
        "RULE-cli-tool-heavy-imports",
    }


@pytest.mark.contract("CAP-CLI-agent-cli-toolkit#opt-in-bundle")
def test_cli_tool_guide_preset_has_no_rules() -> None:
    bundle = load_bundle(_bundle_root(ENTRY_POINTS["cli-tool"]))
    assert bundle.default_preset == "all"
    assert tuple(bundle.presets["guide"]) == ("cli-tool-structure",)


@pytest.mark.contract("CAP-HARN-command-design#selection")
def test_command_design_is_conditional_instruction_only(tmp_path: Path) -> None:
    from devkit_dist.features.distribution.services.installation.config import update_config
    from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
    from devkit_dist.features.distribution.usecases.context import GetContext
    from devkit_dist.features.distribution.usecases.sync import sync_project

    bundle = load_bundle(_bundle_root(ENTRY_POINTS["command-design"]))
    installed = [InstalledBundle("devkit-catalog", PROJECT["version"], bundle)]
    update_config(tmp_path, agents=["codex", "claude-code"])
    initial = sync_project(tmp_path, installed)
    assert not any(asset.bundle == "command-design" for asset in initial.assets)
    update_config(tmp_path, presets={"command-design": ["core"]})
    result = sync_project(tmp_path, installed)
    assets = [asset for asset in result.assets if asset.bundle == "command-design"]
    assert [(asset.id, asset.kind) for asset in assets] == [("command-design", "instruction")]
    assert all(path.startswith(".devkit/managed/") for asset in assets for path in asset.paths)
    context = GetContext().execute(tmp_path, "command-design")
    assert context.constitution is None
    assert len(context.instructions) == 1
    instruction = context.instructions[0]
    assert "description:" in instruction.header
    assert "# Design command entry points" not in instruction.header
    assert Path(instruction.path).is_file()
    assert not (tmp_path / ".agents/skills/command-design").exists()


@pytest.mark.contract("CAP-HARN-command-design#conditional-context")
def test_command_design_description_names_its_trigger_and_body_loads_on_demand(tmp_path: Path) -> None:
    from devkit_dist.features.distribution.services.installation.config import update_config
    from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
    from devkit_dist.features.distribution.usecases.context import GetContext
    from devkit_dist.features.distribution.usecases.sync import sync_project

    root = _bundle_root(ENTRY_POINTS["command-design"])
    header, body = (root / "instructions/command-design.md").read_text().split("\n---\n", 1)
    description = _collapsed(header.split("description:", 1)[1])
    assert_rule(description, "Read before", "creating", "configuring", "extending")

    update_config(tmp_path, agents=["codex"], presets={"command-design": ["core"]})
    sync_project(tmp_path, [InstalledBundle("devkit-catalog", PROJECT["version"], load_bundle(root))])
    (instruction,) = GetContext().execute(tmp_path, "command-design").instructions
    assert description in _collapsed(instruction.header)
    first_body_line = next(line for line in body.splitlines() if line.strip())
    assert first_body_line not in instruction.header
    assert Path(instruction.path).read_text().split("\n---\n", 1)[1] == body
