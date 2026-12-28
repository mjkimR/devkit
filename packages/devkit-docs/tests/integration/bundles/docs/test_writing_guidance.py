"""The layered writing guidance of the ``docs`` bundle: the common baseline, one instruction per document kind and
the templates that point to them (SPEC-writing-guidance-layers, ADR-layered-writing-guidance)."""

from __future__ import annotations

import re

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from distsupport.guidance import assert_rule
from docs_support.bundle_text import BUNDLE, raw, text

from devkit_docs.features.documents.models.traces import outcome_traces

INSTRUCTIONS = {
    "shared-backlog",
    "contract-authoring",
    "living-spec-writing",
    "knowledge-usage",
    "knowledge-writing",
    "document-writing",
    "decision-writing",
    "intent-writing",
    "capability-writing",
    "invariant-writing",
    "usecase-writing",
    "ux-writing",
    "architecture-writing",
    "design-writing",
    "domain-writing",
    "operations-writing",
}


def _description(name: str) -> str:
    found = re.search(r"^description: (.+)$", raw(f"instructions/{name}.md"), re.MULTILINE)
    assert found is not None, name
    return found.group(1)


def test_the_core_preset_ships_the_common_and_per_kind_instructions() -> None:
    bundle = load_bundle(BUNDLE)
    kinds = {asset.id: asset.kind for asset in bundle.assets}
    assert {asset for asset in bundle.select(["core"]) if kinds[asset] == "instruction"} == INSTRUCTIONS
    assert {path.stem for path in (BUNDLE / "instructions").glob("*.md")} == INSTRUCTIONS


def test_every_instruction_header_names_its_trigger_within_the_budget() -> None:
    for name in sorted(INSTRUCTIONS):
        description = _description(name)
        assert description.startswith("Read before"), name
        assert len(description) <= 300, (name, len(description))


def test_no_bundle_file_links_to_the_devkit_repository() -> None:
    """A consumer project must not depend on the authoring repository's documents."""
    link = re.compile(rb"github\.com[/:]mjkimR/devkit", re.IGNORECASE)
    files = [path for path in BUNDLE.rglob("*") if path.is_file()]
    assert files
    assert [str(path.relative_to(BUNDLE)) for path in files if link.search(path.read_bytes())] == []


def test_the_decision_template_and_guide_carry_the_y_statement_and_confirmation() -> None:
    template = text("templates/decision.md")
    assert "## 6. Confirmation" in template and "accepting <downside>" in template
    guide = text("instructions/decision-writing.md")
    assert "Y-statement" in guide and "**Confirmation**" in guide


def test_the_decision_guide_and_template_keep_a_partly_replaced_adr_accepted() -> None:
    guide = raw("instructions/decision-writing.md")
    assert_rule(guide, "`status: superseded`", "`superseded_by`", "only when", "replaces all")
    assert_rule(guide, "stays `accepted`", "without `superseded_by`", "superseded in part by `adr-<new>`")
    assert_rule(guide, "names it in `supersedes`", "which clauses it")
    # The template points to the instruction's Supersession section instead of restating it.
    template = raw("templates/decision.md")
    assert_rule(template, "| superseded (decision-writing, supersession)")
    assert_rule(template, "# supersedes: [adr-<slug>]", "wholly or in part", "(decision-writing, supersession)")
    assert_rule(template, "with `supersedes`", "one statement per earlier adr", "(decision-writing, supersession)")
    assert "Superseded in part by" not in template and "stay Accepted" not in template


@pytest.mark.contract("CAP-DOCS-documentation-ownership#technical-rationale")
@pytest.mark.contract("CAP-DOCS-document-model#outcome-traces")
def test_the_decision_guide_and_template_mark_normative_outcome_clauses() -> None:
    guide = raw("instructions/decision-writing.md")
    assert_rule(guide, "one list item per clause", "declarative sentence without an rfc 2119 keyword")
    assert_rule(guide, "backticked id", "section or rule that holds it", "before the arrow")
    assert_rule(guide, "no trailing prose or IDs", "continuation lines", "MUST, SHOULD and MAY", "keyword traces")
    assert not re.search(r"\brule \d", guide)
    assert_rule(guide, "no document restates", "rationale or context only")
    assert_rule(guide, "follow the restating document", "current rule and its strength")
    assert_rule(guide, "**confirmation**", "restating ids")
    assert "Split a multi-part decision" not in guide
    assert "Give a normative clause one RFC 2119 keyword" not in guide
    assert_rule(guide, "an ADR and to a PADR", "exception procedure", "supersession")
    assert_rule(guide, "lasting technical rationale", "current contracts and Intent")
    assert_rule(guide, "costly to reverse", "cross-cutting", "rejected alternative", "Counting options")
    assert_rule(guide, "`intent-writing`", "selected development approach", "work record")
    template = raw("templates/decision.md")
    clause = "- <declarative clause>. → `CAP-<AREA>-<slug>#<rule-slug>`"
    assert clause + "\n" in template
    example = clause.replace("<declarative clause>", "See `ADR-context`").replace("<AREA>-<slug>#<rule-slug>", "X-y#z")
    direct, legacy = outcome_traces(f"## Decision Outcome\n{example}\n{example} (MUST). See `ADR-more`.")
    assert direct.keyword is None and legacy.keyword == "MUST"
    assert direct.targets == legacy.targets
    (target,) = direct.targets
    assert target.document == "CAP-X-y" and target.slugs == ("z",)
    assert_rule(template, "never its number")
    assert_rule(template, "`arch-<id>`", "rationale clause carries no trace")


def test_the_capability_guide_gives_every_ears_template_and_the_template_points_to_it() -> None:
    guide = text("instructions/capability-writing.md")
    for clause in (
        "`<system> MUST <response>`",
        "`WHEN <event>",
        "`WHILE <state>",
        "`IF <unwanted condition>, THEN",
        "`WHERE <feature",
    ):
        assert clause in guide, clause
    assert "capability-writing" in text("templates/capability.md")


def test_the_usecase_and_architecture_guides_and_the_usecase_template() -> None:
    usecase = text("instructions/usecase-writing.md")
    assert "Example Mapping" in usecase and "Given/When/Then" in usecase
    assert text("templates/usecase.md").count("usecase-writing") == 2
    architecture = text("instructions/architecture-writing.md")
    assert "fitness function" in architecture
    assert_rule(
        raw("instructions/architecture-writing.md"),
        "quality requirement",
        "scenario",
        "source",
        "stimulus",
        "environment",
        "response",
        "measure",
    )


def test_the_decision_guide_prompts_symmetric_drivers_and_options() -> None:
    """SPEC-challenger-and-planning-direction-balance AC-07: plain words, no cross-bundle citation."""
    guide = raw("instructions/decision-writing.md")
    assert_rule(guide, "**context & problem statement**", "current failure or cost", "recurring cost or lock-in")
    assert_rule(
        guide,
        "**decision drivers**",
        "one line per criterion",
        "reversibility, structural coherence and recurring cost against immediate cost",
        "only those that bear on the decision",
    )
    assert_rule(
        guide,
        "**considered options**",
        "keeping the current state when it was viable",
        "both a minimal change and a structural change are viable, include both",
    )
    assert "direction-axes" not in guide and "challenger" not in guide
    for foreign in (".devkit/managed/", "skills/spec", "planning.md", "review-loop.md", "spec skill", "spec bundle"):
        assert foreign not in guide, foreign
