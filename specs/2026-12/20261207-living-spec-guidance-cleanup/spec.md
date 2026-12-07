---
id: SPEC-living-spec-guidance-cleanup
title: Reconcile Living Spec status guidance, seed files, and glossary
summary: Reconcile cross-cutting Living Spec Doc-first design and contract guidance across harness, adaptive-dev, docs READMEs, glossary, development docs, and seed files, and verify reciprocal ADR supersession links.
status: in-progress
created: 2026-12-07
depends_on:
  - SPEC-living-spec-status-unification
  - SPEC-external-evidence-source-scoping
  - SPEC-decouple-planned-rule-markers
decomposed_from: PROP-living-spec-status-simplification
related_capabilities:
  - CAP-HARN-agent-guidance
  - CAP-DLV-adaptive-development
related_usecases:
  - UC-advance-an-idea
  - UC-keep-the-living-spec-consistent
workflow: sdd-spec-feature
---

# [SPEC-living-spec-guidance-cleanup] Reconcile Living Spec status guidance, seed files, and glossary

## 1. Problem Statement & Motivation

- **Preserved Materials**: `docs/materials/2026-12/20261207-living-spec-guidance-cleanup` (`MAT-stale-wording-baseline`)
- **Target Docs Blueprint**: `PROP-living-spec-guidance-cleanup-target` (Living Spec targets for the plan and
  `reconcile.md`)

The milestone `MS-living-spec-status-simplification` moves the Living Spec to Doc-first design and contract documents:
`docs/` holds current behavior plus planned direction (`status: planned` documents and bare `[planned]` capability
rules), and `active` non-`CAP` bodies stay current state. Its five sibling specs landed the status vocabulary, the
bare markers, opt-in evidence, source scoping and the active-work overlay. Three gaps remain that no sibling owns:

1. No guidance tells every role in both approaches how to read planned direction: as intended direction, never as
   live runtime behavior, with a runtime check when liveness matters (`CAP-HARN-agent-guidance` planned rules 10-11).
2. Adaptive development still writes an outliving shared interface into an `active` document "marked agreed", which
   contradicts the current-state body rule, and has no planned lane (`ADR-adaptive-doc-first-direction`,
   `CAP-DLV-adaptive-development` planned rules 44-46).
3. Nothing runs a periodic anti-rot review of planned direction in repositories without the opt-in `maintenance`
   bundle (`CAP-HARN-agent-guidance` planned rules 12-13).

The remaining cross-cutting text (capability prose, use cases, architecture, glossary, references and seeds) is
reconciled with the landed vocabulary, and the ADR supersession links are audited once after all milestone ADRs
landed.

## 2. User Stories

- **US-1**: As an agent planning, reviewing or implementing work under either approach, I want planned direction
  identified as intended and told how to check live behavior, so that I neither treat it as built nor implement it
  unasked.
- **US-2**: As an adaptive-development coordinator, I want to record agreed direction as planned rules or
  `status: planned` documents with the same vocabulary as SDD, so that `active` documents stay current state.
- **US-3**: As a maintainer closing a milestone, I want a non-blocking anti-rot review of planned direction, so that
  stale direction surfaces as feedback without gating the close.

Use cases changed: `UC-advance-an-idea` (steps 5b5, 6c) and `UC-keep-the-living-spec-consistent` (goal, periodic
anti-rot extension).

## 3. Non-Goals

1. **Scope Excluded**: Re-introducing blocking coverage or drift gates into `devkit-docs`, `devkit-spec`,
   `devkit-adaptive`, `hygiene` or `drift-reconciliation`; `devkit-docs` gains no check.
2. **Scope Excluded**: Changing `hygiene` code or the `drift-reconciliation` playbook; milestone completion guidance
   only calls them.
3. **Scope Excluded**: The `--scope` flag of `spec-delegate` `references/worker.md` (obsoleted by
   `SPEC-decouple-planned-rule-markers`).
4. **Scope Excluded**: Closing, editing or changing the status of any milestone (`docs/roadmap/` stays a Backlog-only
   user decision).
5. **Scope Excluded**: Deleting an ADR, changing an ADR's decision, or rewriting historical `specs/` and
   `docs/proposals/` records.
6. **Scope Excluded**: Rewording ordinary uses of "implemented", "unverified" or "current state" that are not
   Living Spec rule statuses (verification results, role-contract host statuses).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Planned direction reading and runtime check in both constitutions

- **Given** the `spec` bundle constitution and the `adaptive-dev` bundle constitution
- **When** an agent loads either through `uv run devkit get-context <bundle>`
- **Then** each states that a `[planned]` capability rule and a `status: planned` document are intended direction,
  never live runtime behavior, the spec constitution adds that an `active` non-`CAP` body is current state, and both
  say a decision depending on whether behavior is live checks the code, the document's entrypoints or
  `devkit docs show`; the bundle guidance tests asserting these tokens exit `0`.

### [AC-02] Role assets point at the constitution instead of restating it

- **Given** `spec-plan`, the `challenger` role and the `code-reviewer` role
- **When** their bundle text is read
- **Then** each names the constitution's Living Spec and Scope section for reading planned direction, restates no
  planned-reading rule of its own, and the bundle guidance test asserting each pointer exits `0`.

