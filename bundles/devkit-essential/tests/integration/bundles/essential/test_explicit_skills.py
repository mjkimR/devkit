"""The skills of ``essential:skills`` are self-contained, and the explicit-only ones say so.

Each skill resolves its references and roles relative to its own ``SKILL.md``, runs in a repository without
``.devkit/`` (every devkit path or command it names is conditional) and names only subagents the bundle ships.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
from devkit_dist.features.distribution.services.bundles import load_bundle
from devkit_dist.features.distribution.services.installation.config import update_config
from devkit_dist.features.distribution.services.installation.discovery import InstalledBundle
from devkit_dist.features.distribution.services.installation.receipt import read_receipt
from devkit_dist.features.distribution.usecases.sync import sync_project
from distsupport.guidance import assert_rule, blocks

PACKAGE = Path(__file__).resolve().parents[4]
ROOT = PACKAGE.parents[1]
# The bundle manifests of every workspace member, following the root [tool.uv.workspace] members.
MEMBERS = {
    pattern: sorted(p.parent for p in ROOT.glob(f"{pattern}/pyproject.toml"))
    for pattern in tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"]["uv"]["workspace"]["members"]
}
assert all(MEMBERS.values()), f"a members pattern matches no member: {MEMBERS}"
MANIFESTS = sorted(m for members in MEMBERS.values() for member in members for m in member.glob("src/**/bundle.toml"))
assert MANIFESTS, "no bundle.toml under the workspace members"
BUNDLE = PACKAGE / "src/devkit_essential/bundles/essential/bundle"
SKILLS = (
    "kit-orchestrate",
    "kit-moonshot",
    "kit-decision-brief",
    "kit-code-sweep",
    "kit-review-triage",
    "kit-polish-skill",
    "kit-retro",
    "kit-product-review",
    "kit-skillify",
    "kit-knowledge",
    "kit-docs-enrich",
)
EXPLICIT = (
    "kit-moonshot",
    "kit-decision-brief",
    "kit-review-triage",
    "kit-polish-skill",
    "kit-retro",
    "kit-product-review",
    "kit-skillify",
    "kit-knowledge",
    "kit-docs-enrich",
)
SUBAGENTS = {"role-worker", "scout", "reviewer", "implementer", "moonshot-designer"}
MAX_BYTES = 12288
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
FORBIDDEN = ("agentkit", "setup-scripts", "disable-model-invocation", "polish-doc")
USER_PATH = re.compile(r"/Users/|/home/|~/|\$HOME\b|%USERPROFILE%")
LINK = re.compile(r"\]\(([^)#:]+)\)")
DEVKIT_MENTION = re.compile(r"\.devkit/|`devkit ")
# A condition that names devkit itself: the clause after if/when/where/unless reaches `.devkit/` or `devkit`.
DEVKIT_CONDITION = re.compile(r"\b(if|when|where|unless)\b[^.;:]*?(\.devkit/|\bdevkit\b)")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
# Sections whose heading states the devkit condition for every block under it: a bundle is installed only by devkit.
CONDITIONAL_HEADINGS = {
    "kit-docs-enrich/references/devkit.md": "## when devkit docs is available",
    "kit-code-sweep/references/docs-drift.md": "## 3. checks where the docs or development bundles are installed",
    "kit-skillify/references/setup.md": "## 2. when devkit is missing or incomplete",
}
SELF_CONTAINED = "CAP-DIST-essential-bundle#self-contained-skills"
DECISION_BRIEF = "CAP-DIST-essential-bundle#decision-brief"
REVIEW_TRIAGE = "CAP-DIST-essential-bundle#review-triage"
POLISH_SKILL = "CAP-DIST-essential-bundle#polish-skill"
RETRO = "CAP-DIST-essential-bundle#task-retrospective"
PRODUCT_REVIEW = "CAP-DIST-essential-bundle#product-review"


def _files(skill: str) -> list[Path]:
    return sorted(path for path in (BUNDLE / "skills" / skill).rglob("*") if path.is_file())


def _skill(skill: str) -> str:
    return (BUNDLE / "skills" / skill / "SKILL.md").read_text()


def _sections(text: str) -> list[tuple[str, str]]:
    """``(heading, body)`` pairs, split at every Markdown heading outside fenced code."""
    parts: list[tuple[str, list[str]]] = [("", [])]
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        if not fenced and re.match(r"#{1,6} ", line):
            parts.append((line.lower(), []))
        else:
            parts[-1][1].append(line)
    return [(heading, "\n".join(body)) for heading, body in parts]


def _workspace_skill_ids() -> set[str]:
    ids: set[str] = set()
    for manifest in MANIFESTS:
        ids |= {a.id for a in load_bundle(manifest.parent).assets if a.kind == "skill"}
    return ids


@pytest.mark.contract(SELF_CONTAINED)
@pytest.mark.parametrize("skill", SKILLS)
def test_every_file_is_small_and_free_of_repository_specifics(skill: str) -> None:
    for path in _files(skill):
        data = path.read_bytes()
        assert len(data) <= MAX_BYTES, path
        text = data.decode()
        for word in FORBIDDEN:
            assert word not in text, (path, word)
        assert not USER_PATH.search(text), path
        assert not DOC_ID.search(text), path


@pytest.mark.contract(SELF_CONTAINED)
@pytest.mark.parametrize("skill", SKILLS)
def test_every_reference_and_role_is_linked_relative_to_the_skill(skill: str) -> None:
    root = BUNDLE / "skills" / skill
    linked = set(LINK.findall(_skill(skill)))
    local = {p.relative_to(root).as_posix() for p in _files(skill) if p.parent.name in ("references", "roles")}
    assert local <= linked, local - linked
    for path in _files(skill):
        for target in LINK.findall(path.read_text()):
            assert (path.parent / target).is_file(), (path, target)


@pytest.mark.contract(SELF_CONTAINED)
@pytest.mark.parametrize("skill", SKILLS)
def test_every_devkit_path_or_command_is_conditional(skill: str) -> None:
    root = BUNDLE / "skills"
    for path in _files(skill):
        pinned = CONDITIONAL_HEADINGS.get(path.relative_to(root).as_posix())
        sections = _sections(path.read_text())
        if pinned:
            assert pinned in {heading for heading, _ in sections}, (path, pinned)
        for heading, body in sections:
            if heading == pinned:
                continue
            for block in blocks(body):
                _assert_devkit_sentences_are_conditional(path, block)


def _assert_devkit_sentences_are_conditional(path: Path, block: str) -> None:
    """Each sentence naming a devkit path or command states a devkit condition or is the ``otherwise`` of one."""
    conditioned = False
    for sentence in SENTENCE_END.split(block):
        conditioned = conditioned or bool(DEVKIT_CONDITION.search(sentence))
        if DEVKIT_MENTION.search(sentence):
            otherwise = conditioned and sentence.startswith("otherwise")
            assert DEVKIT_CONDITION.search(sentence) or otherwise, (path, sentence)


@pytest.mark.contract(SELF_CONTAINED)
@pytest.mark.parametrize("skill", SKILLS)
def test_only_bundled_subagents_and_no_other_skill_are_named(skill: str) -> None:
    others = _workspace_skill_ids() - set(SKILLS)
    assert {"spec", "spec-orchestrate", "discovery"} <= others
    for path in _files(skill):
        text = path.read_text()
        assert set(re.findall(r"`([\w-]+)` subagent", text)) <= SUBAGENTS, path
        for other in others:
            # A hyphenated id is unambiguous anywhere; a one-word id is a skill name only in a reference form.
            forms = [rf"[/$]{re.escape(other)}\b", rf"skills/{re.escape(other)}\b", rf"`{re.escape(other)}`"]
            if "-" in other:
                forms.append(rf"(?<![\w-]){re.escape(other)}(?![\w-])")
            for form in forms:
                assert not re.search(form, text), (path, other, form)


@pytest.mark.contract(DECISION_BRIEF, REVIEW_TRIAGE, POLISH_SKILL, RETRO, PRODUCT_REVIEW)
@pytest.mark.parametrize("skill", EXPLICIT)
def test_each_explicit_skill_runs_only_on_explicit_invocation(skill: str) -> None:
    text = _skill(skill)
    head, body = text.split("---\n", 2)[1:]
    description = " ".join(head.split())
    assert "Use only when the user explicitly invokes" in description, skill
    assert_rule(body, "run only when the user explicitly invokes this skill")


@pytest.mark.contract(
    "CAP-DIST-essential-bundle#documentation-review-entry",
    "CAP-DIST-essential-bundle#unclear-review-focus",
)
def test_docs_enrich_resolves_focus_before_discovery() -> None:
    text = _skill("kit-docs-enrich")
    assert_rule(text, "explicitly invokes", "$kit-docs-enrich", "/kit-docs-enrich")
    assert_rule(text, "start immediately", "Intent", "Knowledge", "drift", "area", "path", "question", "broad pass")
    assert_rule(text, "broad pass", "sample one", "combine supplied constraints")
    assert_rule(text, "only if focus is unclear", "ask once in one line", "recommendation", "wait", "before deeper")
    assert_rule(text, "quick permitted status", "without a signal", "public reader path", "without asking again")
    assert_rule(text, "only evidence needed", "original basis", "matching senses", "contract, behavior and tests")
    assert_rule(text, "on that path", "untouched starter only when", "reader's question unanswered")
    assert_rule(text, "skip intentional empty examples", "optional sections")
    assert_rule(text, "fill a gap only with verified project evidence", "authorization for that edit")
    assert_rule(text, "lookup only", "general edit permission", "no curation candidates", "no Knowledge edits")


@pytest.mark.contract(
    "CAP-DIST-essential-bundle#recurring-choice-discovery",
    "CAP-DIST-essential-bundle#intent-interview",
    "CAP-DIST-essential-bundle#first-round",
    "CAP-DIST-essential-bundle#decision-context",
    "CAP-DIST-essential-bundle#interview-skips",
    "CAP-DIST-essential-bundle#answer-boundaries",
)
def test_docs_enrich_interviews_only_for_open_priorities() -> None:
    text = _skill("kit-docs-enrich")
    assert_rule(text, "selected focus", "prior decisions", "materially change", "even when behavior is clear")
    assert_rule(text, "skip settled cases", "minor details", "Knowledge-only", "even if there is no fix")
    assert_rule(text, "unchecked", "missing passage", "hold dependent conclusions", "unaffected clauses")
    assert_rule(text, "five groups", "count", "once", "both a fix and an interview question")
    assert_rule(text, "ask proactively", "one question at a time", "broadest", "after each reply", "drop questions")
    assert_rule(text, "situation", "stakes", "who bears", "cost", "explain why", "missing grounds")
    assert_rule(text, "three questions", "first round", "including follow-ups", "wait for interest")
    assert_rule(
        text, "free answer", "skip", "item", "topic", "whole interview", "rest of the review", "independent work"
    )
    assert_rule(text, "partial reply", "explicit terms", "future cases", "unstated costs unknown", "section 3")
    assert_rule(text, "unanswered choices open", "silence", "one-off", "discretion", "no priority")


@pytest.mark.contract(
    "CAP-DIST-essential-bundle#useful-changes",
    "CAP-DIST-essential-bundle#review-detail",
    "CAP-DIST-essential-bundle#empty-documentation-review",
)
def test_docs_enrich_keeps_decisions_visible_and_evidence_available_by_item() -> None:
    text = _skill("kit-docs-enrich")
    assert_rule(text, "preserve the contract", "code defects separately", "hold unsupported", "ask only")
    assert_rule(text, "nothing merits upkeep", "checked scope", "material limitations", "stop")
    assert_rule(text, "rank", "at most five groups in total", "fixes and decisions", "reserve room", "pending decision")
    assert_rule(text, "checked scope", "counts", "groups are omitted", "omit empty")
    assert_rule(text, "batch verified fixes", "fully sourced", "short change and destination", "stable number")
    assert_rule(text, "open question", "materially different", "cases", "consequence", "recommend", "evidence")
    assert_rule(text, "details for 2", "only that item", "reader question", "lookup trace", "risk", "source lines")
    assert_rule(text, "proposed wording", "without treating them as approval")


@pytest.mark.contract(
    "CAP-DIST-essential-bundle#edit-authority",
    "CAP-DIST-essential-bundle#evidence-refresh",
    "CAP-DIST-essential-bundle#reader-verification",
    "CAP-DIST-essential-bundle#proposal-challenge",
)
def test_docs_enrich_preserves_review_and_scoped_edit_grants() -> None:
    text = _skill("kit-docs-enrich")
    assert_rule(text, "fresh read-only", "reviewer", "disclose the limit", "challenge the proposals yourself")
    assert_rule(text, "apply all", "only the displayed batch", "apply except 2", "only 2", "answer selects no batch")
    assert_rule(text, "read-only", "prior grant only for matching", "verification and challenge")
    assert_rule(text, "reopen the evidence and target", "concurrent changes", "hold anything beyond the grant")
    assert_rule(text, "repeat the lookup", "different wording", "original mode and filters")


@pytest.mark.contract(RETRO)
def test_retro_limits_evidence_and_stops_without_creating_work() -> None:
    text = _skill("kit-retro")
    assert_rule(text, "no argument", "latest task", "actually used")
    assert_rule(text, "free-form focus", "limit the review")
    assert_rule(text, "start [focus]", "in conversation only", "end observation")
    assert_rule(text, "never read host transcripts")
    assert_rule(text, "do not delegate, edit files, file feedback or start follow-up work")
    assert_rule(text, "P1", "wrong result")
    assert_rule(text, "P2", "small change", "demonstrated risk")
    assert_rule(text, "P3", "minor inconvenience", "safe to skip")
    assert_rule(text, "if only P3 remains, recommend no change", "end without asking for a decision")


@pytest.mark.contract(DECISION_BRIEF)
def test_decision_brief_ships_a_skill_local_challenger_role() -> None:
    assert (BUNDLE / "skills/kit-decision-brief/roles/challenger.md").is_file()
    assert_rule(
        _skill("kit-decision-brief"), "`role-worker`", "[roles/challenger.md](roles/challenger.md)", "role file"
    )


@pytest.mark.contract(POLISH_SKILL)
def test_polish_skill_creates_its_scratch_directory_with_mktemp() -> None:
    assert_rule(_skill("kit-polish-skill"), "`<scratch>`", "`mktemp -d`", "create it once per run")


@pytest.mark.contract(POLISH_SKILL)
def test_polish_skill_applies_the_authoring_rules_only_when_that_bundle_is_installed() -> None:
    assert_rule(
        _skill("kit-polish-skill"),
        "if the repository holding the skill has the `authoring` bundle installed",
        "agent-asset-writing.md",
        "otherwise use [review-checklist.md](references/review-checklist.md) alone",
    )


@pytest.mark.contract(POLISH_SKILL)
def test_polish_skill_edits_no_managed_or_projected_copy() -> None:
    assert_rule(
        _skill("kit-polish-skill"),
        "if the repository has `.devkit/`",
        "`.devkit/managed/`",
        "projected skill root",
        "`.claude/skills/`",
        "`.agents/skills/`",
        "edit nothing",
        "source bundle or `devkit override`",
    )


@pytest.mark.contract(REVIEW_TRIAGE, "CAP-DIST-essential-bundle#optional-review-evidence")
def test_triage_distinguishes_an_ambiguous_unit_from_a_bug_and_a_preference() -> None:
    sections = dict(_sections(_skill("kit-review-triage")))
    rubric = sections["## guardrails"]
    assert_rule(rubric, "`P1`", "broken contract", "reachable", "concrete trigger")
    assert_rule(rubric, "`P2`", "correctness hazard", "clear payoff", "low-complexity fix")
    assert_rule(
        rubric,
        "if neither applies",
        "optional `P3`",
        "reachable use at `file:line`",
        "code evidence",
        "local ambiguity or unnecessary step",
        "low-risk, behavior-preserving local fix",
        "`timeout_ms`",
        "wrong units is `P1`",
        "drop a preference for `delay`",
    )
    assert_rule(rubric, "taste renames", "formatter or linter")
    assert_rule(rubric, "at any grade", "simplify")
    assert_rule(rubric, "zero findings", "do not pad")
    assert "no qualifying `P1` or `P2`" not in rubric


@pytest.mark.contract("CAP-DIST-essential-bundle#code-reviewer-role", "CAP-DIST-essential-bundle#reviewer-return")
def test_reviewers_return_evidence_and_leave_edits_to_the_fix_step() -> None:
    text = _skill("kit-review-triage")
    assert_rule(text, "reviewers and verifiers read-only", "report only", "skip all edits and automatic follow-up")
    assert_rule(text, "independent of the author")
    assert_rule(text, "edit nothing", "ask the user nothing")
    assert_rule(text, "concrete trigger path", "minimal proportionate fix")
    assert_rule(text, "if orchestrating", "`implementer`", "disjoint write scope", "local checks", "serialize")
    assert_rule(text, "working solo", "apply the minimal fixes directly")


@pytest.mark.contract(
    "CAP-DIST-essential-bundle#bounded-review-rework", "CAP-DIST-essential-bundle#remaining-suggestions"
)
def test_triage_repairs_actionable_grades_but_only_a_verified_p1_triggers_follow_up() -> None:
    sections = dict(_sections(_skill("kit-review-triage")))
    repair, repeat = sections["## procedure"].split("5. Decide whether to repeat")
    assert_rule(repair, "verified `P1` before edits")
    assert_rule(repair, "fix confirmed `P1` and `P2`", "only grade")
    assert_rule(repair, "exceeds scope", "leave it open")
    assert_rule(repair, "run relevant tests", "failed or unverified fixes open")
    assert_rule(repeat, "no `P1`", "stop reviewing after the fixes and checks", "`P2` or `P3` alone never starts")
    assert_rule(
        repeat,
        "round 1 found a verified `P1`",
        "edits were made for a `P1` or `P2`",
        "`re-review`",
        "all prior findings",
    )
    assert_rule(repeat, "diff since round 1", "supplied findings")
    assert_rule(repeat, "stop after two rounds", "final round")
    assert_rule(repeat, "no `P1` or `P2` could be edited", "report the open issues directly")
    assert_rule(sections["## output"], "each surviving `P3` once", "across rounds", "invalidated by fixes")


@pytest.mark.contract("CAP-DIST-essential-bundle#triage-fixes", "CAP-DIST-essential-bundle#remaining-suggestions")
def test_triage_fixes_only_a_trivial_p3_and_reverts_it_when_a_check_fails() -> None:
    repair = dict(_sections(_skill("kit-review-triage")))["## procedure"].split("4. For a report-only request")[1]
    assert_rule(
        repair,
        "confirmed `P3`",
        "only grade",
        "few lines inside the target",
        "no behavior, public name, contract, documented rule or test expectation",
    )
    assert_rule(repair, "check fails because of it", "nothing can verify it", "revert it")
    assert_rule(repair, "leave every other `P3` for the user")
    assert repair.index("Fix confirmed `P1` and `P2`") < repair.index("fix a confirmed `P3`")


@pytest.mark.contract(REVIEW_TRIAGE, "CAP-DIST-essential-bundle#triage-follow-up")
def test_supplied_direct_and_delegated_findings_are_graded_before_follow_up_filtering() -> None:
    text = _skill("kit-review-triage")
    sections = dict(_sections(text))
    assert_rule(sections["## input"], "un-triaged", "skip step 2")
    collect, triage = sections["## procedure"].split("3. **Triage and re-process.**")
    assert_rule(collect, "review the target directly", "`## Guardrails`", "active round-mode rules")
    assert_rule(collect, "entire `## Guardrails` section verbatim")
    assert_rule(collect, "`[P1|P2|P3] <file:line>`", "optional improvements", "proportionate fix")
    assert_rule(
        collect, "one status per prior finding", "`file:line`", "grade from evidence", "exclude new `P2` and `P3`"
    )
    assert "`[P1|P2]" not in collect
    assert_rule(triage, "deduplicate by root cause", "each prior identity")
    assert_rule(triage, "`resolved` or `unresolved`", "`file:line`", "prior defect open as `P1`")
    assert_rule(triage, "independently grade", "all sources", "regardless of incoming label", "`P3` or `dropped`")
    assert triage.index("Independently grade") < triage.index("keep only unresolved prior findings")
    assert_rule(triage, "after grading", "fix-introduced `P1`", "drop new `P2` and `P3`", "untouched code")
    assert_rule(triage, "done when", "`P1`, `P2` or `P3`", "status with evidence")
    assert "`P1`, `P2`, or `dropped`" not in triage


@pytest.mark.contract(
    REVIEW_TRIAGE, "CAP-DIST-essential-bundle#optional-review-evidence", "CAP-DIST-essential-bundle#triage-verification"
)
def test_verifier_checks_local_evidence_without_grades_even_for_correct_code() -> None:
    procedure = dict(_sections(_skill("kit-review-triage")))["## procedure"]
    verify = procedure.split("2. Verify every candidate")[1].split("3. Mark each prior")[0]
    assert_rule(verify, "verify directly", "multiple cross-file", "one fresh `reviewer`", "without substitution")
    assert_rule(verify, "strip all proposed grades (`P1`, `P2`, `P3`)", "your verdict")
    assert_rule(verify, "apply these rules directly", "pass them verbatim")
    rules = verify.split("delegated verifier:")[1]
    assert_rule(rules, "cited use in context", "code evidence", "refute", "correct behavior alone")
    assert_rule(rules, "no grade", "confirmed | refuted", "file:line")
    assert not re.search(r"\bP[123]\b", rules)


@pytest.mark.contract("CAP-DIST-essential-bundle#triage-summary", "CAP-DIST-essential-bundle#triage-follow-up")
def test_triage_reports_open_items_separately_from_resolved_and_filtered_counts() -> None:
    output = dict(_sections(_skill("kit-review-triage")))["## output"]
    assert_rule(output, "only surviving open findings", "including zeros")
    assert_rule(output, "Summary: P1: <n>, P2: <m>, P3: <k> — <verdict>")
    assert "P2: <m> —" not in output
    assert_rule(output, "report applied changes", "separately from open findings")
    assert_rule(output, "`P1` is `0`", "No further review round needed")
    assert_rule(output, "`P1` is greater than `0`", "Unresolved P1")
    assert_rule(output, "`P1 (Must-fix)`, `P2 (Should-fix)` then `P3 (Optional)`", "omit empty", "`unresolved`")
    assert_rule(output, "no findings survive", "right after the summary")
    assert_rule(output, "latest verified status", "reopened findings only as unresolved")
    assert_rule(output, "`Resolved prior findings`", "`file:line` fix evidence")
    assert_rule(output, "only `dropped` candidates", "not `resolved`")


@pytest.mark.contract("CAP-DIST-essential-bundle#skill-polish-verification")
def test_polish_traces_authority_and_cost_before_proposing_changes() -> None:
    skill = BUNDLE / "skills/kit-polish-skill"
    checklist = (skill / "references/review-checklist.md").read_text()
    assert_rule(checklist, "recovery", "actor", "scope", "exception")
    assert_rule(checklist, "independent work", "same lookup", "shared writes")
    assert_rule(checklist, "unapplied proposals", "routing", "authority")
    assert_rule((skill / "roles/critic.md").read_text(), "repeated work", "isolation")
    router = _skill("kit-polish-skill")
    assert_rule(router, "unchanged callers", "automatic defaults", "exceptions", "both ends of a move")
    assert_rule(router, "restore", "automatically", "brief omits it")
    assert_rule(router, "reuse successful evidence", "inputs", "scope")
    assert_rule(router, "wording alone", "static comparison")


@pytest.mark.contract("CAP-DIST-essential-bundle#skill-purpose-check")
def test_polish_reports_a_skill_that_can_miss_its_purpose() -> None:
    skill = BUNDLE / "skills/kit-polish-skill"
    checklist = (skill / "references/review-checklist.md").read_text()
    assert_rule(
        checklist,
        "result a user should observe from an ordinary request",
        "first actions an agent takes",
        "follow every line and still miss that result",
        "behavior proposal",
        "missing trigger",
    )
    assert_rule(checklist, "exception", "many ordinary requests", "agent's judgment", "accept", "explicit, bounded")
    assert_rule(checklist, "main agent", "to a subagent", "when to hand it off", "missing trigger")
    assert_rule(
        (skill / "roles/critic.md").read_text(),
        "`Purpose: met`",
        "`Purpose: at risk`",
        "even without findings",
        "exactly when",
    )
    report = _skill("kit-polish-skill")
    assert_rule(report, "`Purpose: met / at risk`", "reason", "even when the outcome is clean", "either round")
    assert_rule(report, "`Purpose: not checked`", "cause")


@pytest.mark.contract("CAP-DIST-essential-bundle#skill-polish-verification")
def test_polish_matches_isolated_comparisons_to_changed_decisions() -> None:
    checks = (BUNDLE / "skills/kit-polish-skill/references/behavior-check.md").read_text()
    assert_rule(checks, "positive match", "near-miss", "only the name, description")
    assert_rule(checks, "explicit-only", "in-scope invocation", "out-of-scope", "supported action")
    assert_rule(checks, "prerequisite order", "actual brief")
    assert_rule(checks, "failure", "who may repair")
    assert_rule(checks, "two fresh", "parallel", "isolated inputs")
    assert_rule(checks, "restore any regression", "rerun affected cases")


@pytest.mark.contract(SELF_CONTAINED)
def test_knowledge_invocation_requests_curation_under_existing_authority() -> None:
    skill = _skill("kit-knowledge")
    assert_rule(skill, "curation request", "no extra access", "disclosure", "write authority", "installed globally")
    assert_rule(skill, "Materials the user designates", "current conversation", "never as a citation")
    assert_rule(skill, "get-context docs", "missing", "leave Knowledge unchanged")
    assert_rule(skill, "knowledge-usage", "knowledge-writing", "matching sense", "create, supplement or correct")
    assert_rule(skill, "changed addresses", "verification results", "blocked items", "candidate")
    assert skill.index("get-context docs") < skill.index("knowledge-writing")


@pytest.mark.contract(SELF_CONTAINED)
def test_skillify_separates_step_evidence_from_learning_consent() -> None:
    capture = _skill("kit-skillify")
    assert_rule(capture, "future work", "without performing it")
    assert_rule(capture, "observations", "requested steps", "inferred assumptions", "passing check", "observed result")
    assert_rule(capture, "without passing evidence", "untried work", "failed or missing checks", "unverified")
    assert_rule(capture, "unverified", "prerequisites", "verification method", "observable pass condition")
    assert_rule(capture, "performance comparison", "matching conditions", "unverified", "no speedup")
    assert_rule(capture, "unselected", "preserve", "match alone never starts")
    assert_rule(capture, "already matches", "without a creation question", "even on refusal", "adding or removing")
    assert_rule(capture, "distribution retry", "saved source and permissions", "resume incomplete checks")
    assert_rule(capture, "requested switch", "owning source", "maintenance", "repairing all links", "same approval")
    assert_rule(capture, "OFF leaves no review references", "one local review")
    assert_rule(capture, "explicit ON or OFF", "ask once before writing", "chance to answer")
    assert_rule(capture, "default is OFF", "knowledge", "propose changes")
    assert_rule(capture, "recommend ON", "reason specific", "silence", "unclear reply", "OFF", "retries")
    assert_rule(capture, "with OFF", "omit every review call and link")
    assert_rule(capture, "with OFF", "skip automatic review", "writes", "proposals", "at creation and use")
    assert_rule(capture, "only with ON", "actual work", "requirements alone", "defer review")
    assert_rule(capture, "distribution retry", "go to section 4")
    assert_rule(capture, "if blocked", "go to section 4")
    report = capture.split("## 4. Report every outcome")[1]
    assert_rule(
        report, "every input and learning choice", "retries", "distribution checks separately from step evidence"
    )


@pytest.mark.contract(SELF_CONTAINED)
def test_skillify_copies_lookup_for_every_skill_and_review_only_on_request() -> None:
    capture = _skill("kit-skillify")
    assert_rule(capture, "conversation only", "work and checks finish")
    assert_rule(capture, "already matches", "reuse its source", "single decision batch")
    assert_rule(capture, "mandatory checks", "lookup fails")
    assert_rule(capture, "copy", "references/reuse.md", "new skill's own")
    assert_rule(capture, "before a context-dependent choice", "unlinked")
    assert_rule(capture, "only with ON", "append this call")
    assert_rule(capture, "after the task and checks", "once", "[Review](references/reuse.md)")
    reuse = (BUNDLE / "skills/kit-skillify/references/reuse.md").read_text()
    assert "kit-skillify" not in reuse
    assert_rule(reuse, "read permissions", "conversation until work and checks finish", "save nothing during Lookup")
    assert_rule(reuse, "choices left open", "required reset", "prescribed comparison")
    common, review = reuse.split("## Review")
    assert "review" not in common.lower()
    criteria, changes = common.split("## Changes")
    assert_rule(criteria, "read-only lookup stop here", "permits writes")
    assert_rule(changes, "requested maintenance", "never ask for a learning choice", "evidence labels")
    assert "skill-learning" not in criteria
    assert_rule(capture, "never route skill observations through ordinary curation", "even with write access")
    assert_rule(criteria, "docs support is missing", "unsaved", "continue independent work")
    assert_rule(criteria, "knowledge-usage", "permitted topics and namespaces", "knowledge-writing")
    assert criteria.index("knowledge-usage") < criteria.index("stop here") < criteria.index("knowledge-writing")
    assert_rule(criteria, "only when this skill calls for curation", "eligibility", "write authority", "verification")
    assert_rule(criteria, "actual permissions", "unsaved candidates", "conflicts", "changed judgments")
    assert "devkit docs search" not in criteria
    assert_rule(review, "after the work and checks", "actual write permissions")
    assert_rule(review, "only novel experience", "skill-learning")
    assert_rule(changes, "before proposing a safeguard", "obsolete steps", "mandatory checks", "remaining risk")
    assert_rule(review, "simplifications", "safeguard check under Changes")
    assert_rule(changes, "conflicts", "changed judgments", "one decision batch", "before and after", "dependencies")
    assert_rule(changes, "recheck", "approved", "declined", "deferred", "stale", "without another round")
    assert_rule(review, "unverified steps and assumptions", "out of Knowledge")
    assert_rule(review, "overlapping reviews", "Changes")
    assert_rule(changes, "bundle validate", "bundle plan", "sync --check", "fresh use")
    assert_rule(changes, "preserve activation", "unselected source", "isolated fixture", "live projection gap")


@pytest.mark.contract(SELF_CONTAINED)
def test_skillify_setup_example_builds_a_local_user_only_preset(tmp_path: Path) -> None:
    setup = (BUNDLE / "skills/kit-skillify/references/setup.md").read_text()
    assert_rule(setup, "interrupted sync", "sync --recover", "lock and receipt", "sync --locked")
    assert_rule(setup, "only missing setup", "permission")
    assert_rule(setup, "collision", "never overwrite", "managed files or projections")
    assert_rule(setup, "sync --check", "receipt", "actual host copy")
    assert_rule(setup, "safe fixture", "unaffected case", "only loading", "recheck sources", "retrying")
    assert_rule(
        setup, "preserve existing selections", "authorized initial setup", "unselected match", "isolated fixture"
    )
    package, header, asset = re.findall(r"```toml\n(.*?)```", setup, re.DOTALL)
    provider = tomllib.loads(package)["project"]["entry-points"]["devkit.bundles"]
    root = tmp_path / "src" / provider["orchard"] / "bundle"
    skill = root / "skills/regenerate-fixtures"
    skill.mkdir(parents=True)
    (root / "bundle.toml").write_text(header + "\n" + asset)
    (skill / "SKILL.md").write_text("---\nname: regenerate-fixtures\ndescription: Refresh fixtures.\n---\n")
    bundle = load_bundle(root)
    assert bundle.name == "orchard"
    assert bundle.select(["tasks"]) == {"regenerate-fixtures"}
    assert bundle.assets[0].invocation == "user"

    # Exercise the actual copy boundary and both source edits without installing the creator.
    capture = _skill("kit-skillify")
    reuse = (BUNDLE / "skills/kit-skillify/references/reuse.md").read_text()
    instructions = capture.split("## 3. Write and verify")[1]
    common, enabled = instructions.split("Only with ON, include the full reference")
    procedure = "\n".join(re.findall(r"^   > (.+)$", common, re.MULTILINE))
    call = re.findall(r"^   > (.+)$", enabled, re.MULTILINE)
    assert len(call) == 1 and "[Review]" in call[0]
    assert "[Lookup]" in procedure and "[Changes]" in procedure
    provider_bundle = InstalledBundle("orchard-devkit", bundle.version, bundle)
    unselected = tmp_path / "unselected"
    unselected.mkdir()
    update_config(unselected, agents=["codex"])
    update_config(tmp_path, presets={"orchard": ["tasks"]}, agents=["codex"])
    reference = skill / "references/reuse.md"
    reference.parent.mkdir()
    router = skill / "SKILL.md"
    projected = tmp_path / ".agents/skills/regenerate-fixtures"
    evidence = "Always compare. Sample comparison passed on stale input.\n"
    router.write_text(router.read_text() + evidence + procedure)
    common_guide, review = reuse.split("## Review")
    reference.write_text(common_guide)
    for learning in (False, True, False):
        if learning:
            router.write_text(router.read_text() + "\n" + call[0])
            reference.write_text(reference.read_text() + "## Review" + review)
        elif "## Review" in reference.read_text():
            router.write_text(router.read_text().removesuffix("\n" + call[0]))
            reference.write_text(reference.read_text().split("## Review")[0])
        # Check an unselected source edit without enabling its preset for that consumer.
        sync_project(unselected, [provider_bundle])
        assert not (unselected / ".agents/skills/regenerate-fixtures").exists()
        sync_project(tmp_path, [provider_bundle])
        receipt = read_receipt(tmp_path)
        assert receipt is not None
        assert [a.id for a in receipt.assets("skill")] == ["regenerate-fixtures"]
        body = (projected / "SKILL.md").read_text()
        assert body == router.read_text()
        assert evidence + procedure in body
        assert_rule(body, "keep skill observations out of ordinary curation", "even with write access")
        assert set(LINK.findall(body)) == {"references/reuse.md"}
        guide = (projected / "references/reuse.md").read_text()
        assert guide == reference.read_text()
        assert guide.startswith(common_guide)
        assert "## Lookup" in guide and "## Changes" in guide
        assert_rule(guide, "before proposing a safeguard", "mandatory checks", "remaining risk")
        assert ("[Review]" in body) == ("## Review" in guide) == learning
        assert ("skill-learning" in guide) == learning
        if not learning:
            assert "review" not in (body + guide).lower()
            assert_rule(guide, "requested maintenance", "evidence labels")
            assert_rule(guide, "specifically approved", "still-current", "dependencies")
        assert "allow_implicit_invocation: false" in (projected / "agents/openai.yaml").read_text()
