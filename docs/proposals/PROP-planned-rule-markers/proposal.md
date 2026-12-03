---
id: PROP-planned-rule-markers
title: In-text planned and partial rule markers with relaxed living-spec guidance
summary: Adds visible planned and partial markers on capability rule titles with a non-blocking hygiene notice, and relaxes current-state-only guidance so accepted direction is written in the real contract.
status: draft                         # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [SPEC-capability-rule-ids]
boundaries:
  owns:
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - docs/capabilities/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/tests/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-planned-rule-markers] In-text planned and partial rule markers with relaxed living-spec guidance

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Because capability documents must describe current behavior only, accepted direction lives in `target-docs.md`
prose outside the contract. Some CAP documents already carry ad-hoc planned or follow-up wording against the current
rule (for example `CAP-COLL-shared-artifacts` and `CAP-HARN-agent-guidance`), which shows the need without a convention
for it.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q4**: Exact syntax of the planned marker (`[planned: PROP-…|SPEC-…]`) and the `partial` marker on a rule title, and how `RULE-*` checks parse them without false matches in examples.

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

5. Planned direction is written directly in CAP bodies with a visible in-text marker on the rule title, for example
   `[planned: PROP-…|SPEC-…]`, so a raw file read cannot mistake it for current behavior. By convention the base
   branch carries only direction from an accepted proposal or an open spec; a proposal under review writes it in its
   own worktree. A planned rule with no work reference, or one referencing a terminal work item, yields a hygiene
   notice (for example `PLANNED_WITHOUT_WORK`) and never blocks.
6. Agent guidance: a planned rule is a constraint to design toward and stay compatible with, not work to do unless
   the current task is the referenced PROP or SPEC.
9. The "current behavior only" constraint in `living-spec-writing` and the constitution §2 wording are relaxed
   accordingly, and `target-docs.md` shrinks to what the CAP bodies cannot carry.

Scope:

- Define the planned and partial marker syntax and parsing that ignores examples.
- Add a non-blocking `PLANNED_WITHOUT_WORK` notice for a planned rule with no work reference or a terminal one.
- Relax `living-spec-writing` and the constitution §2 wording (spec bundle `AGENTS.md.jinja`).
- Guidance: planned rules are compatibility constraints, implemented only when the current task is the referenced PROP
  or SPEC.
- Shrink `target-docs.md` scaffolding and guidance to what CAP bodies cannot carry.
- Replace ad-hoc planned or follow-up wording (for example in `CAP-COLL-shared-artifacts` and `CAP-HARN-agent-guidance`)
  with markers.

Sequencing: Depends on `SPEC-capability-rule-ids`. Must precede `PROP-rule-status-lookup`.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Computing rule status from markers or tests (`PROP-rule-status-lookup`).

Transition cost is not a constraint (user).

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept planned-rule-markers --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff planned-rule-markers`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.
