"""The guidance preserves typed extension evidence and independent sync-output admission."""

from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw


def test_worker_three_tiers_and_final_record() -> None:
    worker = raw("subagents/development-worker.md")
    for tokens in [
        ("tier a", "initial payload", "literal", "directory prefixes", "globs"),
        ("tier b", "exact adjacent file", "existing task and ac", "first source commit", "scope extension:"),
        ("sole final", "emergency", "--scope-extensions-file", '"development scope extensions"', "`worker-records.md`"),
        ("adjacent means", "documented feature", "test mirror"),
        ("existing living spec", "affected contract id"),
        ("tier c", "host projections", "architecture/dependency", "ci/release", "outside the repository"),
        ("explicit payload denies", "prevail"),
        ("tests", "never weakened"),
        ("sync output", "independent path class"),
        ("no tier changes", "permissions", "inspect remains optional"),
    ]:
        assert_rule(worker, *tokens)
    assert "cloud" not in worker.lower() and "hub invocation" not in worker.lower()
    records = raw("skills/spec/references/worker-records.md")
    assert_rule(
        records,
        "development scope extensions",
        "--scope-extensions-file",
        "{path, task, reason, requirements}",
        "positive checklist scanner task ordinal",
        "without parentheses",
        "first source change",
    )


def test_review_and_host_check_annotation_before_record_and_final_agreement() -> None:
    assert_rule(
        raw("skills/spec-review/SKILL.md"),
        "`_boundary:`",
        "initial payload",
        "writes outside",
        "(references/scope-extension.md)",
    )
    review = raw("skills/spec-review/references/scope-extension.md")
    assert_rule(review, "scope extension:", "task", "ac", "before", "record exists")
    assert_rule(review, "p2", "p1", "explicit payload denies", "test weakening")
    assert_rule(review, "initial payload", "task diff", "omitted annotation", "material finding")
    assert_rule(review, "final host/inspect", "changed", "review")
    assert_rule(raw("roles/code-reviewer.md"), "follow the steps", "spec-review/skill.md", "diff_scope")
    host = raw("skills/spec-delegate/references/worker.md")
    assert_rule(host, "prior-turn records", "retained", "highest worker sequence", "historical records alone")
    assert_rule(host, "checks.scope_extensions", "structural", "semantic adjacency", "custom protected", "yourself")
    assert_rule(host, "scope override", "verify", "admitted extensions", "complete scope")
    assert "cloud" not in host.lower() and "hub invocation" not in host.lower()
    assert "cloud" not in review.lower()
    assert_rule(host, "--scope", "--scope-file", "replace", "never union")
    assert_rule(host, "each `(sync output)` entry", "scope pass", "no evidence")
    assert_rule(host, "sync_start", "PASS exit=0")
    assert_rule(host, "seeded", "files", "receipt")


def test_derived_reference_documents_qualify_without_agent_instructions() -> None:
    worker = raw("subagents/development-worker.md")
    assert_rule(worker, "derived reference document", "quick reference", "user guide", "readme of a package or tool")
    assert_rule(worker, "restate a public name", "symbol, command or contract id", "add no file or section")
    assert_rule(worker, "agent instruction files", "`agents.md`", "`claude.md`", "never qualify")
    assert_rule(worker, "derived reference document", "release", "never qualify")
    review = raw("skills/spec-review/references/scope-extension.md")
    assert_rule(
        review,
        "necessity and adjacency",
        "derived reference",
        "write boundaries",
        "`.devkit/managed/development/subagents/development-worker.md`",
        "out-of-goal",
    )
    host = raw("skills/spec-delegate/references/worker.md")
    assert_rule(host, "adjacency", "`development-worker` contract's write boundaries", "derived reference")
    for restated in (review, host):
        assert "restates a public name" not in restated.lower() and "restating passages" not in restated.lower()
        assert "quick reference" not in restated.lower()
