---
id: PROP-living-spec-guidance-cleanup-target
title: Target Living Spec Structure for PROP-living-spec-guidance-cleanup
status: draft
proposal: SPEC-living-spec-guidance-cleanup
created_at: 2026-12-07
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope compare reads them to find overlaps with other work.
targets:
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/steering/glossary.md
  - file: docs/README.md
  - file: docs/proposals/README.md
---

# [Blueprint] PROP-living-spec-guidance-cleanup: Target Living Spec Structure for Reconcile Living Spec status guidance, seed files, and glossary

This proposal runs last in the Living Spec status simplification milestone. Its three dependencies land first and rewrite many
of the passages named here. Each item states what must hold after this unit; where a landed dependency already says it,
nothing changes. Development repeats the stale-wording scan of `MAT-stale-wording-baseline` at its own head and fixes
only what remains.

Dependency decisions assumed (cited by proposal ID until they hand off):

- The status decision of `SPEC-living-spec-status-unification`: Living Spec kinds use `planned | active | retired`
  (`draft` folded into `planned`), `active` non-`CAP` bodies stay current-state-only, and `status: planned` documents
  come only from Doc-first authoring outside proposals and specs (the adaptive lane of rule 45 is such authoring).
  It owns the docs bundle seed status comment.
- The planned-marker decision of `SPEC-decouple-planned-rule-markers`: bare `[planned]` and `[partial]` with no work
  ID, a non-blocking planned inventory in `hygiene`, the never-implemented-unasked rule in
  `CAP-DLV-delivery-workflows`, and `ADR-planned-direction-placement` clause 9 left to this proposal.
- The source-scoping decision of `SPEC-external-evidence-source-scoping`: scoped evidence sources with graceful
  degradation and the worktree setup change to `just init`, which that proposal describes in the `devkit-docs`
  README, `docs/development/reference/viewer.md`, `docs/development/ci-cd.md` and the glossary.

The planned rules in section 1 use this branch's `[planned: PROP-living-spec-guidance-cleanup]` syntax. After
`SPEC-decouple-planned-rule-markers` lands, Planning keeps rule changes as drafts in this file: on the first turn after
a refresh brings it, rules 10-13 and 44-46 move here as drafts and both capability files return to the merge base.

## 1. Capabilities (docs/capabilities/)

### `CAP-HARN-agent-guidance`

- Planned rules 10-13 (Planned direction reading, Runtime behavior check, Milestone anti-rot review, Non-blocking
  anti-rot findings).
- §4.2 Constitution item 2 (**Living Spec and Scope**, a non-rule description): change "`docs/` holds the current
  contract" to `docs/` holding current behavior plus planned direction (`status: planned` documents and planned
  capability rules), with `active` non-`CAP` bodies current state.
- §4.3 instruction table, `living-spec-writing` row: replace "unbuilt behavior only as planned rules" with the landed
  Doc-first wording (planned rules and `status: planned` documents).

### `CAP-DLV-adaptive-development`

- Planned rules 44-46. On delivery, rule 44 replaces rule 16 **Interface identity** under that name.
- §4 Product notes and resume: the sentence "A document describing unimplemented behavior is a defect unless it is a
  shared interface marked agreed and awaiting implementation" becomes the rule 45 statement (planned direction allowed,
  unmarked unimplemented behavior in an `active` document a defect).
- §1 Summary and frontmatter `summary`: "current-state project documents" gains planned direction.

## 2. Use cases (docs/usecases/)

- `UC-advance-an-idea` step 5b5: an outliving shared interface is recorded as a planned capability rule or a
  `status: planned` document instead of "marked as agreed" in its current-state document. Step 6c gains the rule 46
  marker removal when a retained result delivers planned direction.
- `UC-keep-the-living-spec-consistent`: its Summary's "accepted direction marked on its rules" becomes planned
  direction in capability rules and `status: planned` documents; add a periodic anti-rot extension at milestone close
  (hygiene planned inventory, `drift-reconciliation` when installed, non-blocking). Wording that
  `SPEC-decouple-planned-rule-markers` already changed stays.

## 3. Architecture (docs/architecture/)

- `ARCH-05-2-components`: one statement of the layer split: `devkit_docs` features stay workflow-neutral (structure,
  status schema, marker parsing, factual lookup and overlays through `devkit.docs.status_overlay`, no import of
  `devkit_spec`), and consumer bundles (`spec`, `adaptive-dev`, `hygiene`, `drift-reconciliation`) absorb drift with
  non-blocking guidance. The `devkit_docs.features.evidence` row names the landed status vocabulary.

## 4. Steering, reference and seed files

- `docs/steering/glossary.md`: **Rule status**, **Contract marker** and any planned or Living Spec entry use the landed
  vocabulary (`linked`/`unlinked`, `planned`, `partial`; no `review`); add **Doc-first** only if no entry already names
  the model.
- `docs/README.md`, `docs/proposals/README.md`, `docs/development/` (the pages siblings do not own), `packages/devkit-docs/README.md` and `guides/INSTALL_GUIDE.md`: remove stale `[review]`,
  `[planned: <ID>]`, `implemented`/`unverified` rule-status and mandatory-coverage wording that remains.
- Docs bundle seed (`bundles/docs/bundle/seed/docs/`): `SPEC-living-spec-status-unification` changes the
  `architecture/README.md` status comment; its records do not name the seven `ARCH-*.md` seeds, which carry
  `status: draft`. Each seed still carrying a status outside the landed vocabulary takes the landed default
  (`planned`) here.

## 5. Decisions (docs/decisions/)

- `ADR-adaptive-doc-first-direction` becomes an ADR at handoff; Development adds its "Superseded in part by" pointer
  to `ADR-planned-direction-placement`.
- Reciprocal supersession: run `devkit rules check docs/decisions/` after the dependencies' ADRs land and repair each
  `RULE-decision-supersession` finding by metadata or pointer text only; no decision changes and no ADR is deleted.

## 6. Bundle assets (not Living Spec; listed for scope)

- Spec bundle: `skills/spec/references/milestone-completion.md` gains the anti-rot step (rules 12-13); `spec-plan`,
  `subagents/challenger.md` and `subagents/code-reviewer.md` point at the constitution's planned-direction reading
  (rules 10-11) instead of restating it.
- Adaptive bundle: `skills/adaptive-dev/references/documents.md` items 6 and 10 and `roles/documenter.md` follow rules
  44-46; `AGENTS.md` adds one line for planned direction reading.
- `packages/devkit/src/devkit_agt/`: no change expected; a guidance fragment found stale by the scan is fixed there.

## 7. Before and after

| Surface | Before | After |
| --- | --- | --- |
| Adaptive unbuilt direction | Defect unless a shared interface marked agreed | Planned rule or `status: planned` document; unmarked is a defect |
| Reading planned direction | Spec constitution only, tied to a work ID | Harness rule for all roles and both approaches, plus runtime check |
| Anti-rot | Optional `drift-reconciliation` only | Milestone close runs hygiene inventory, non-blocking |
| ADR supersession | Checked per ADR edit | Same rule, rerun once after all milestone ADRs land |
