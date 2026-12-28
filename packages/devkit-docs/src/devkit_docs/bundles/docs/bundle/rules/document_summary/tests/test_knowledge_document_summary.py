"""Exercise the deployed knowledge checks in this rule folder."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules.services.testing import check, load_rule

RULE = load_rule(__file__)


@pytest.mark.parametrize(
    ("summary", "message"),
    [("", "no summary"), ("summary: 설명", "English"), ("summary: Too long.", "5 at most")],
)
def test_knowledge_summary_in_package_named_materials(tmp_path: Path, summary: str, message: str) -> None:
    path = "docs/packages/materials/reference/knowledge/3d/KN-spin.md"
    files = {
        ".devkit/config.toml": '[[tool.docs.namespaces]]\nname = "materials"\npath = "packages/materials"\n',
        path: f"---\nid: KN-spin\n{summary}\n---\n<!-- devkit:skeleton -->\n",
    }
    [finding] = check(RULE, tmp_path, files, settings={"max_length": 5})
    assert finding.file == path and message in finding.message
    assert "translations" in finding.remediation
