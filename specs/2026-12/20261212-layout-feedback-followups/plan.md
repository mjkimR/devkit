---
id: PLAN-layout-feedback-followups
spec: SPEC-layout-feedback-followups
---

# Technical Plan: `SPEC-layout-feedback-followups` Layout feedback follow-ups

## 1. Constitution & Invariant Review

- `ADR-proposal-acceptance` fixes that a path Development will create is declared by its nearest
  existing parent directory, with no new frontmatter key or entry marker. Accepting a missing top-level `owns` entry
  when the proposal text names it would change that decision and need a superseding ADR plus proposal-body parsing.
  The selected option documents what the existing form means when the nearest existing parent is the repository
  root (no entry can own it): the new directory is named only in the proposal text, a move-only directory is covered
  by its owned source directory, and Development writes the new path in `_Boundary:`. This is the same shape the
  guide already gives for a path a `depends_on` prerequisite creates; no decision changes, so no ADR.
- `docs/architecture/`: the change touches no structural mechanism (a docstring, one remediation string and
  documentation); no package, feature, layer or feature edge is added (`ARCH-05-2-components`).
- `ARCH-08-1-agent-output`: the violation message is unchanged; only its remediation line gains the top-level case.

## 2. Architecture Overview & Impact

| Area | Change | AC |
| --- | --- | --- |
| `devkit_spec.base.errors.ProposalInPlanningError` | Docstring lists `new --with-target-docs` on an existing bundle | AC-01 |
| `devkit_spec.features.governance.usecases.proposal_boundaries.REMEDIATION` | Adds the new top-level directory case | AC-02 |
| `RULE-proposal-boundaries` rule tests | Assert the remediation of a missing top-level entry | AC-02 |
| Rule guide (§1, §3), `CAP-GOV-spec-rules` §3.12, `CAP-DLV-proposal-planning` `target_area` row | State the convention | AC-03 |
| Source feedback records | `status: resolved` with a Disposition | AC-04 |

Design, domain and operations: unaffected. No DESIGN document owns proposal boundary declaration (the owners are the
rule guide and the two capabilities above); the change adds no persisted format, identity or ordering; no OPS
runbook covers Planning boundary checks.

Sync output: editing the rule guide and its tests regenerates the ignored managed copies under
`.devkit/managed/spec/rules/proposal_boundaries/`; the only tracked path `devkit sync` writes is
`.devkit/installation.json` (their checksums).

## 3. Verification & Test Plan

- AC-01: review of the docstring diff; `just lint-check`, pyright.
- AC-02: `uv run --frozen pytest packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/tests -q`
  (a new test asserting the warning count, message and remediation of a missing `libs/` entry), then
  `devkit rules test RULE-proposal-boundaries` after `devkit sync`.
- AC-03: `devkit rules explain RULE-proposal-boundaries` prints the convention; `devkit rules check`.
- AC-04: `devkit rules check` on the feedback records.
- Whole change: lint, pyright, `devkit rules check`, `devkit sync --check`, `devkit generated check`,
  `just test-affected` (its `mode=full` fallback not suppressed).
