"""Audit every selected maintained output, including references and native projections."""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath

import pytest
from devkit_dist.features.distribution.models.settings import AGENT_NAMES
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import discover_bundles
from devkit_dist.features.distribution.services.installation.inventory import desired_inventory
from devkit_dist.features.distribution.usecases.context import GetContext
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule
from spec_support.bundle_text import flat

MAINTAINED = {"advisory", "authoring", "devkit", "harness", "response-style", "spec"}
OPERATIONAL = re.compile(
    r"\bMCP\b|\b(?:integration_(?:integrate|prepare|resume|status)|spec_(?:proposal_report(?:_template)?|plan_accept|handoff)|shared_(?:put|get|list|sweep|sweep_apply))\b|native (?:approval|confirmation|form)",
    re.I,
)


@pytest.mark.parametrize("agent", AGENT_NAMES)
def test_complete_maintained_cloud_inventory(agent: str, tmp_path: Path):
    with discover_bundles() as installed:
        selected = [item for item in installed if item.bundle.name in MAINTAINED]
        assert {item.bundle.name for item in selected} == MAINTAINED
        inventory = desired_inventory(
            selected, {item.bundle.name: ["all"] for item in selected}, [agent], environment="cloud"
        )
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets={item.bundle.name: ["all"] for item in selected}, agents=[agent])
    sync_project(root, selected, environment="cloud")
    assert not sync_project(root, selected).actions
    for name, content in inventory.files.items():
        assert (root / name).read_bytes() == content.data
    for item in selected:
        context = GetContext().execute(root, item.bundle.name)
        if context.constitution is not None:
            assert (
                context.constitution.encode() == inventory.files[f".devkit/managed/{item.bundle.name}/AGENTS.md"].data
            )
    kinds = {path: asset.kind for asset in inventory.assets for path in asset.paths}
    classified = set()
    for name, content in inventory.files.items():
        assert not name.endswith(".jinja"), name
        # Classification is per destination, including generated skills and native contract TOML.
        kind = kinds.get(name)
        if name.endswith("/bundle.toml"):
            assert name.startswith(".devkit/managed/")
            classified.add(name)
            continue  # Manifest source paths are provenance, not executable agent guidance.
        if kind in {"rule", "gate", "hook"} and not name.endswith(".md"):
            assert PurePosixPath(name).suffix in {".py", ".toml", ".yaml", ".json", ".txt"}, name
            classified.add(name)
            continue  # Typed executable/configuration payloads, not operational prose.
        text = content.data.decode()
        for line in text.splitlines():
            assert not OPERATIONAL.search(line), (name, line)
        classified.add(name)
    assert classified == set(inventory.files)
    combined = flat("\n".join(v.data.decode() for k, v in inventory.files.items() if k.endswith(".md")))
    for required in (
        "devkit shared put|get|list",
        "devkit spec proposal report",
        "separately authorized",
        "devkit playbook get",
        "devkit workflow next",
    ):
        assert required in combined
    local = desired_inventory(selected, {item.bundle.name: ["all"] for item in selected}, [agent], environment="local")
    review = flat(local.files[".devkit/managed/spec/skills/spec-review-proposal/SKILL.md"].data.decode())
    assert "devkit spec proposal accept" in review
    assert "--report-uri" not in review
    assert "devkit spec proposal report" in review
    cloud_review = flat(inventory.files[".devkit/managed/spec/skills/spec-review-proposal/SKILL.md"].data.decode())
    assert "--report-uri" not in cloud_review
    orchestrate = local.files[".devkit/managed/spec/skills/spec-orchestrate/SKILL.md"].data.decode()
    assert_rule(orchestrate, "shared artifacts", "`devkit shared put|get|list`")
    assert not OPERATIONAL.search(orchestrate)
