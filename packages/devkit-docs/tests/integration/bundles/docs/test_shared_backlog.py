"""The shared Host procedure and the two anchor templates installed without SDD."""

from __future__ import annotations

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
    assert_rule(publication, "lost acknowledgment", "original proposal ID", "source revision", "unchanged task")
    assert_rule(publication, "competing claim", "report its owner")
    assert_rule(publication, "preserve both", "recovery gap")
    assert_rule(publication, "projected graph", "retain the last valid owner")


def test_transfer_preserves_live_targets_and_distinguishes_verified_delivery() -> None:
    guide = raw("instructions/shared-backlog.md")
    assert_rule(guide, "queued-proposal.md", "Request and Rationale")
    assert_rule(guide, "adaptive-spec.md", "depends_on", "namespace")
    assert_rule(guide, "pickup.yaml", "beside the anchor")
    assert_rule(guide, "relative to source bundle", "proposal.md: spec.md")
    assert_rule(guide, "open feedback exactly once", "compare the sets")
    assert_rule(guide, "live incoming", "resolved outgoing targets", "explicit waiver")
    assert_rule(guide, "returned_to", "returned_from", "remaining scope", "still-valid milestone placement")
    assert_rule(guide, "`outcome`", "`verification`", "relative to the dated bundle", "keep dependents blocked")
    assert_rule(guide, "empty membership prove no delivery", "reset both to pending")
