"""The ``essential`` bundle's brief-only ``moonshot`` subagent.

A dedicated subagent outside the generic role-file set whose body is its whole contract; Claude Code withholds file
reads and repository instructions, Codex relies on the brief and Antigravity gets no file.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Any

import pytest
import yaml
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.bundles.subagents import read_contract
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).resolve().parents[4]
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
DOCS_BUNDLE = PACKAGE.parents[1] / "packages/devkit-docs/src/devkit_docs/bundles/docs/bundle"
HOSTS = ("claude-code", "codex", "antigravity")
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
RULE = "CAP-DIST-agent-projections#moonshot-subagent"


def _contract() -> Any:
    return read_contract((BUNDLE / "subagents/moonshot.md").read_bytes(), "essential", "moonshot")


@pytest.fixture(scope="module")
def synced(tmp_path_factory: pytest.TempPathFactory) -> Path:
    target = tmp_path_factory.mktemp("consumer")
    update_config(target, presets={"docs": ["core"]}, agents=list(HOSTS))
    sync_project(
        target,
        [
            InstalledBundle("devkit-docs", "0.1.0", load_bundle(DOCS_BUNDLE)),
            InstalledBundle("devkit-essential", "0.1.0", load_bundle(BUNDLE)),
        ],
    )
    return target


def _description() -> str:
    contract = _contract()
    return f"{contract.title}. {contract.description}"


@pytest.mark.contract(RULE)
def test_claude_code_gets_web_tools_only_and_no_repository_instructions(synced: Path) -> None:
    _, head, prompt = (synced / ".claude/agents/moonshot.md").read_text().split("---\n", 2)
    assert yaml.safe_load(head) == {
        "name": "moonshot",
        "description": _description(),
        "tools": ["WebSearch", "WebFetch"],
        "omitClaudeMd": True,
    }
    assert "Role contract: `.devkit/managed/essential/subagents/moonshot.md`." in prompt
    assert "Host projection: native." in prompt


@pytest.mark.contract(RULE)
def test_codex_is_emulated_with_no_native_settings(synced: Path) -> None:
    metadata = tomllib.loads((synced / ".codex/agents/moonshot.toml").read_text())
    prompt = metadata.pop("developer_instructions")
    assert metadata == {"name": "moonshot", "description": _description()}
    assert "Host projection: emulated." in prompt
    assert "never claim a native guarantee" in prompt


@pytest.mark.contract(RULE)
def test_antigravity_gets_no_file_and_the_receipt_records_the_subagent(synced: Path) -> None:
    assert not (synced / ".agents/agents/moonshot.md").exists()
    receipt = read_receipt(synced)
    assert receipt is not None
    assert "moonshot" in {a.id for a in receipt.assets("subagent") if a.bundle == "essential"}


@pytest.mark.contract(RULE)
def test_the_contract_declares_the_host_table_and_read_only_git() -> None:
    contract = _contract()
    hosts = {name: (block.status, dict(block.settings)) for name, block in contract.hosts.items()}
    assert hosts == {
        "claude-code": ("native", {"tools": ["WebSearch", "WebFetch"], "omitClaudeMd": True}),
        "codex": ("emulated", {}),
        "antigravity": ("unsupported", {}),
    }
    assert dict(contract.extensions) == {"x-git-actions": ["read"]}
    assert contract.level is None and contract.skill is None


@pytest.mark.contract(RULE)
def test_the_body_designs_from_the_brief_alone_and_modifies_nothing() -> None:
    body = _contract().body
    assert_rule(body, "design only from the brief in your prompt")
    assert_rule(body, "read no repository content")
    assert_rule(body, "unreasonably ambitious", "unorthodox hypotheses")
    assert_rule(
        body,
        "at least one complete alternative design",
        "further alternatives, variants or ideas",
        "no upper limit",
        "assumptions of each",
    )
    assert_rule(body, "modify, create and run nothing", "no delivery authority", "never")


@pytest.mark.contract(RULE)
def test_the_body_is_its_whole_contract() -> None:
    contract = _contract()
    text = f"{contract.title} {contract.description} {contract.body}"
    assert not DOC_ID.search(text)
    assert "role file" not in text.lower()
    assert "get-context" not in text and ".devkit/" not in text
