---
id: ADR-computed-rule-status
title: Computed rule status in the evidence feature
summary: Rule status is computed on every call by the evidence feature from the rule record's marker and one contract-marker collection, with precedence planned, partial, implemented, unverified, no cache, and the per-area report served by devkit docs evidence.
proposal: SPEC-rule-status-lookup
status: accepted
created_at: 2026-12-03
---

# [ADR-computed-rule-status] Computed rule status in the evidence feature

Superseded in part by `ADR-bare-planned-markers`: clause 4, the `work` field of the per-area report.

Superseded in part by `ADR-opt-in-contract-links`: Decision Outcome clause 1, the status values and their order, and the
status tokens and counts of clause 4. Its owner, cache, per-area report and document-status clauses remain in force.

Superseded in part by `ADR-review-rule-status`: Decision Outcome clause 1, the four status values and their order, and the four status counts of clause 4. Its owner, cache, per-area report and document-status clauses remain in force.

## 1. Context & Problem Statement

The user decided that a capability rule's status is computed, never hand-written: `implemented` when the rule has at
least one existing, collected `contract` marker test, `unverified` when it has none, `planned` when the rule carries
the in-text planned marker and `partial` when it carries the partial marker; no test result is fetched or stored and
no verification commit is kept (`SPEC-rule-status-lookup` directions 3 and 4). `CAP-DOCS-contract-evidence` already
collects the marker tests with one `pytest --collect-only --contract-index` run (`ADR-collected-rule-evidence`) and
excludes skipped and unconditionally expected-to-fail tests from the count; `ADR-rule-markers` of
`SPEC-planned-rule-markers` adds `marker` and `work` to the document index's rule record. This decision fixes which
feature computes status, how the four values combine, whether the collection is cached and where the per-area report
lives.

## 2. Decision Drivers

- One implementation of "which tests count" (`ADR-collected-rule-evidence`), never a second scan.
- No stored state: no status field, no report file, no result cache (Non-Goals).
- Feature edges stay acyclic: `devkit_docs.features.evidence` already depends on `devkit_docs.features.documents`;
  the document feature must not depend back.
- `devkit docs resolve` stays a fast, collection-free lookup.
- Light, trust-based checks: status is data, never a failure.

## 3. Considered Options

Owner:

| Option | Edges | Reuse | Cost |
| --- | --- | --- | --- |
| A. `devkit_docs.features.evidence` | None new (`documents`, `devkit_dist.features.project` exist) | Calls `CollectEvidenceUseCase` and the rule records it already reads | Feature grows by one service and one use case |
| B. A new `status` feature depending on `evidence` and `documents` | One new edge | Same | A feature whose only input is another feature's index |
| C. `devkit_docs.features.documents` (inside `resolve`) | `documents` → `evidence`: a cycle | Same | Every `resolve` pays a 2-9 s collection |

Collection:

| Option | `docs show` latency | State |
| --- | --- | --- |
| A. One collection per command call, shared by every ID of the call | One collection (9.3 s wall at the Planning head, `docs/materials/2026-12/20261204-rule-status-lookup/planning-evidence.md`) | None |
| B. A cache keyed by a hash of the test tree and configuration | Fast on a hit | A stored file, invalidation rules, a second source of truth that `CAP-DOCS-contract-evidence` excludes |

Per-area report: (a) extend `devkit docs evidence`, which already selects by `--area`, prints JSON and anchors the
report to `head`; (b) a separate `devkit docs status` command with the same selection, paging and collection.

## 4. Decision Outcome

Chosen: owner A, collection A, report (a).

1. **Status values**: a rule's computed status is one of `planned`, `partial`, `implemented`, `unverified`, decided
   in that order: `planned` when the rule record's `marker` is `planned` (a lookalike marker included, as
   `ADR-rule-markers` rule 4 reads it); otherwise `partial` when `marker` is `partial`; otherwise `implemented` when
   at least one collected test of the rule counts (`CAP-DOCS-contract-evidence#counted-tests`); otherwise `unverified`.
   The counts stay beside the status, so a `planned` or `partial` rule with tests, and a `partial` rule without
   any, remain visible.
2. **Owner**: `devkit_docs.features.evidence` computes status in a pure service over a rule record and its
   collected tests, and exposes it through its use cases; no other feature computes it. Status needs no new
   `feature_dependencies` edge (the rule-level entrypoints of `ADR-rule-show` add one, evidence → governance).
3. **No cache**: every command call runs exactly one collection through `CollectEvidenceUseCase`, whatever the
   number of IDs, and keeps nothing after it exits.
4. **Per-area report**: `devkit docs evidence` reports each rule's `status`, `marker` and `work`, in text as
   `status=<status> marker=planned|partial|- work=<ID|->` appended to `[RULE_EVIDENCE: ...]` and in JSON as the
   keys `status`, `marker` and `work`, and counts the whole selection per status (`implemented=`, `unverified=`,
   `planned=`, `partial=` after `uncovered=` in `[EVIDENCE_SUMMARY: ...]`; a `statuses` object in the JSON summary).
   `devkit docs evidence --area <text> --limit 0 --format json` is the per-area status report: it reads the working
   tree, uncommitted edits included, and carries the workspace's HEAD commit as `head`. `covered`, `uncovered` and
   `--uncovered` keep their meaning (at least one counted test, or none), independent of status: a planned rule
   without tests is both `planned` and uncovered. Exit stays `0` whatever the statuses.
5. **Document status unchanged**: the capability's frontmatter `status` keeps its lifecycle meaning; `resolve`
   keeps printing it as `document_status` and prints no rule status (`ADR-rule-references` decision 5).

## 5. Consequences

- Good: one counting rule, no stored state, no new edge for status, and the report reuses the existing selection, paging and
  JSON envelope.
- Good: a planned rule with an `xfail` test written ahead of Development stays `planned`, not `implemented`.
- Bad: each `docs show` or `docs evidence` call costs one full collection (about 9 s on this repository); an agent
  batching several rules passes them in one call.
- Neutral: `head` names the commit the working tree is on, not a guarantee that the report describes it exactly.
- Bad: the `[RULE_EVIDENCE: ...]` and `[EVIDENCE_SUMMARY: ...]` lines and the JSON gain keys (additive).
- Neutral: until `SPEC-planned-rule-markers` lands no rule has a marker, so every status is `implemented` or
  `unverified`; this proposal's Development integrates after it.

## 6. Confirmation

Unit tests of the status service for each precedence case (planned with and without counted tests, partial with and
without, a lookalike planned marker, only excluded tests); integration tests of `devkit docs evidence` text and JSON
showing `status`, `marker`, `work` and the per-status counts with a fake collection; an e2e run confirming one
collection per call.
