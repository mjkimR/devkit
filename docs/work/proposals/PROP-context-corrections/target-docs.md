---
id: PROP-context-corrections-target
title: Target Living Spec Structure for PROP-context-corrections
status: draft
proposal: PROP-context-corrections
created_at: 2026-12-31
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-working-context.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
  - file: docs/system/designs/distribution/DESIGN-working-context/design.md
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/reference/development/reference/distribution.md
---

# [Blueprint] PROP-context-corrections

## 1. Capability drafts

### `CAP-DIST-working-context`

Extend the existing assignment interface. Keep the separate Host and delegate notes. Explain in §§1–2
that a handoff can reach a running delegate and the binding Host can explicitly revise one saved brief.
Keep the existing caller checkpoint rules including `CAP-DIST-working-context#correction`.

1. **Correction target**: IF the observed authorized Host and exact supplied assignment do not match
   the bound Host and a live reader or writer binding, THEN `correct` MUST refuse without exposing
   private content or changing the note.
2. **Correction version**: WHEN a verified Host previews a correction, the command MUST return only
   the matched generation and revision.
3. **Conditional correction**: IF the target disappeared on apply or its version differs, THEN the
   command MUST return `CONTEXT_STALE` (exit 2) without changing the note.
4. **Corrected brief**: WHEN the Host applies a valid correction to the observed version, the command
   MUST replace the assignment's direction, reason, completion and next check together in one revision
   of that generation while preserving private progress and unrelated assignments.
5. **Protected direction**: WHEN refreshing a corrected assignment, the command MUST present the latest
   Host correction as controlling over any saved local action even after subsequent checkpoints or
   replacement within the same role and scope.
6. **Changed replacement brief**: IF a same-role, same-scope replacement of a corrected binding
   supplies a different brief or completion without a matching complete replacement correction,
   THEN the command MUST refuse with `ARGUMENT_INVALID` (exit 2) and leave the binding intact.
7. **Limited transfer**: WHEN replacement changes role or scope, the command MUST exclude the former
   correction along with private progress from the new binding.

Check these rules through `packages/devkit-dist/tests/e2e/cli/test_working_context.py`, CLI integration
cases and the project feature's unit and concurrent store tests. Keep `CAP-DIST-working-context#read-only`
for preview. Existing stale, unsafe store, private data, checkpoint and stop requirements remain.

#### Interface in §4

- `uv run devkit context correct [--preview] [--format text|json]` accepts one strict UTF-8 JSON object.
  Run from the bound checkout. Require the existing common fields `task_context`, `project`, `worktree`,
  `request`, `assignment`, the binding `host`, `authorized: true` and exact child `caller`, `role`, `scope`.
  Verify the observed Host thread and active continuation. This does not attest to message delivery,
  grant a new role or require the live child to have stopped.
- Apply additionally requires `generation`, `revision`, and `correction` containing exactly nonblank
  `instruction` (the complete current scoped brief), `rationale`, `completion` and `next_action` (the
  required check). No extra changes. Preview does not mutate. Both return just the version on success
  (exit 0, `CONTEXT` sentinel or one JSON object). A mismatched binding gives `CONTEXT_UNVERIFIED`,
  bad payload `ARGUMENT_INVALID`, conflicts `CONTEXT_STALE`. Keep existing refusal codes for task and
  storage errors, exit 2. Supply a scoped remedy and no private values.
- For a corrected binding with unchanged role and scope, `bind --replace` preserves the correction
  when the supplied brief and completion match. To supersede it, supply a full, independently verified
  `correction` in the same replacement, with instruction and completion matching those bind fields.
  It becomes the sole effective direction. Reject mismatches. Keep stop, version, fresh generation
  and authorization checks, with no private preview. Uncorrected transfers keep existing behavior.
  With changed access, reissue only permitted current instructions in the new brief.
