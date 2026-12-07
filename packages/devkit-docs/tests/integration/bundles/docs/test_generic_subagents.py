"""The docs bundle's generic development subagents and its ``doc-writer`` role file.

``ADR-generic-subagents-in-docs-bundle``: one subagent per host permission set, specialized by role files the caller
names at spawn time; no body loads a bundle's context.
"""

from __future__ import annotations

import inspect
import re
import tomllib
from pathlib import Path
from typing import Any

import pytest
import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.bundles.subagents import read_contract, render_projection
from devkit_dist.features.distribution.services.installation import config
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_docs/bundles/docs/bundle"
GENERIC = ("role-worker", "scout", "reviewer", "implementer")
HOSTS = ("claude-code", "codex", "antigravity")
WRITE_TOOLS = ["view_file", "grep_search", "replace_file_content", "run_command"]
READ_TOOLS = ["view_file", "grep_search", "run_command"]
# host -> (status, native settings) per subagent; the projections add the Antigravity fixed keys.
EXPECTED: dict[str, dict[str, tuple[str, dict[str, Any]]]] = {
    "role-worker": {
        "claude-code": (
            "native",
            {"tools": ["Read", "Grep", "Glob", "Bash", "Edit", "Write", "WebSearch", "WebFetch", "Agent"]},
        ),
        "codex": ("emulated", {"sandbox_mode": "workspace-write"}),
        "antigravity": ("unverified", {"tools": WRITE_TOOLS, "commandExecutionPolicy": "sandbox"}),
    },
    "scout": {
        "claude-code": ("native", {"tools": ["Read", "Grep", "Glob", "WebSearch", "WebFetch", "Bash"]}),
        "codex": ("emulated", {"sandbox_mode": "read-only"}),
        "antigravity": ("native", {"tools": READ_TOOLS, "commandExecutionPolicy": "sandbox"}),
    },
    "reviewer": {
        "claude-code": ("native", {"tools": ["Read", "Grep", "Glob", "Bash"], "disallowedTools": ["Write", "Edit"]}),
        "codex": ("emulated", {}),
        "antigravity": ("native", {"tools": READ_TOOLS, "commandExecutionPolicy": "sandbox"}),
    },
    "implementer": {
        "claude-code": ("emulated", {"tools": ["Read", "Grep", "Glob", "Write", "Edit", "Bash"]}),
        "codex": ("emulated", {"sandbox_mode": "workspace-write"}),
        "antigravity": ("unverified", {"tools": WRITE_TOOLS, "commandExecutionPolicy": "sandbox"}),
    },
}
PROJECTIONS = {
    "claude-code": ".claude/agents/{}.md",
    "codex": ".codex/agents/{}.toml",
    "antigravity": ".agents/agents/{}.md",
}


def _contract(name: str) -> Any:
    return read_contract((BUNDLE / f"subagents/{name}.md").read_bytes(), "docs", name)


