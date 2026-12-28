"""Independent document assets and real selection transactions."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from importlib.metadata import entry_points
from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle

BUNDLE = Path(__file__).resolve().parents[4] / "src/devkit_docs/bundles/docs/bundle"
RULES = {
    "document-reference",
    "knowledge-reference-change",
    "capability-rule-ids",
    "invariant-model",
    "decision-supersession",
    "id-convention",
    "spec-format",
    "traceability-link",
    "document-summary",
    "steering-documents",
    "ux-links",
    "ux-coverage",
    "code-entrypoints",
}


def invoke(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("DEVKIT_")}
    result = subprocess.run(
        [sys.executable, "-m", "devkit_dist", *args, "-w", str(root)],
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result


def test_inventory_and_guidance_have_independent_ownership() -> None:
    bundle = load_bundle(BUNDLE)
    assert bundle.auto_select and bundle.name == "docs" and bundle.default_preset == "core"
    assert {a.id for a in bundle.assets if a.kind == "rule"} == RULES
    assert len([a for a in bundle.assets if a.kind == "instruction"]) == 14
    assert not {"docs-skeleton"} & set(bundle.select(["core"]))
    assert {p.stem for p in (BUNDLE / "templates").glob("*.md")} == {
        "adaptive-spec",
        "queued-proposal",
        "capability",
        "invariant",
        "usecase",
        "ux",
        "decision",
        "intent",
        "milestone",
        "design",
        "domain",
        "operations",
        "reference",
        "knowledge",
        "knowledge-glossary",
    }
    assert next(iter(entry_points(group="devkit.bundles", name="docs"))).value == "devkit_docs.bundles.docs"
    for parent in ["instructions", "templates", "seed", "subagents", "roles", "skills"]:
        for source in (BUNDLE / parent).rglob("*.md"):
            body = source.read_text()
            for marker in [
                "`/spec",
                "requires prior ADR",
                "`spec-sync`",
                "explicit task instruction",
                "devkit spec proposal",
                "spec:docs-skeleton",
                "development:docs-skeleton",
                ".devkit/managed/development/",
            ]:
                assert marker not in body, (source, marker)


@pytest.mark.contract("CAP-HARN-agent-guidance#templates-by-path")
def test_selection_round_trip_and_project_owned_seed_bytes(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    invoke(tmp_path, "sync")
    assert not (tmp_path / "docs").exists()
    assert (tmp_path / ".devkit/managed/docs/templates/decision.md").exists()
    design = tmp_path / ".devkit/managed/docs/templates/design.md"
    assert design.read_bytes() == (BUNDLE / "templates/design.md").read_bytes()
    assert design.read_text().startswith("---\n")
    reference = (tmp_path / ".devkit/managed/docs/templates/reference.md").read_text()
    assert not reference.startswith("---") and "| Code | Level | Condition | Fix |" in reference
    invoke(tmp_path, "add", "docs:docs-skeleton")
    seed = tmp_path / "docs/README.md"
    seed.write_text(seed.read_text() + "\nProject-owned bytes.\n")
    expected = seed.read_bytes()
    invoke(tmp_path, "add", "development")
    assert (tmp_path / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert (tmp_path / ".agents/skills/spec/SKILL.md").exists()
    invoke(tmp_path, "remove", "development")
    assert not (tmp_path / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert not (tmp_path / ".devkit/managed/development").exists()
    assert not (tmp_path / ".agents/skills/spec/SKILL.md").exists()
    assert (tmp_path / ".devkit/managed/docs/AGENTS.md").exists()
    for asset in ("instructions/shared-backlog.md", "templates/queued-proposal.md", "templates/adaptive-spec.md"):
        assert (tmp_path / ".devkit/managed/docs" / asset).read_bytes() == (BUNDLE / asset).read_bytes()
    guidance = (tmp_path / "AGENTS.md").read_text()
    assert "get-context docs" in guidance and "Start work with `/spec" not in guidance
    invoke(tmp_path, "remove", "docs")
    invoke(tmp_path, "add", "docs")
    invoke(tmp_path, "add", "docs:docs-skeleton")
    invoke(tmp_path, "add", "development")
    assert (tmp_path / ".agents/skills/adaptive-dev/SKILL.md").exists()
    assert seed.read_bytes() == expected
    assert (tmp_path / ".agents/skills/spec/SKILL.md").exists()
    docs_context = json.loads(invoke(tmp_path, "get-context", "docs").stdout)
    development_context = json.loads(invoke(tmp_path, "get-context", "development").stdout)
    assert len(docs_context["documents"]) == 1
    assert development_context["documents"] == []


def _h2_headings(path: Path) -> list[str]:
    return [line[3:].strip() for line in path.read_text().splitlines() if line.startswith("## ")]


@pytest.mark.contract("CAP-DOCS-documentation-ownership#independent-usefulness")
@pytest.mark.parametrize(
    ("template", "closing"),
    [
        ("design", ["Authority boundary", "Update triggers"]),
        ("domain", ["Update triggers"]),
        ("operations", ["Update triggers"]),
    ],
)
def test_formal_document_templates_end_with_their_closing_sections(template: str, closing: list[str]) -> None:
    headings = _h2_headings(BUNDLE / f"templates/{template}.md")
    assert headings[-len(closing) :] == closing
    # An optional Authority boundary may precede Update triggers; nothing else closes the document.
    assert headings.count("Authority boundary") <= 1 and headings.count("Update triggers") == 1
    if "Authority boundary" in headings:
        assert headings.index("Authority boundary") == len(headings) - 2
    assert not [heading for heading in headings if "question" in heading.lower()]
