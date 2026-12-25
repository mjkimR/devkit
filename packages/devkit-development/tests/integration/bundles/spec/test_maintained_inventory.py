"""Audit every selected maintained output, including references and native projections, for each agent."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from devkit_dist.features.distribution.models.settings import AGENT_NAMES
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import discover_bundles
from devkit_dist.features.distribution.services.installation.inventory import desired_inventory
from devkit_dist.features.distribution.usecases.context import GetContext
from devkit_dist.features.distribution.usecases.sync import sync_project
from spec_support.bundle_text import flat

MAINTAINED = {"advisory", "authoring", "devkit", "harness", "development"}


@pytest.mark.parametrize("agent", AGENT_NAMES)
def test_complete_maintained_inventory(agent: str, tmp_path: Path) -> None:
    with discover_bundles() as installed:
        selected = [item for item in installed if item.bundle.name in MAINTAINED]
        assert {item.bundle.name for item in selected} == MAINTAINED
        presets = {item.bundle.name: ["all"] for item in selected}
        inventory = desired_inventory(selected, presets, [agent])
    root = tmp_path / "consumer"
    root.mkdir()
    update_config(root, presets=presets, agents=[agent])
    sync_project(root, selected)
    assert not sync_project(root, selected).actions
    for name, content in inventory.files.items():
        assert not name.endswith(".jinja"), name
        assert (root / name).read_bytes() == content.data
    for item in selected:
        context = GetContext().execute(root, item.bundle.name)
        if item.bundle.name == "development":
            assert context.constitution and not context.instructions and not context.documents
            for approach in ("sdd", "adaptive-dev"):
                path = f".devkit/managed/development/context/{approach}.md"
                assert path in context.constitution
                assert (root / path).read_text().splitlines()[0] not in context.constitution
        if context.constitution is not None:
            assert (
                context.constitution.encode() == inventory.files[f".devkit/managed/{item.bundle.name}/AGENTS.md"].data
            )
    combined = flat("\n".join(v.data.decode() for k, v in inventory.files.items() if k.endswith(".md")))
    for required in (
        "devkit spec proposal report",
        "devkit spec proposal accept-plan",
        "separately authorized",
        "devkit playbook get",
        "devkit workflow next",
    ):
        assert required in combined
    assert not re.search(r"devkit shared (?:put|get|list|sweep)\b", combined)