def _projection(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text()
    if path.suffix == ".toml":
        metadata = tomllib.loads(text)
        return metadata, metadata.pop("developer_instructions")
    _, head, prompt = text.split("---\n", 2)
    return yaml.safe_load(head), prompt


@pytest.fixture(scope="module")
def synced(tmp_path_factory: pytest.TempPathFactory) -> Path:
    target = tmp_path_factory.mktemp("consumer")
    update_config(target, presets={"docs": ["core"]}, agents=list(HOSTS))
    sync_project(target, [InstalledBundle("devkit-docs", "0.1.0", load_bundle(BUNDLE))])
    return target


@pytest.mark.contract("CAP-DIST-agent-projections#generic-subagents")
@pytest.mark.parametrize("name", GENERIC)
@pytest.mark.parametrize("host", HOSTS)
def test_the_core_preset_projects_each_generic_subagent(synced: Path, name: str, host: str) -> None:
    status, settings = EXPECTED[name][host]
    metadata, prompt = _projection(synced / PROJECTIONS[host].format(name))
    fixed = {"subagent": True, "mainAgent": False} if host == "antigravity" else {}
    description = f"{_contract(name).title}. {_contract(name).description}"
    model = {"model": metadata["model"]} if name == "scout" else {}  # scout's compact level resolves a model
    assert metadata == {"name": name, "description": description, **fixed, **settings, **model}
    assert f"Role contract: `.devkit/managed/docs/subagents/{name}.md`." in prompt
    assert f"Host projection: {status}." in prompt


@pytest.mark.contract("CAP-DIST-agent-projections#generic-subagents")
def test_the_receipt_records_the_generic_subagents_under_docs(synced: Path) -> None:
    receipt = read_receipt(synced)
    assert receipt is not None
    # The brief-only ``moonshot`` is the docs bundle's only subagent outside the generic set.
    assert {a.id for a in receipt.assets("subagent") if a.bundle == "docs"} == {*GENERIC, "moonshot"}
    roles = next(a for a in receipt.assets("document") if a.bundle == "docs" and a.id == "roles")
    assert roles.paths == (".devkit/managed/docs/roles/doc-writer.md",)
    assert (synced / ".devkit/managed/docs/roles/doc-writer.md").is_file()


@pytest.mark.contract("CAP-DIST-agent-projections#generic-subagents")
@pytest.mark.parametrize("name", GENERIC)
def test_only_scout_sets_a_level_and_no_contract_sets_a_model(name: str) -> None:
    contract = _contract(name)
    assert contract.level == ("compact" if name == "scout" else None)
    assert contract.skill is None
    for block in contract.hosts.values():
        assert not {"model", "effort", "model_reasoning_effort"} & dict(block.settings).keys()
    assert dict(contract.extensions) == {"x-git-actions": ["read"]}


@pytest.mark.contract("CAP-DIST-agent-projections#role-file-assignment")
@pytest.mark.parametrize("name", GENERIC)
def test_each_generic_subagent_follows_the_named_role_file(name: str) -> None:
    body = _contract(name).body
    assert_rule(body, "prompt names a role file", "read it before any other action", "assignment contract")
    assert_rule(body, "missing or unreadable", "stop", "return that cause")
    assert_rule(body, "names no role file", "treat the prompt as the assignment")
    assert_rule(body, "Markdown grants no tool or sandbox permission")
    listing = f"{name} {_contract(name).title} {_contract(name).description}".lower()
    for word in ("spec", "devkit", "bundle", "skill", "uiux"):
        assert word not in listing, (name, word)
    assert "get-context" not in body and ".devkit/managed/spec/" not in body


@pytest.mark.contract("CAP-DIST-agent-projections#role-file-assignment")
def test_role_worker_delegates_only_independent_work() -> None:
    body = _contract("role-worker").body
    assert_rule(body, "delegate only work that is independent")
    assert_rule(body, "prefer", "`role-worker`", "fitting dedicated subagent", "over `general-purpose`")
    assert_rule(body, "wait for every child")


@pytest.mark.contract("CAP-DIST-agent-projections#overlay-precedence")
@pytest.mark.parametrize("name", GENERIC)
def test_each_generic_subagent_states_the_overlay_precedence(name: str) -> None:
    body = _contract(name).body
    assert_rule(body, "host tool block", "before any text", "widens")
    assert_rule(body, "role file and the payload", "narrow", "return fields", "neither widens")
    assert_rule(body, "payload contradicts the role file", "`needs_input`")


@pytest.mark.contract("CAP-DIST-agent-projections#fixed-variant-limits")
def test_each_variant_states_its_fixed_limit() -> None:
    assert_rule(
        _contract("reviewer").body,
        "modify, stage and commit nothing",
        "throwaway probes",
        "probe path class your role file permits",
        "instance the payload names",
    )
    assert_rule(
        _contract("scout").body, "write nothing", "artifact path class your role file permits", "instance the payload"
    )
    implementer = _contract("implementer").body
    assert_rule(implementer, "edit only your assigned paths")
    assert_rule(implementer, "do not delegate")


@pytest.mark.contract("CAP-DIST-agent-projections#reviewer-host-settings")
def test_the_reviewer_inherits_the_parent_sandbox_and_rests_on_the_snapshot() -> None:
    contract = _contract("reviewer")
    assert "sandbox_mode" not in dict(contract.hosts["codex"].settings)
    assert_rule(contract.body, "every host", "write boundary", "caller's before/after snapshot comparison")


def _role_file(name: str) -> tuple[dict[str, Any], str]:
    _, head, body = (BUNDLE / f"roles/{name}.md").read_text().split("---\n", 2)
    return yaml.safe_load(head), body


@pytest.mark.contract("CAP-DOCS-document-model#doc-writer-role")
def test_the_doc_writer_role_runs_on_the_implementer() -> None:
    metadata, body = _role_file("doc-writer")
    assert metadata == {"role": "doc-writer", "subagent": "implementer"}
    assert_rule(body, "`uv run devkit get-context docs`", "once")
    assert_rule(body, "writing instruction", "document kind", "template")
    assert_rule(body, "brief", "purpose", "reader", "settled decisions", "non-goals")
    assert_rule(body, "critique", "caller")
    assert ".devkit/managed/spec/" not in body
    assert {path.name for path in (BUNDLE / "roles").iterdir()} == {"doc-writer.md"}


@pytest.mark.contract("CAP-DOCS-document-model#doc-writer-route")
def test_document_writing_routes_a_delegated_draft_to_the_doc_writer() -> None:
    text = (BUNDLE / "instructions/document-writing.md").read_text()
    assert_rule(text, "delegate a document draft", "`implementer`", "`doc-writer` role file")
    assert "../roles/doc-writer.md" in text


def test_config_help_role_override_example_names_a_shipped_generic_subagent() -> None:
    """The ``[subagents.roles]`` help example must name an identity sync accepts (a common docs subagent)."""
    examples = re.findall(r'\{"([a-z-]+):([a-z-]+)" = \{level', inspect.getsource(config))
    assert examples, "the config help shows no role override example"
    assets = {asset.id: asset for asset in load_bundle(BUNDLE).assets}
    for bundle_name, asset_id in examples:
        assert bundle_name == "docs", f"{bundle_name}:{asset_id} names a bundle other than the generic subagents' docs"
        assert asset_id in GENERIC
        assert assets[asset_id].kind == "subagent" and "common" in dict(assets[asset_id].sources)


def _generic(name: str) -> dict[str, Any]:
    """The frontmatter of the generic subagent ``name``."""
    return yaml.safe_load((BUNDLE / f"subagents/{name}.md").read_text().split("---\n", 2)[1])


def test_support_roles_shell_access() -> None:
    # The spec support roles run on these generic subagents; their host blocks carry the shell and web access.
    scout = _generic("scout")["hosts"]
    assert "Bash" in scout["claude-code"]["tools"]
    # The scout role file admits external sources: discovering them needs WebSearch, and the role stays read-only.
    assert {"WebSearch", "WebFetch"} <= set(scout["claude-code"]["tools"])
    assert not {"Write", "Edit"} & set(scout["claude-code"]["tools"])
    assert "run_command" in scout["antigravity"]["tools"]
    assert scout["antigravity"]["commandExecutionPolicy"] == "sandbox"
    reviewer = _generic("reviewer")["hosts"]
    assert reviewer["claude-code"]["tools"] == ["Read", "Grep", "Glob", "Bash"]
    assert reviewer["claude-code"]["disallowedTools"] == ["Write", "Edit"]
    assert "sandbox_mode" not in reviewer["codex"]  # the parent's sandbox: tests need a writable cache
    assert "run_command" in reviewer["antigravity"]["tools"]
    assert reviewer["antigravity"]["commandExecutionPolicy"] == "sandbox"


@pytest.mark.parametrize(
    "host,expected_model", [("claude-code", "haiku"), ("codex", "gpt-6-luna"), ("antigravity", "flash")]
)
def test_scout_projection_selects_lightweight_family_and_omits_effort(host: str, expected_model: str) -> None:
    contract = read_contract((BUNDLE / "subagents/scout.md").read_bytes(), "scout", "scout")
    rendered = render_projection(host, contract, "contract.md")
    assert rendered is not None
    metadata = (
        tomllib.loads(rendered.decode()) if host == "codex" else yaml.safe_load(rendered.decode().split("---\n")[1])
    )
    assert metadata["model"] == expected_model
    assert not {"effort", "model_reasoning_effort", "level"} & metadata.keys()
