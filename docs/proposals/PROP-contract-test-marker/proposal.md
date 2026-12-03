---
id: PROP-contract-test-marker
title: contract pytest marker with collection-time validation and coverage report
summary: Adds a contract pytest marker that every package suite validates at collection against rule IDs, and a coverage report built from the same collected markers, so test evidence links to single rules.
status: draft                         # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [PROP-capability-rule-ids]
boundaries:
  owns:
    - pyproject.toml
    - packages/devkit-advisory/pyproject.toml
    - packages/devkit-cli/pyproject.toml
    - packages/devkit-core/pyproject.toml
    - packages/devkit-dist/pyproject.toml
    - packages/devkit-docs/pyproject.toml
    - packages/devkit-mcp/pyproject.toml
    - packages/devkit-spec/pyproject.toml
    - packages/devkit-viewer/pyproject.toml
    - packages/devkit/pyproject.toml
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-contract-test-marker] contract pytest marker with collection-time validation and coverage report

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Tests verify capability rules today without saying which rule they verify, so evidence gaps cannot be measured.
Package suites run both from the repository root and from a package directory, and several packages carry their own
pytest `addopts`, so a marker registered in one place may not be validated everywhere.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q2**: Where does the `contract` pytest marker live so every package's suite registers and validates it at collection (root `pyproject.toml`, a shared plugin in `devkit-core` or `devkit-docs`), without adding a forbidden import edge?
- **Q3'**: How do the lookup and the report obtain the collected-marker set (static scan or `pytest --collect-only`) so it matches what collection validates? (Replaces the parent's Q3 on obtaining test results, dropped by the user.) Shared between `PROP-contract-test-marker` and `PROP-rule-status-lookup`; whichever plans first settles it.

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

2. Evidence links live in tests through a pytest marker, for example `@pytest.mark.contract("CAP-X#slug")`,
   validated at collection: an unknown ID fails collection. A coverage report is generated from the markers.

Scope:

- Register a `contract` marker so every package suite validates it at collection (an unknown rule ID fails), including
  runs from a package directory.
- The collected marker index is the sole evidence source, built by the same collection that validates the IDs.
- Generate a coverage report from the markers.
- Choose a plugin home without forbidden import edges: `devkit-dist` stays free of `devkit_agt` and the MCP SDK, and
  `devkit-core` imports no application package.
- Planning decides whether skipped or xfail tests count as evidence.
- The `pyproject.toml` files are owned for their `[tool.pytest]` sections only.

Sequencing: Depends on `PROP-capability-rule-ids`. Precedes `PROP-rule-status-lookup` and the three backfill proposals.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Marking existing tests with rule IDs (the backfill proposals).
- Computing rule status or the rule lookup (`PROP-rule-status-lookup`).

Transition cost is not a constraint (user).

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept contract-test-marker --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff contract-test-marker`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.
