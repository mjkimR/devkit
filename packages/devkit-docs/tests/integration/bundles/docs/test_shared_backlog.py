"""The shared Host procedure and the two anchor templates installed without SDD."""

from __future__ import annotations

import re

from devkit_core.core.frontmatter import parse
from distsupport.guidance import assert_rule
from docs_support.bundle_text import raw


def test_neutral_capture_and_minimal_adaptive_workspace_are_distinct() -> None:
    queued = raw("templates/queued-proposal.md")
    fields = parse(queued).data
    assert fields is not None
    assert set(fields) == {"id", "title", "summary", "created_at", "status", "approach"}
    assert fields["status"] == "queued" and fields["approach"] == "unassigned"
    assert fields["id"] == "PROP-<slug>"
    assert "\n## Request\n" in queued and "\n## Rationale\n" in queued

    spec = raw("templates/adaptive-spec.md")
    assert parse(spec).data == {
        "id": "SPEC-<slug>",
        "title": "<Goal>",
        "approach": "adaptive-dev",
        "status": "active",
    }
    assert spec.rstrip().endswith("\n---")


def test_report_and_publication_use_separate_sources() -> None:
    guide = raw("instructions/shared-backlog.md")
    report, publication = guide.split("## Publish each change")
    assert_rule(report, "docs list proposal spec --all-namespaces -n 0", "--history", "feedback")
    assert_rule(report, "filter after joining", "direct proposal members", "historical placement")
    assert_rule(report, "reciprocal return links", "attempts separately")
    assert_rule(report, "direct `depends_on`", "verification file", "keep the edges")
    assert_rule(publication, "shared upstream base", "isolated candidate")
    assert_rule(publication, "expected old tip", "serialized queue", "provisional")
    assert_rule(publication, "lost acknowledgment", "surviving candidate commit", "published history")
    assert_rule(publication, "published evidence", "original proposal ID", "source revision", "unchanged task")
    assert_rule(publication, "competing transition", "current owner or terminal state")
    assert_rule(publication, "preserve both", "recovery gap")
    assert_rule(publication, "projected graph", "retain the last valid owner")


def test_transfer_preserves_live_targets_and_distinguishes_verified_delivery() -> None:
    guide = raw("instructions/shared-backlog.md")
    assert_rule(guide, "queued-proposal.md", "Request and Rationale")
    assert_rule(guide, "adaptive-spec.md", "depends_on", "namespace")
    assert_rule(guide, "pickup.yaml", "beside the anchor")
    assert_rule(guide, "remove the proposal", "`proposals` list", "same commit", "spec and `pickup.yaml`")
    assert_rule(guide, "pickup source commit", "successor id", "`proposals` list")
    assert "| `priority`, `milestone` |" not in guide
    assert_rule(guide, "relative to source bundle", "proposal.md: spec.md")
    assert_rule(guide, "open feedback exactly once", "compare the sets")
    assert_rule(guide, "live incoming", "resolved outgoing targets", "explicit waiver")
    assert_rule(guide, "returned_to", "returned_from", "remaining scope", "still-valid milestone placement")
    assert_rule(guide, "`outcome`", "`verification`", "relative to the dated bundle", "keep dependents blocked")
    assert_rule(guide, "empty membership prove no delivery", "reset both to pending")


def test_a_published_change_carries_an_identifier_that_a_retry_searches() -> None:
    publication = raw("instructions/shared-backlog.md").split("## Publish each change")[1]
    assert_rule(publication, "one fresh ID", "`Request-Change: <id>`", "when you squash it")
    assert_rule(publication, "never compare commit hashes alone")
    assert_rule(publication, "reuse that exact published result once", "even if later changes followed")
    assert_rule(publication, "rebuild only if you know the ID", "complete history", "still allowed")
    assert_rule(publication, "candidate or its trailer is gone", "never rebuild", "`pickup.yaml` or `returned_to`")
    assert_rule(publication, "neither reuse nor rebuild", "report the published state", "stop")
    assert_rule(publication, "no condition on a Planning branch")
    assert_rule(publication, "new feedback needs none")


def test_who_may_act_on_a_request() -> None:
    guide = raw("instructions/shared-backlog.md")
    acting = guide.split("## Who may act")[1].split("## Publish each change")[0]
    assert_rule(acting, "take a queued request before you work on it")
    assert_rule(acting, "several sessions of the owning task")
    assert_rule(acting, "paused", "publish its resume before", "land its work or complete it")
    assert_rule(acting, "another task's session", "show the current owner", "one confirmation")
    assert_rule(acting, "check the draft itself", "branch reserves nothing")
    assert_rule(acting, "compare the affected files", "reread and reconsider", "matching your own output")
    assert_rule(guide, "recorded draft status", "branch-only work", "eligibility or ranking")
    assert_rule(acting, "a draft never returns to the queue")
    assert_rule(acting, "existing path", "confirm authority and recheck its tip")
    assert_rule(guide, "attempt is still open", "keep the work unlanded", "a merge without conflicts")


def test_repairs_and_ends_of_an_attempt() -> None:
    guide = raw("instructions/shared-backlog.md")
    assert_rule(guide, "only read and report it", "only after the user's approval")
    assert_rule(guide, "keep an ended attempt ended", "links, identities and markers")
    assert_rule(guide, "leaves open whether an attempt ended", "let the user decide", "stays ended")
    assert_rule(guide, "never reopen a returned or completed attempt", "new work that links it")
    assert_rule(guide, "stops only by pause, completion, return or drop", "publish no successor")
    assert_rule(guide, "of an untaken request record decision")
    assert_rule(guide, "checkpoint if one survives")
    assert_rule(guide, "request text in the pickup evidence unchanged", "change of scope")
    assert_rule(guide, "arrives after the record is gone")
    assert_rule(guide, "also in a plain edit", "malformed reference is no removal")
    assert_rule(guide, "live feedback and an approved repair")


def test_the_instruction_cites_no_document_of_a_project() -> None:
    assert not re.search(r"`(?:INV|CAP|ADR|DESIGN)-[a-zA-Z]", raw("instructions/shared-backlog.md"))