### [AC-03] Milestone anti-rot review is non-blocking guidance

- **Given** the `spec` skill reference `references/milestone-completion.md`
- **When** an agent prepares a milestone completion candidate
- **Then** the reference has it run `devkit rules check -p hygiene` and review the `SPEC_PLANNED_INVENTORY` notice,
  offer the `drift-reconciliation` playbook where `devkit playbook get maintenance/drift-reconciliation` finds it and
  run it once the user confirms,
  report stale planned direction or drift as feedback or follow-up work, and states that such a finding alone keeps
  no milestone open; the milestone guidance test exits `0`.

### [AC-04] Adaptive Doc-first lane replaces the agreed-interface mark

- **Given** the `adaptive-dev` bundle `references/documents.md` and `roles/documenter.md`
- **When** a coordinator records an outliving shared interface or agreed direction, or a documenter compares a
  returned document
- **Then** an outliving interface is recorded as a planned capability rule or in a `status: planned` document, a
  planned rule or document is no defect while an unmarked statement of unimplemented behavior in an `active`
  document is one, integration removes the marker or sets the document `active`, and dropped direction is removed or
  retired; `rg -n "marked agreed" packages/devkit-adaptive/src` reports 0 matches and `uv run pytest
  packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py` exits `0`.

### [AC-05] Planned rules land and the Living Spec prose matches

- **Given** `CAP-HARN-agent-guidance` rules 10-13 and `CAP-DLV-adaptive-development` rules 44-46 marked with the
  malformed legacy `[planned: <ID>]` marker
- **When** the unit lands them
- **Then** rules 10-13 and the planned direction rules carry no marker, the interface rule keeps the ID
  `CAP-DLV-adaptive-development#interface-identity` with the replacement text and no `Replaces` sentence, the
  blueprint's non-rule edits hold (`CAP-HARN-agent-guidance` §4.2 item 2 and the `living-spec-writing` row,
  `CAP-DLV-adaptive-development` summary and product notes, `UC-advance-an-idea` 5b5 and 6c,
  `UC-keep-the-living-spec-consistent` goal and anti-rot extension, `ARCH-05-2-components` layer split and evidence
  status vocabulary), `rg -n '\[planned: (PROP|SPEC)-living-spec-guidance-cleanup\]' docs/` reports 0 matches and
  `uv run devkit rules check --ci` reports `errors=0`.

### [AC-06] Stale-wording rescan leaves only legitimate uses

- **Given** the `MAT-stale-wording-baseline` patterns (`[planned: `, `[review]`, `RULE_REVIEW_TESTED`,
  `implemented`/`unverified` as rule statuses, mandatory coverage, "current contract")
- **When** the rescan runs over the owned surfaces at the unit's head
- **Then** each remaining hit is a legitimate use recorded in `plan.md` (legacy-marker migration guidance, the
  malformed-marker test fixture, verification-result wording); every docs bundle seed `ARCH-*.md` carries
  `status: planned`; and the glossary has a **Doc-first authoring** entry.

### [AC-07] ADR supersession audit

- **Given** all ADRs under `docs/decisions/` after the milestone's ADRs landed
- **When** `uv run devkit rules check docs/decisions/` runs
- **Then** it reports `errors=0`, `ADR-planned-direction-placement` carries the "Superseded in part by
  `ADR-adaptive-doc-first-direction`" pointer, and `ADR-adaptive-doc-first-direction` cites the adaptive rules by
  their rule IDs instead of the pre-landing numbers.

## 5. Assumptions

Planning assumptions A1-A4, checked against the base `9f4bce3ea`:

- **A1** holds: Living Spec kinds use `planned | active | retired`; the seven docs bundle `ARCH-*.md` seeds and the
  seed `architecture/README.md` comment already carry the landed vocabulary, so the seed item is a no-op.
- **A2** holds: bare `[planned]` is the only valid marker, `CAP-DLV-delivery-workflows` holds **Planned direction is
  implemented only when scoped**, and `hygiene` reports `SPEC_PLANNED_INVENTORY`. Its clause about moving rules into
  `target-docs.md` drafts governed Planning turns only; Development lands the rules directly, which removes the
  legacy markers.
- **A3** holds: the `devkit-docs` README and glossary describe scoped sources; `guides/INSTALL_GUIDE.md` names no
  worktree setup.
- **A4** holds: the glossary **Rule status** and **Contract marker** entries use `linked`/`unlinked` and name no
  `review` status.
- **Inference**: the replacement interface rule takes the place of rule 16 so its ID and position stay; the two
  following adaptive rules renumber, so `ADR-adaptive-doc-first-direction` cites them by rule ID (a reference
  repair, no decision change).
- **Inference (review-01)**: rule 12 offers `drift-reconciliation` and runs it on the user's confirmation, because
  the playbook runs only when invoked or confirmed and `CAP-HARN-agent-guidance` rule 7 runs playbooks on
  confirmation; the review stays non-blocking either way, so the rule's intent is unchanged.
- **User decision q1** (carried): adaptive development folds the agreed shared-interface note into planned markers
  (`ADR-adaptive-doc-first-direction` option C).
