"""The ``docs`` bundle's guidance on invariant documents: the template passes the document rules when filled in, and
the instructions state the split, the complete move, open cases and models (SPEC-invariant-documents AC-10)."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
from devkit_agt.features.rules.services.testing import check, write_files
from distsupport.guidance import assert_rule
from docs_support.bundle_text import raw

from devkit_docs.features.documents import DocumentIndex
from devkit_docs.features.governance.usecases.capability_rule_ids import CapabilityRuleIdsRule
from devkit_docs.features.governance.usecases.document_reference import DocumentReferenceRule
from devkit_docs.features.governance.usecases.document_summary import DocumentSummaryRule
from devkit_docs.features.governance.usecases.id_convention import IdConventionRule
from devkit_docs.features.governance.usecases.spec_format import SpecFormatRule

GUIDE = "instructions/invariant-writing.md"
INV = "docs/direction/invariants/orders/INV-order-lock.md"
CAP = "docs/behavior/capabilities/orders/CAP-ORD-edit.md"
RULES = (IdConventionRule, SpecFormatRule, DocumentSummaryRule, DocumentReferenceRule, CapabilityRuleIdsRule)
PROJECT_ID = re.compile(r"\b(?:ADR|PADR|CAP|INV|UC|UX|ARCH|DESIGN|DOMAIN|OPS|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9][\w-]*")


def _filled(template: str, values: dict[str, str]) -> str:
    """The shipped template, filled the way an author fills it."""
    text = re.sub(r"<!--.*?-->", "", raw(template), flags=re.DOTALL)
    for placeholder, value in values.items():
        assert placeholder in text, placeholder
        text = text.replace(placeholder, value)
    return text


def _invariant() -> str:
    text = _filled(
        "templates/invariant.md",
        {
            "INV-<slug>": "INV-order-lock",
            "<Subject>": "Order lock",
            "<One or two English sentences: which state or result these rules decide and where they end>": (
                "Who may edit an order: the lock and its release."
            ),
            "<area>": "orders",
            "<What the rules decide and who depends on it.>": "Who may edit an order.",
            "<State>": "Locked",
            "<What holds in this state.>": "One user edits the order.",
            "<Neighbouring question>": "Printing a refusal",
            "<full ID of its owner>": "`CAP-ORD-edit`",
            "**[Rule Name]**: ": "**One editor**: An order MUST have at most one editor.",
            "<What the model covers, its bounds and what it leaves out.>": "Two users and one order.",
        },
    )
    assert "<" not in text
    return text


def _capability() -> str:
    return _filled(
        "templates/capability.md",
        {
            "CAP-<AREA>-<slug>": "CAP-ORD-edit",
            "<area>/ ": "orders/ ",
            "area: <area>": "area: orders",
            "invariants: []": "invariants: [INV-order-lock]",
            "**[Rule Name]**: ": "**Refusal**: A refused edit MUST exit `2`, following `INV-order-lock#one-editor`.",
        },
    )


@pytest.mark.contract("CAP-DOCS-docs-bundle#invariant-writing")
def test_the_filled_templates_pass_the_document_rules_and_give_a_rule(tmp_path: Path) -> None:
    write_files(tmp_path, {INV: _invariant(), CAP: _capability()})
    for rule in RULES:
        assert not check(rule(), tmp_path), rule.__name__
    document, rule, _ = DocumentIndex.load(tmp_path).lookup_rule("INV-order-lock#one-editor")
    assert document.path == INV and rule.name == "One editor"


def test_the_template_keeps_the_sections_that_devkit_reads() -> None:
    template = raw("templates/invariant.md")
    headings = [line for line in template.splitlines() if line.startswith("## ")]
    assert headings == ["## 1. Subject", "## 2. Rules", "## 3. Model"]
    assert "entrypoints" not in template and "capabilities:" not in template
    assert_rule(template, "keep the heading word", "devkit reads this section")
    assert_rule(template, "only for a subject with states", "delete this section")


@pytest.mark.contract("CAP-DOCS-docs-bundle#read-followed-invariants")
def test_the_constitution_sends_agents_to_the_followed_documents() -> None:
    constitution = raw("AGENTS.md")
    assert_rule(
        constitution, "before changing behavior a capability covers", "read the invariant documents", "`invariants`"
    )
    assert_rule(constitution, "before changing a rule", "`devkit docs show <document id>#<slug>`")
    assert_rule(constitution, "`[planned]`", "capability or invariant document")


def test_the_instruction_sorts_statements_and_moves_a_subject_completely() -> None:
    guide = raw(GUIDE)
    assert_rule(guide, "which states or results are allowed", "invariant document", "how the result is presented")
    assert_rule(
        guide,
        "only changes a rule of a subject without a document",
        "change the rule in its capability",
        "Move no subject",
    )
    assert_rule(guide, "domain document owns what a state means", "which changes are allowed")
    assert_rule(guide, "move all rules of the subject in one change")
    assert_rule(guide, "list each difference")
    assert_rule(guide, "with every source", "in SDD a separate reviewer", "elsewhere it is a recommendation")
    assert_rule(guide, "remove the previous statements")
    assert_rule(guide, "update every citation", "no alias", "completed specs", "old and new ids in the work record")
    assert_rule(guide, "`invariants:`", "name no follower and no `entrypoints`")
    assert_rule(guide, "instruction restates the rules", "compare both texts", "either changes")


def test_open_cases_are_settled_from_decisions_before_the_user_is_asked() -> None:
    guide = raw(GUIDE)
    assert_rule(guide, "human decisions in force", "name the source", "do not ask")
    assert_rule(guide, "ask only about what these leave open", "`living-spec-writing`", "`intent-writing`", "one round")
    assert_rule(guide, "never fill a gap", "merely plausible")
    # The sections that the instruction names exist.
    assert "\n## Who can change a commitment?\n" in raw("instructions/living-spec-writing.md")
    intent = raw("instructions/intent-writing.md")
    assert "\n## Act on a record\n" in intent and "\n## Keep a new answer\n" in intent


def test_the_model_section_states_the_run_its_limits_and_a_valid_manifest() -> None:
    guide = raw(GUIDE)
    manifest = tomllib.loads(guide.split("```toml\n", 1)[1].split("```", 1)[0])
    assert set(manifest["rules"]) == {"model", "uncovered"}
    assert [run["expect"] for run in manifest["run"]] == ["holds", "invariant"]
    assert [("violates" in run) for run in manifest["run"]] == [False, True]
    assert_rule(guide, '`expect = "temporal"`', "single temporal property")
    assert_rule(guide, "several sessions change the state", "resumes after an interruption")
    assert_rule(guide, "no lean or other checker")
    assert_rule(guide, "carry the change into the model first")
    assert_rule(
        guide,
        "`uv run devkit docs model check <inv id>`",
        "pins no checker",
        "without `model/`",
        "report that the subject has no model yet",
    )
    assert_rule(guide, "java is missing", "do not commit the change to a modelled rule", "report it")
    assert_rule(
        guide, "proves neither that they agree nor that the code follows the rules", "compare the model with the rules"
    )
    assert_rule(guide, "replacement keeps its own name", "citations of the old rule move to it")


def test_the_capability_guide_holds_rules_for_both_kinds_and_no_transitional_example() -> None:
    guide = raw("instructions/capability-writing.md")
    assert_rule(guide, "behavior rules only for a subject without an invariant document", "`invariants:`")
    assert_rule(guide, "hold for both kinds", "`<document id>`")
    assert_rule(guide, "model represents the replacement", "keep its own name")
    assert "<CAP ID>" not in guide and "Delivery example" not in guide
    assert "invariants: []" in raw("templates/capability.md")


@pytest.mark.parametrize(
    "path",
    [
        "AGENTS.md",
        GUIDE,
        "instructions/capability-writing.md",
        "instructions/living-spec-writing.md",
        "instructions/domain-writing.md",
        "templates/invariant.md",
        "templates/capability.md",
        "templates/domain.md",
    ],
)
def test_the_guidance_cites_no_document_of_the_authoring_repository(path: str) -> None:
    assert PROJECT_ID.findall(raw(path)) == []
