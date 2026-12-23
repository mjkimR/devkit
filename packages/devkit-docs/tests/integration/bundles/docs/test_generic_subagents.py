"""The docs bundle's ``doc-writer`` role file for the ``essential`` bundle's generic ``implementer``.

The generic subagents themselves ship in devkit-essential and are tested there.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from distsupport.guidance import assert_rule

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_docs/bundles/docs/bundle"


def _role_file(name: str) -> tuple[dict[str, Any], str]:
    _, head, body = (BUNDLE / f"roles/{name}.md").read_text().split("---\n", 2)
    return yaml.safe_load(head), body


@pytest.mark.contract("CAP-DOCS-docs-bundle#doc-writer-role")
def test_the_doc_writer_role_runs_on_the_implementer() -> None:
    metadata, body = _role_file("doc-writer")
    assert metadata == {"role": "doc-writer", "subagent": "implementer"}
    assert_rule(body, "`uv run devkit get-context docs`", "once")
    assert_rule(body, "writing instruction", "document kind", "template")
    assert_rule(body, "brief", "purpose", "reader", "settled decisions", "non-goals")
    assert_rule(body, "critique", "caller")
    assert ".devkit/managed/development/" not in body
    assert {path.name for path in (BUNDLE / "roles").iterdir()} == {"doc-writer.md"}


@pytest.mark.contract("CAP-DOCS-docs-bundle#doc-writer-route")
def test_document_writing_routes_a_delegated_draft_to_the_doc_writer() -> None:
    text = (BUNDLE / "instructions/document-writing.md").read_text()
    assert_rule(text, "delegate a document draft", "`implementer`", "`doc-writer` role file")
    assert "../roles/doc-writer.md" in text


def test_the_docs_bundle_ships_no_subagent_or_orchestration_skill() -> None:
    assert not (BUNDLE / "subagents").exists()
    assert not (BUNDLE / "skills/orchestration").exists()
