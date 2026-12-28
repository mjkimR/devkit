"""The ``docs`` bundle's Intent guidance: the template yields a record the lookup reads, and ``intent-writing`` states
when to proceed, what a record may say and how an answer is kept (SPEC-feature-intent)."""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from click.testing import CliRunner
from devkit_core.core.frontmatter import parse
from devkit_dist.cli import cli as devkit_cli
from devkit_dist.features.search.models.errors import ModelNotFoundError
from distsupport.guidance import assert_rule
from docs_support.bundle_text import raw
from docs_support.types import Write

SECTIONS = ("Situation", "Priority", "Left open", "Ask first", "Examples")
RECORD = "global/intent/export-completeness"


def _record(*, direct: bool = True) -> str:
    """The shipped template, filled the way an author fills it."""
    text = re.sub(r"<!--.*?-->", "", raw("templates/intent.md"), flags=re.DOTALL)
    for placeholder, value in {
        "<Trade-off in a few words>": "Completeness of exports",
        "<the choice>": "trading completeness of an export against time",
        "<what is settled>": "which comes first",
        "<subject-key>": "export-completeness",
        "<area, or none>": "exports",
        "<mode-key or all>": "all",
        "<who explicitly decided what for later cases>": (
            "The project owner chose complete final exports over speed"
            if direct
            else "`ADR-export-retries` §4 records the owner's choice of completeness over speed"
        ),
        "<responsible person>": "the project owner",
        "<changes>": "a file with a gap",
        "<case and outcome>": "an unreadable page is retried",
        "<case where the priority stops>": "a preview hands over nothing",
        "<rule ID>": "CAP-EXP-files#page-errors",
    }.items():
        assert placeholder in text, placeholder
        text = text.replace(placeholder, value)
    for heading in ("Situation", "Priority", "Left open"):
        text = text.replace(f"\n## {heading}\n", f"\n## {heading}\n\nWhat the owner settled.\n")
    assert "<" not in text
    return text


def _choices(root: Path, *args: str) -> dict[str, Any]:
    result = CliRunner().invoke(devkit_cli, ["docs", "choices", *args, "-w", str(root), "--format", "json"])
    assert result.exit_code == 0 and not result.stderr, result.output
    return json.loads(result.stdout)


@pytest.mark.contract("CAP-DOCS-document-model#intent-record-form")
def test_the_template_has_no_id_and_the_five_sections() -> None:
    template = _record()
    data = parse(template).data
    assert data is not None and set(data) == {"title", "summary"}
    assert [line[3:] for line in template.splitlines() if line.startswith("## ")] == list(SECTIONS)
    assert template.count("\nSubject: ") == 1


def test_authors_can_enable_sourced_patterns_and_two_whole_record_purposes() -> None:
    template = raw("templates/intent.md")
    enabled = template.replace("# paths:", "paths:").replace("#   - ", "  - ")
    header = parse(enabled).data
    assert header and header["paths"] == ["packages/shop/src/cart/**", "packages/shop/tests/cart/test_*.py"]
    example = template.split("<!--", 1)[1].split("-->", 1)[0]
    assert example.splitlines()[1:] == [
        "## Purpose",
        "",
        "Advances: global/intent/accessible-checkout",
        "Advances: shop/intent/clear-prices",
    ]
    assert "Choice: #purpose" not in template
    guide = raw("instructions/intent-writing.md")
    assert_rule(guide, "each path or purpose", "human decision", "Basis", "omit unsupported")
    assert_rule(guide, "whole record", "same root", "global", "cycles", "planned", "retired")
    assert_rule(guide, "same consumer", "exact project passage", "mode", "Within", "protected freedoms")
    assert_rule(guide, "area move", "<root>/intent/<key>", "source locations", "DOCS_CHOICES_INCOMPLETE")