- For every authorized refresh route, show the effective brief and completion and clearly distinguish
  the Host instruction, reason and required check from tentative private progress. Show no superseded
  action as current, even on a fresh local checkpoint. Keep existing evidence opt-in. No reader writes.
  No effect on selection or binding identity. Preserve valid uncorrected records without user migration.

### `CAP-HARN-agent-guidance`

1. **Affected assignments**: WHEN the user changes direction, guidance MUST direct the Host to notify
   affected delegates or hold potentially affected work at the next boundary it controls while allowing
   independent work to continue.
2. **Changed brief**: WHEN a delegate learns of a changed instruction, guidance MUST direct it to
   reconcile the current brief and effects before its next affected action.
3. **Result reuse**: WHEN relying on a delegated result, guidance MUST direct the Host to check its
   original scope, assumptions and evidence against current instructions regardless of arrival order,
   format or subsequent refresh.
4. **Retained conclusions**: WHEN a premise changes, guidance MUST direct the Host to flag dependent
   conclusions as uncertain before reuse or handoff until verified, preserving independently valid evidence.

Tie §4 to the shared guidance and the no-notes path. Verify reachable instructions in
`packages/devkit-development/tests/integration/bundles/test_working_context.py` and observe the
Host decisions in AC-01, AC-04 and AC-05. Preserve Adaptive choice of method.

## 2. Use case

In `UC-route-development-intent` extend the continuation scenario around step 2r to cover a change
during work, including the no-compaction branch. Show the first useful action after a lost receipt,
a late result, a retained conclusion and the brief-only fallback. Test against AC-01 and AC-04.
No screen changes.

## 3. Architecture and decisions

`ARCH-01-introduction-and-goals` §1, `ARCH-05-1-containers`, `ARCH-05-2-components`,
`ARCH-04-1-ecosystem-boundaries` and `ARCH-07-deployment` retain their split between project operations,
development guidance, external runtime and Adaptive checkpoint. The mechanism search found no ownership
change. Follow `ARCH-08-1-agent-output`, `CAP-CLI-agent-cli-toolkit` and
`CAP-ADV-agent-advisory-protocol`. No decision reversal or lasting exception. No new invariant subject,
shared workflow state or permission model.

## 4. Development and reference

Update the Assignment notes and errors in the distribution reference with examples, field sources,
preview/apply conflict, limits of delivery and recheck before retry. Exercise them against the CLI.
Keep correction guidance in the development bundle's common working-context guide, reachable from
its constitution and SDD and Adaptive delegation references with or without notes. Verify synchronized
assets, both package README pointers, the reviewed guidance inventory at
`packages/devkit-development/tests/support/spec_support/context_spans.tsv`, guidance tests and
unchanged manual fallback. Keep input checks and output in the project
feature, with no new cross-feature dependency.

## 5. Before and after

Today the running child alone can save progress, so its saved brief can still say X after the Host
switches to Y. The Host can now explicitly update one active brief even for a reader. A late checkpoint
cannot erase that direction. The agent host still delivers messages. The Host still judges results.

## 6. Formal responsibility and verification

- **Design.** Update `DESIGN-working-context` from `WorkingContext.execute` and `ContextStore`.
  Document an optional Host-only correction in the existing record outside writer fields, its strict
  validation, projection, replacement and compare-under-lock example. Preserve existing uncorrected
  data. Check old notes, both race orders and scope changes in AC-02/03.
- **Domain.** Update `DOMAIN-delivery-relationships` from the correction interface. A Host correction
  also advances the assignment revision. Extend the two-delegate example by one correction and verify
  the unchanged generation, untouched sibling and absence of new authority against AC-03.
- **Operations.** No new symptom router. A stale assignment version and an unavailable store still route
  to the distribution reference and existing handoff. No wave failure, hook, sync or search change in
  `OPS-spec-wave-recovery`, `OPS-host-hook-dispatch-routing`, `OPS-distribution-sync` or
  `OPS-search-mode-and-model-routing`. Verify preview refusal and ordinary recovery in AC-01/02.
