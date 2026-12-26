---
id: PLAN-proposal-purpose
spec: SPEC-proposal-purpose
---

# Technical Plan: `SPEC-proposal-purpose` Keep each proposal's original purpose clear through delivery

Target Docs Blueprint: `PROP-proposal-purpose-target`.

## 1. Constitution & Invariant Review

None. `ADR-roadmap-and-milestones-ledger` calls milestones loosely managed themes, and the cross-check of AC-05 binds
nothing. No workflow definition, gate or exit check changes (AC-08). No ADR is needed: every choice below can be reversed
by editing guidance.

## 2. Architecture Overview & Impact

All bundle paths are under `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`.

| Component | Change | AC |
| --- | --- | --- |
| `features/proposals/usecases/scaffold.py`, `templates/proposal.md` | The `**Purpose.**` label with its prompt between the H1 and section 1; narrower prompts for sections 1 and 2. Headings stay. | AC-01 |
| `skills/spec/references/proposals-catalog.md` | A `Purpose` section that owns how the paragraph is written, marked, shown at creation, supplied when missing and confirmed at acceptance. The other references link to it. | AC-03, AC-07, AC-08 |
| `skills/spec/references/planning.md` | Missing purpose on the first turn, a purpose change as a question to the user, the comparison before the final work commit | AC-03, AC-04 |
| `skills/spec/references/backlog.md.jinja` | The purpose in a direct acceptance; the milestone goal as a cross-check | AC-05, AC-07 |
| `skills/spec-review-proposal/SKILL.md` | The purpose with its marks in the acceptance request | AC-07 |
| `roles/challenger.md`, `skills/spec/references/lens-fan-out.md` | Item 7 and its `necessity` lens | AC-04, AC-05 |
| `skills/spec-review/SKILL.md`, `skills/spec/references/review-loop.md` | Item 5 of Step 2; the `P2` case and the records that can dispose of it | AC-04 |
| `skills/spec-specify/SKILL.md` | Keep the paragraph at the start of the problem statement | AC-02 |
| `docs/work/proposals/README.md` | The purpose beside the hypothesis and spike questions | AC-01 |

`features/proposals/services/body.py` stays as it is: it already carries text before the first H2 to the start of the
problem statement. No function, class, persisted format or code is added, so there is no reuse decision and no new
format owner.

### Choices

- **A paragraph before section 1, not a `## Purpose` section.** A new H2 matches no row of the carrying table of
  `CAP-DLV-proposal-handoff` and would land in the carried notes.
- **Two copies of the prompts, held together by a test.** Generating one from the other would tie the scaffold to an
  installed bundle for a few lines of text. The test covers the purpose and sections 1 to 3. Section 4 holds lifecycle
  notes, not prompts, and the scaffold fills commands with the slug there.
- **No automatic check for a missing purpose.** Existing drafts have none, and a check could not tell a purpose from
  filler. The `challenger` reports it.
- **One owner for the paragraph's rules.** The planning and backlog references are within 700 bytes of the 12288-byte
  document budget, so the shared part lives once in the proposals reference.

### Formal responsibilities

Section 4 of `PROP-proposal-purpose-target` holds the assessment: domain, design, operations, architecture, use cases
and decisions are unaffected. It is rechecked against the final diff in `reconcile.md`.

## 3. Verification & Test Plan

- AC-01: `test_proposal_scaffold.py` checks the label, its place and equal prompts in the scaffold and the template.
- AC-02: `test_proposal_body.py` checks that the paragraph comes first in the carried problem statement; a guidance test
  covers `spec-specify`.
- AC-03, AC-05, AC-07, AC-08: `test_proposal_purpose_guidance.py` checks the phrases an agent acts on. For AC-08 the
  final diff also shows no change under `bundle/workflows/`.
- AC-04: `test_role_contracts.py`, `test_review_fanout_guidance.py` and `test_review_plan_completeness_guidance.py`.
- AC-06: one replay with a fresh `challenger`, recorded in `materials/challenger-replay.md`. No permanent test.
- Before review: `just lint-check`, `just check devkit-development`, `just test-affected`, `devkit rules check --ci`,
  `devkit sync --check`, `devkit generated check`, `devkit workflow validate` and `git diff --check`.