@pytest.mark.contract("CAP-DOCS-docs-bundle#intent-writing")
@pytest.mark.parametrize("direct", [False, True])
def test_the_lookup_reads_a_filled_template_by_subject_and_through_an_adopting_feature(
    workspace: Path, write: Write, direct: bool
) -> None:
    write("docs/direction/intents/exports/export-completeness.md", _record(direct=direct))
    if not direct:
        write(
            "docs/direction/decisions/2026-01/20260101-export-retries.md",
            "---\nid: ADR-export-retries\nstatus: accepted\n---\n## 4. Decision Outcome\nThe owner accepts longer exports.\n",
        )
    guide = raw("instructions/intent-writing.md")
    adoption = guide.rsplit("```text\n", 1)[1].split("```", 1)[0]
    adoption = adoption.replace("<mode-key or all>", "all").replace("<root>/intent/<key>", RECORD)
    write("docs/behavior/capabilities/exports/CAP-EXP-files.md", f"---\nid: CAP-EXP-files\n---\n{adoption}")
    expected = {f"{RECORD}#{section}" for section in ("situation", "priority", "left-open", "ask-first")}
    for seed in (("--subject", "export-completeness"), ("--owner", "CAP-EXP-files"), ("--area", "exports")):
        payload = _choices(workspace, *seed)
        assert {item["owner"] for item in payload["items"]} == expected, seed
        assert payload["notices"] == [], seed
    for mode in ("sdd", "adaptive"):
        payload = _choices(workspace, "--owner", "CAP-EXP-files", "--mode", mode)
        assert not payload["notices"]
        assert {item["owner"] for item in payload["items"]} == expected
        for item in payload["items"]:
            assert item["status"] == "active"
            assert ("The project owner" if direct else "ADR-export-retries") in item["basis"]


def test_the_instruction_directs_agents_to_proceed_and_names_the_only_reasons_to_ask() -> None:
    guide = raw("instructions/intent-writing.md")
    assert_rule(guide, "before you ask about a trade-off", "look for a record", "devkit docs choices")
    assert_rule(guide, "no record", "list decision", "without asking", "add a record")
    assert_rule(guide, "every case within `situation`", "do not ask again")
    assert_rule(guide, "only in these cases")
    assert_rule(guide, "differs from the decision it cites", "follow the decision in force", "correct the record")
    assert_rule(guide, "source cannot be found", "current rules", "leave the commitment unchanged")


@pytest.mark.contract("CAP-DOCS-documentation-ownership#sourced-statements")
@pytest.mark.contract("CAP-DOCS-documentation-ownership#kept-answer")
def test_the_instruction_keeps_inferences_out_and_answers_in() -> None:
    guide = raw("instructions/intent-writing.md")
    assert_rule(guide, "one rule already gives the answer and the accepted cost", "write no record")
    assert_rule(guide, "leave out anything you infer")
    assert_rule(guide, "gate policy", "no sources")
    assert_rule(guide, "does not show who accepted", "write no record from it", "report the gap")
    assert_rule(guide, "without asking for confirmation", "quote its `priority`")
    assert_rule(guide, "who decided", "plain `Basis`", "without a chat, completed spec", "cite its ID and clause")
    assert_rule(guide, "stated reason", "accepted cost", "no bound stated", "illustrations")
    assert_rule(guide, "who changed what", "basis", "affected scope", "unaffected cases")
    assert_rule(guide, "direct decision", "source", "conflict", "unclear", "rationale", "--supersedes", "unaffected")
    assert_rule(
        guide, "answer covers later cases", "record it before the task ends", "no other change", "no ADR or PADR"
    )
    assert "write the ADR first" not in guide
    assert_rule(guide, "neither the question nor the answer names later cases", "this task only")


@pytest.mark.parametrize("available", [False, True])
def test_standalone_intent_lookup_pages_metadata_without_search(workspace: Path, write: Write, available: bool) -> None:
    write(
        "docs/direction/decisions/2026-01/20260101-export-retries.md",
        "---\nid: ADR-export-retries\ntitle: Export retries\nstatus: accepted\n---\nThe owner accepts longer exports.\n",
    )
    guide = raw("instructions/intent-writing.md")
    lookup = guide.split("## Act on a record")[1].split("## Record what is already settled")[0]
    assert_rule(lookup, "keyword or embedding search", "even on retry", "exceptions", "original clause")
    assert_rule(lookup, "last resort", "metadata pages", "--offset", "verified scope")
    assert all(word not in lookup for word in ("docs search", "--limit 0", "--text", "`rg`"))
    assert lookup.index("choices --owner") < lookup.index("list decision") < lookup.index("choices --all-namespaces")
    command = re.search(r"`uv run devkit (docs list decision [^`]+)`", lookup)
    assert command
    missing = None if available else ModelNotFoundError("absent")
    with patch("devkit_dist.features.search.services.index.load_embedder", side_effect=missing) as loader:
        assert not _choices(workspace, "--subject", "export-completeness")["items"]
        args = shlex.split(command.group(1))
        result = CliRunner().invoke(devkit_cli, [*args, "--limit", "1", "-w", str(workspace)])
        assert result.exit_code == 0, result.output
        (doc,) = json.loads(result.stdout)["documents"]
        assert doc["id"] == "ADR-export-retries" and "longer exports" not in result.stdout
        assert "The owner accepts longer exports" in (workspace / doc["path"]).read_text()
        loader.assert_not_called()
