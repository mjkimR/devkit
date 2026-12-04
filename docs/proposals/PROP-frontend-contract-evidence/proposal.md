---
id: PROP-frontend-contract-evidence
title: Contract evidence from frontend tests
summary: Let rule evidence count frontend (Vitest) tests, so capability rules verified only by the viewer's frontend tests stop reporting unverified.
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

# [PROP-frontend-contract-evidence] Contract evidence from frontend tests

## 1. Background & Hypothesis

`devkit docs evidence` counts only collected pytest items carrying the `contract` marker
(`CAP-DOCS-contract-evidence`). All 27 rules of `CAP-VIEW-repository-viewer` report `unverified` although
Vitest tests under `packages/devkit-viewer/frontend/src/` assert them (for example `api/layout.test.ts`,
`features/knowledge/FormalReading.test.ts`, `features/document/supersession.test.ts`). The status therefore
understates coverage for any capability whose verification lives in a non-Python suite.

Hypothesis: a frontend test can name the rules it verifies in a form a deterministic collector reads, and the
evidence index can merge those items with the pytest index, so these rules report `implemented` under the same
trust-based semantics.

## 2. Technical Spike Questions
<!-- Define key uncertainties and technical questions to answer -->
- **Q1**: How does a Vitest test name its rules (a title tag, a helper wrapping `it`/`describe`, a comment
  annotation, or Vitest's own test metadata), and how is an invalid or unresolved ID rejected, mirroring
  `CONTRACT_MARKER_INVALID`?
- **Q2**: How is the frontend index collected: a static scan by devkit (no Node needed), or Vitest's list mode
  run by the project, and is it optional when the frontend toolchain is absent?
- **Q3**: Is the collector generic (any configured non-pytest suite) or limited to the viewer's Vitest suite?

## 3. Proposed Design & Impact
<!-- Describe expected architectural design, CLI commands, and structural impact -->

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr frontend-contract-evidence "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept frontend-contract-evidence --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff frontend-contract-evidence.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-frontend-contract-evidence --discard deletes the Planning branch unmerged.
-->
