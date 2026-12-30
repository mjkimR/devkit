"""The ``essential`` bundle's brief-only ``moonshot-designer`` subagent.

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
CORE = BUNDLE / "skills/kit-moonshot/references/core.md"
DOCS_BUNDLE = PACKAGE.parents[1] / "packages/devkit-docs/src/devkit_docs/bundles/docs/bundle"
HOSTS = ("claude-code", "codex", "antigravity")
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
RULE = "CAP-DIST-agent-projections#moonshot-subagent"


def _contract() -> Any:
    return read_contract((BUNDLE / "subagents/moonshot-designer.md").read_bytes(), "essential", "moonshot-designer")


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
    _, head, prompt = (synced / ".claude/agents/moonshot-designer.md").read_text().split("---\n", 2)
    assert yaml.safe_load(head) == {
        "name": "moonshot-designer",
        "description": _description(),
        "tools": ["WebSearch", "WebFetch"],
        "omitClaudeMd": True,
    }
    assert "Role contract: `.devkit/managed/essential/subagents/moonshot-designer.md`." in prompt
    assert "Host projection: native." in prompt


@pytest.mark.contract(RULE)
def test_codex_is_emulated_with_no_native_settings(synced: Path) -> None:
    metadata = tomllib.loads((synced / ".codex/agents/moonshot-designer.toml").read_text())
    prompt = metadata.pop("developer_instructions")
    assert metadata == {"name": "moonshot-designer", "description": _description()}
    assert "Host projection: emulated." in prompt
    assert "never claim a native guarantee" in prompt


@pytest.mark.contract(RULE)
def test_antigravity_gets_no_file_and_the_receipt_records_the_subagent(synced: Path) -> None:
    assert not (synced / ".agents/agents/moonshot-designer.md").exists()
    receipt = read_receipt(synced)
    assert receipt is not None
    assert "moonshot-designer" in {a.id for a in receipt.assets("subagent") if a.bundle == "essential"}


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


@pytest.mark.contract(RULE)
def test_designer_accounts_for_displaced_work_and_proposes_a_decisive_test() -> None:
    body = _contract().body
    assert_rule(body, "eliminate the problem", "delete or replace", "before pricing migration")
    assert_rule(body, "where the work goes", "recovery", "transfer")
    assert_rule(body, "only if the caller", "compliant design", "conditional alternative", "authority", "consequences")
    assert_rule(body, "mechanism", "even if", "falsification test", "rules it out")
    assert_rule(body, "where permitted", "general prior art", "never to look up the project")


def test_skill_ships_the_same_self_contained_guidance_as_the_default_preset() -> None:
    assert CORE.read_bytes() == (BUNDLE / "moonshot.md").read_bytes()
    text = CORE.read_text()
    assert not DOC_ID.search(text)
    assert ".devkit/" not in text and "get-context" not in text


def test_caller_releases_inherited_methods_without_leaking_the_evaluation_target() -> None:
    text = CORE.read_text()
    assert_rule(text, "calling workflow", "scope", "permissions", "fallback")
    assert_rule(text, "hard invariants", "settled decisions", "drop inherited methods")
    assert_rule(text, "extreme outcome", "absolute number", "cease to exist")
    assert_rule(text, "delete or replace", "need for the task", "prior art")
    assert_rule(text, "withhold", "baseline", "acceptance threshold", "hard constraint", "indirect", "later rounds")
    assert_rule(text, "`moonshot-designer`", "only the brief", "fresh context", "isolation")


def test_caller_protects_the_test_budget_and_keeps_evidence_from_failed_designs() -> None:
    text = CORE.read_text()
    assert_rule(text, "reserve", "budget", "decisive test", "before dispatch", "migration")
    assert_rule(text, "other than the designer", "riskiest assumption", "authority", "untested hypothesis")
    assert_rule(text, "work shifted", "even on failure", "reusable mechanisms")
    assert_rule(text, "stop", "evidence", "budget", "noise", "inconclusive")


@pytest.mark.contract(RULE)
def test_designer_plans_the_experiment_without_settling_for_tuning() -> None:
    body = _contract().body
    assert_rule(body, "expect to miss", "low odds", "change the mechanism")
    assert_rule(body, "falsification test", "end-to-end candidate", "what to vary")


@pytest.mark.contract("CAP-DIST-essential-bundle#moonshot-brief")
def test_caller_calibrates_privately_and_protects_low_odds_exploration() -> None:
    text = CORE.read_text()
    assert_rule(text, "unreachable", "tuning", "privately", "absolute number", "expect a miss")
    assert_rule(text, "reserve time", "build and revise", "strongest reasoning", "regardless of the odds")


@pytest.mark.contract("CAP-DIST-essential-bundle#protected-experiment")
def test_the_same_tester_can_iterate_or_trace_cases_until_evidence_runs_out() -> None:
    text = CORE.read_text()
    assert_rule(text, "same tester", "extreme goal", "withhold the baseline", "competing answers")
    assert_rule(text, "edits are authorized", "build a candidate", "measure it end to end", "revision", "retest")
    assert_rule(text, "read-only exploration", "counterexample", "revise the plan", "replay the cases")
    assert_rule(
        text, "evidence rules out", "materially different", "within noise", "stop variants", "verify the best state"
    )
    assert_rule(text, "best reproducible state", "failed hypotheses", "partial gain")
