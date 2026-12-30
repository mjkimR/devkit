"""The ``kit-code-sweep`` skill: a router over one checklist per area that decides findings and applies nothing."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from distsupport.guidance import assert_rule

PACKAGE = Path(__file__).resolve().parents[4]
SKILL = PACKAGE / "src/devkit_essential/bundles/essential/bundle/skills/kit-code-sweep"
AREAS = ("mcp-surface", "cli-surface", "cleanup", "performance", "tests", "docs-drift", "docs-compress", "docs-split")
MAX_BYTES = 12288
DOC_ID = re.compile(r"\b(ADR|PADR|CAP|UC|UX|ARCH|SPEC|PROP|MS|MAT|FB)-[A-Za-z0-9]")
CAP = "CAP-DLV-maintenance-sweep"


def _skill() -> str:
    return (SKILL / "SKILL.md").read_text()


def _reference(area: str) -> str:
    return (SKILL / f"references/{area}.md").read_text()


def _files() -> list[Path]:
    return sorted(path for path in SKILL.rglob("*") if path.is_file())


@pytest.mark.contract(f"{CAP}#one-code-sweep-skill")
def test_the_router_links_one_reference_per_area_with_its_read_condition() -> None:
    assert {p.name for p in (SKILL / "references").iterdir()} == {f"{name}.md" for name in (*AREAS, "run-protocol")}
    text = _skill()
    link = "(references/run-protocol.md)"
    assert text.count(link) == 1
    assert_rule(text[: text.index("## 1. Start")], "before start", "read and follow", link)
    assert re.findall(r"\]\(references/([a-z-]+)\.md\)", text) == ["run-protocol", *AREAS]
    assert_rule(text, "tests are selected", "inspect resources before baseline collection")
    for area in AREAS:
        # Each area's table row links its reference and states when to read it.
        assert_rule(text, f"(references/{area}.md)", "| before ")


@pytest.mark.contract(f"{CAP}#entry")
def test_only_an_explicit_invocation_runs_it_and_nothing_authorizes_a_change() -> None:
    text = _skill()
    assert "Use only when the user explicitly invokes /kit-code-sweep" in " ".join(text.split("---\n", 2)[1].split())
    assert_rule(
        text,
        "run only when the user explicitly invokes this skill",
        "after an agent offered it",
        "selection, an offer, invocation",
        "clean check authorize no change",
        "stops at the decision round with nothing applied",
    )


@pytest.mark.contract(f"{CAP}#entry")
def test_an_unattended_run_settles_unanswered_intake_without_choosing_for_the_user() -> None:
    text = _skill()
    assert_rule(text[: text.index("## 1. Start")], "unattended run", "unanswered intake", "section 1, step 2")
    start = text[text.index("## 1. Start") : text.index("## 2. Areas")]
    assert_rule(start, "unattended run", "do not wait", "choose nothing for the user")
    assert_rule(
        start,
        "areas, scope or a needed report path:",
        "end the run before step 3",
        "name the missing items",
        "write nothing, including the report",
    )
    assert_rule(start, "an area's fit:", "leave the area out", "coverage gap")
    assert_rule(start, "the test command:", "skip test runs", "`not_run`", "coverage gap")
    assert_rule(start, "the test aims:", "assumption")
    # The tests checklist owns what a missing aim becomes.
    assert_rule(_reference("tests"), "record a missing aim as an assumption")


@pytest.mark.contract(f"{CAP}#managed-files-protected")
def test_managed_and_projected_files_are_read_only_findings_targets() -> None:
    assert_rule(
        _skill(),
        "if the repository has `.devkit/`",
        "`.devkit/managed/`",
        "projected agent files",
        "read-only",
        "source bundle or `devkit override`",
    )


@pytest.mark.contract(f"{CAP}#verified-findings")
def test_findings_are_verified_at_their_location_with_evidence_and_cost() -> None:
    text = _skill()
    assert_rule(
        text,
        "check each candidate at every cited location",
        "both sides",
        "re-run any verification, reachability or measurement command",
        "drop a claim you cannot confirm",
    )
    assert_rule(text, "drop a candidate without named evidence and cost", "count it")


@pytest.mark.contract(f"{CAP}#priorities")
def test_findings_carry_priorities_and_p3_is_listed_in_the_report_only() -> None:
    text = _skill()
    assert_rule(text, "`P1`:", "real bug", "measured performance cost", "test that proves nothing", "misleads")
    assert_rule(text, "`P2`:", "maintenance cost with a clear payoff")
    assert_rule(text, "`P3`:", "nitpick", "count it in the coverage", "list it in the report", "do not present it")
    assert_rule(text, "decision round gives only the count", "the report lists them")
    protocol = _reference("run-protocol")
    assert_rule(
        protocol, "each distinct `P3` once", "area", "`file:line`", "observation", "smallest fix", "no decision"
    )


@pytest.mark.contract(f"{CAP}#one-decision-round")
def test_one_decision_round_records_each_decision_and_leaves_unanswered_ones_pending() -> None:
    text = _skill()
    assert_rule(text, "every finding of the run in one message", "`P1` first")
    assert_rule(text, "| behavior change or fix |", "regression evidence")
    assert "work item" not in text.lower()
    assert_rule(text, "provenance")
    assert_rule(text, "unanswered finding pending", "nothing applied")


@pytest.mark.contract(f"{CAP}#one-decision-round")
def test_a_deferred_finding_proposes_its_follow_up_and_the_run_creates_none() -> None:
    text = _skill()
    assert_rule(text, "the run report is the only file this skill writes in the repository")
    assert_rule(text, "| defer |", "restart condition", "proposed new one that the run does not create")
    assert_rule(
        text,
        "before proposing a follow-up",
        "reuse a match",
        "record the proposed destination in the report",
        "create no feedback file, issue or other item during the run",
    )


@pytest.mark.contract(f"{CAP}#exit-without-application")
def test_the_run_ends_with_a_local_report_and_prescribes_no_application() -> None:
    text = _skill()
    assert_rule(
        text, "end the run when every verified finding has a recorded decision or stays pending", "report is written"
    )
    assert_rule(text, "apply no change", "prescribe no way to apply one", "caller's choice")
    assert_rule(text, "local markdown file")
    assert_rule(_reference("run-protocol"), "`stopped at decision round`", "`decided`", "`partially decided`")
    for path in _files():
        content = path.read_text()
        lowered = content.lower()
        assert "apply mode" not in lowered and "applier" not in lowered, path
        assert not re.search(r"[/$]spec\b|spec-orchestrate|spec-delegate", content), path


@pytest.mark.contract(f"{CAP}#temporary-plan", f"{CAP}#inline-fallback")
def test_only_the_main_agent_uses_a_verified_private_plan_or_an_inline_fallback() -> None:
    assert_rule(_skill(), "only the main agent", "temporary notes outside the repository")
    protocol = _reference("run-protocol")
    assert_rule(protocol, "outside the repository", "git directory", "symlinks", "before creating anything")
    assert_rule(protocol, "mktemp -d", "once", "absolute", "private directory", "under that physical parent")
    assert_rule(protocol, "<scratch>/plan.md", "only the main agent", "summaries inline")
    assert_rule(protocol, "disclose the fallback", "plan inline", "lost evidence", "gap", "never fall back")
    assert_rule(protocol, "handled stop", "verified notes and empty directory", "unknown contents", "without its path")


@pytest.mark.contract(f"{CAP}#cross-batch-evidence")
def test_cross_batch_review_uses_bounded_leads_and_checks_sources_before_verify() -> None:
    protocol = _reference("run-protocol")
    assert_rule(_skill(), "cross-batch review", "gap before verify")
    assert_rule(_skill(), "finders read-only", "only the main agent runs tests and measurements", "serially")
    assert_rule(protocol, "once per distinct scope and revision", "never substitute discovery")
    assert_rule(protocol, "`scout`", "`reviewer`", "locally", "gap")
    assert_rule(protocol, "read-only work", "run no tests or timed measurements")
    assert_rule(protocol, "provisional group rows", "candidate keys", "every path read")
    assert_rule(protocol, "no local findings", "eight short lines", "file:line", "omitted scope")
    assert_rule(protocol, "after all returns or declared gaps", "one read-only `reviewer`", "coverage", "digests")
    assert_rule(protocol, "read both locations", "comparison gap")
    assert_rule(protocol, "independently verify both locations", "demonstrated cost")


@pytest.mark.contract(f"{CAP}#coverage-reconciliation")
def test_expected_groups_and_missing_work_are_accounted_for_before_the_decision_round() -> None:
    protocol = _reference("run-protocol")
    assert_rule(protocol, "each path once per area", "shared configuration", "root documents")
    assert_rule(protocol, "`##`", "`###`", "parent's checks")
    assert_rule(protocol, "inventory", "expected groups per batch", "before dispatch")
    for result in ("checked N", "clean", "N/A (reason)", "gap (reason)"):
        assert_rule(protocol, f"| `{result}`")
    assert_rule(protocol, "post-change proof", "required evidence", "execution outside the sweep")
    assert_rule(protocol, "zero findings", "actual reads", "unfinished batches", "unsampled paths")
    assert_rule(_skill(), "reconcile once", "empty or unattended", "show coverage gaps first")


@pytest.mark.contract(f"{CAP}#independent-coverage")
def test_fresh_coverage_and_decision_outcomes_are_independent() -> None:
    protocol = _reference("run-protocol")
    assert_rule(protocol, "already dirty content", "recheck", "withhold", "gaps")
    assert_rule(protocol, "presentation version", "revised locations", "content fingerprints")
    assert_rule(protocol, "presentation versions", "revalidation", "preserve decisions")
    assert_rule(protocol, "dirty content with intake", "unmet completion check", "never restore")
    assert_rule(protocol, "`decided`", "none needed (zero pending)")
    assert_rule(_skill(), "complete only", "all applicable checks covered", "current evidence", "no pending")
    assert "no further sweep is needed" not in _skill().lower()


@pytest.mark.contract(f"{CAP}#area-checklists")
def test_cleanup_keeps_review_questions_reduction_grounds_and_preservation_evidence() -> None:
    cleanup = _reference("cleanup")
    for heading in ("## 1. Review questions", "## 4. Reduction grounds", "## 5. Preservation evidence"):
        assert heading in cleanup, heading


@pytest.mark.contract(f"{CAP}#existing-owner")
def test_a_consolidation_names_its_owner_every_caller_and_the_order_of_writing() -> None:
    cleanup = _reference("cleanup")
    assert_rule(cleanup, "before proposing a consolidation", "outside the selected roots", "state that none was found")
    assert_rule(cleanup, "every caller", "a reason for each that stays")
    assert_rule(cleanup, "git history", "written after its owner")


@pytest.mark.contract(f"{CAP}#area-checklists")
def test_performance_keeps_the_measurement_protocol_and_its_classification() -> None:
    performance = _reference("performance")
    assert_rule(performance, "time the real process from outside")
    assert_rule(performance, "interleaved (old, new")
    assert_rule(performance, "noise floor", "no measurable change")
    assert_rule(performance, "same input in the same session")
    assert_rule(performance, "confirm every profiled share unprofiled")
    assert_rule(performance, "behavior-preserving means")
    assert_rule(performance, "a contract change:")


@pytest.mark.contract(f"{CAP}#native-test-checks")
def test_tests_area_keeps_native_required_checks_and_optional_tooling() -> None:
    tests = _reference("tests")
    assert_rule(tests, "affected-selection full fallbacks", "required final integrated-result checks")
    assert_rule(
        tests,
        "independently runnable groups",
        "keep the existing required commands synchronous",
        "never fabricate an e2e tier or empty coverage",
    )
    assert_rule(
        tests,
        "keep required native checks synchronous in a worker's assigned worktree",
        "asynchronous launch, wait and cleanup out of worker payloads",
        "devkit, a harness, a spec workflow",
        "optional",
    )


@pytest.mark.contract(f"{CAP}#docs-drift-without-spec")
def test_docs_drift_applies_without_the_docs_or_spec_bundles() -> None:
    drift = _reference("docs-drift")
    general, installed = drift.index("## 2. Checks in every repository"), drift.index("## 3. Checks where the docs")
    assert general < installed
    assert_rule(drift[general:installed], "otherwise check relative links", "by hand")
    section = drift[installed : drift.index("## 4.")]
    assert_rule(section, "`[planned]`", "`status: planned`", "direction", "stale marker")
    assert_rule(section, "rule without a collected test", "neither a mismatch nor a coverage gap")
    assert_rule(section, "capability or invariant document rule by rule")


@pytest.mark.contract(f"{CAP}#cli-surface")
def test_cli_removal_needs_full_usage_evidence_and_a_separate_confirmation() -> None:
    cli = _reference("cli-surface")
    assert_rule(cli, "qualified command path", "never a bare word")
    assert_rule(cli, "for each removal candidate check every class")
    assert_rule(cli, "low", "removal candidate only with every evidence class clean")
    assert_rule(cli, "present a removal", "as a contract change")
    assert_rule(cli, '"no usage data"', "own explicit confirmation")


@pytest.mark.parametrize("area", ["performance", "mcp-surface", "cli-surface"])
def test_list_review_keeps_bulk_access_and_identifies_output_contract_changes(area: str) -> None:
    text = _reference(area)
    assert_rule(text, "keep bulk", "access controls", "ordering", "pagination", "errors")
    assert_rule(text, "changed default, schema or output", "contract change", "even with a fallback")


def test_list_projection_accounts_for_all_requests_and_observable_effects() -> None:
    performance = _reference("performance")
    assert_rule(performance, "projecting fewer fields internally", "every observable effect")
    assert_rule(performance, "requests for the whole task", "n+1")
    assert_rule(performance, "payload bytes separately", "speedups measured")


def test_mcp_filtering_requires_no_per_item_get_to_choose_a_record() -> None:
    mcp = _reference("mcp-surface")
    assert_rule(mcp, "forced get per item", "optional detail by key", "no fragmentation")
    assert_rule(mcp, "fields callers use", "`response_format`", "bulk path")
    assert_rule(mcp, "rate no description or response finding")


@pytest.mark.contract(f"{CAP}#cli-surface")
def test_cli_output_has_its_own_row_even_for_a_high_command() -> None:
    cli = _reference("cli-surface")
    assert_rule(cli, "bytes per run", "fields callers use")
    assert_rule(cli, "stable selector", "detail command or flag")
    assert_rule(cli, "scripts reading the default")
    assert_rule(cli, "any retained command", "rating `output`", "outside the removal funnel")
    assert_rule(cli, "count high commands only", "output has a row")
    # A P1 output issue precedes even a Low command with a P2 removal proposal.
    assert_rule(cli, "`p1` first", "within each priority", "low first", "then by impact")


def test_test_findings_need_a_counterexample_or_evidence_of_cost() -> None:
    tests = _reference("tests")
    assert_rule(tests, "binding the caller reads", "by-name import", "patched module")
    assert_rule(tests, "wrong result it accepts", "when a match is required", "inverted guard")
    assert_rule(tests, "automatic setup", "invocation counts and timings", "enforce isolation")
    assert_rule(tests, "inherited process settings", "leaked state")
    assert_rule(tests, "tier selection", "contract owner", "keep distinct boundary tests")


@pytest.mark.contract(f"{CAP}#drift-recommendations")
def test_general_drift_checks_trace_guidance_and_status_to_behavior() -> None:
    drift = _reference("docs-drift")
    general = drift[drift.index("## 2.") : drift.index("## 3.")]
    assert_rule(general, "public docstrings", "recovery hints", "actual behavior")
    assert_rule(general, "link resolves", "visible label")
    assert_rule(general, "documented status", "producer", "consumer", "intentional aliases")
    assert_rule(general, "current claim and code evidence", "code-only mismatches out")

    advice = drift[drift.index("## 4.") :]
    assert_rule(advice, "decision in force", "scope", "exceptions", "code and tests alone")
    assert_rule(advice, "settles", "cite", "without asking again")
    assert_rule(advice, "stale document", "correct the document")
    assert_rule(advice, "code violates", "recommend a code fix", "tests expect the defect")
    assert_rule(advice, "risk", "independent approvals", "withhold the risky remedy")
    assert_rule(advice, "ask about intent only", "unclear", "intent would have to change")
    assert_rule(advice, "one decision round", "disposition", "apply nothing")
    assert "the user, not code or documentation, decides" not in " ".join(drift.lower().split())
    assert "settled by code or tests" not in " ".join(drift.lower().split())


@pytest.mark.parametrize(("area", "action"), [("docs-compress", "cut"), ("docs-split", "move")])
def test_document_changes_check_constraints_before_the_proposal(area: str, action: str) -> None:
    text = _reference(area)
    assert_rule(text, f"before proposing a {action}", "tests and contract markers", "inspect each match")
    assert_rule(text, "affected check", "preserve the constraint", "raise the conflict", "no test edit")
    assert_rule(text, "record the gap", "withhold any preservation claim")


def test_document_cuts_keep_unique_information_and_navigation() -> None:
    compress = _reference("docs-compress")
    assert_rule(compress, "transition prose", "live compatibility promise", "unique fact")
    assert_rule(compress, "pointer-only sections", "navigation value")
    split = _reference("docs-split")
    assert_rule(split, "leave stubs")
    assert_rule(split, "no stronger keep signal", "keep the document together")


@pytest.mark.contract(f"{CAP}#compact-and-self-contained")
def test_every_file_is_within_the_size_limit_and_cites_no_repository_document() -> None:
    for path in _files():
        data = path.read_bytes()
        assert len(data) <= MAX_BYTES, path
        assert not DOC_ID.search(data.decode()), path
