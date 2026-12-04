---
id: PROP-review-verified-rules
title: Review-verified rule status
summary: Give capability rules verified by review or judgment instead of tests an explicit review status, so unverified means only a missing test.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-04
target_area: documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - documents/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-review-verified-rules] Review-verified rule status

## 1. Background & Hypothesis

Rule status is computed (`CAP-DOCS-contract-evidence`): `planned` or `partial` by an in-text marker, else
`implemented` with a counted contract test, else `unverified`. After the evidence backfill, 176 of 716 rules are
`unverified`, and about 150 of them are not missing tests:

- About 93 state agent guidance carried by bundle assets (playbook, skill and instruction MUST lines, for example
  in `CAP-DLV-performance-pass`, `CAP-DLV-review-refactor`, `CAP-DLV-test-management`, `CAP-DLV-deep-research`).
  A keyword assertion on the asset would count but verify no meaning and break on every rewording.
- About 56 are judgment or SHOULD rules whose capability docs already say review or behavioral exercise verifies
  them (for example `CAP-DOCS-documentation-ownership`, `CAP-HARN-command-design`, `CAP-DLV-idea-discovery`).
- The 27 `CAP-VIEW-repository-viewer` rules verified by frontend tests are handled by
  `PROP-frontend-contract-evidence`.

Because both kinds share `unverified`, the count does not say which rules lack a test that should exist.

Hypothesis: a short in-text marker, read like `partial`, gives such rules a computed `review` status, so
`unverified` means only a missing test and its count becomes actionable.

## 2. Technical Spike Questions
<!-- Define key uncertainties and technical questions to answer -->
- **Q1**: Marker name and grammar (for example `[review]`, or one carrying its reason kind such as guidance or
  judgment), and whether a reason is required.
- **Q2**: Conflicts: a `review`-marked rule that also has a counted test, and a `review` marker beside `planned` or
  `partial`; notice, error or precedence?
- **Q3**: Should some judgment rules leave the numbered rules for prose instead of being marked?
- **Q4**: How do `devkit docs evidence`, `docs show`, reconcile and hygiene report and treat `review`?

## 3. Proposed Design & Impact
<!-- Describe expected architectural design, CLI commands, and structural impact -->

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr review-verified-rules "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept review-verified-rules --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff review-verified-rules.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-review-verified-rules --discard deletes the Planning branch unmerged.
-->
