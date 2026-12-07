---
id: PROP-parallel-review-fanout-target
title: Living Spec targets for parallel review and challenge rounds
proposal: SPEC-parallel-review-fanout
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
---

# Living Spec targets for `SPEC-parallel-review-fanout`

Two capability rule drafts and two non-rule edits carry the change. Rule 15 of `CAP-DLV-delivery-workflows`,
`ADR-review-loop`, `CAP-DLV-proposal-planning` and `ARCH-04-delivery-strategy` stay unchanged; the reasons are under
"Unaffected owners". Evidence: `docs/materials/2026-12/20261207-parallel-review-fanout/envelope-roundtrip-probe.md`, `docs/materials/2026-12/20261207-parallel-review-fanout/snapshot-and-host-evidence.md`
and `docs/materials/2026-12/20261207-parallel-review-fanout/rule-clause-inventory.md`.

## CAP-DLV-delivery-workflows

New rule, appended after the last rule of §3 (rule 24 on this branch; see the sequencing note).

1. **Lens fan-out within one review pass**: WHEN an orchestrator commissions a `code-reviewer` pass at
   `review-refine`, a `reconcile-reviewer` check at `living-spec-draft` or a `challenger` pass at Planning `spike`, it
   MAY run that pass as concurrent read-only leaves of the same role, each assigned one named lens, choosing the
   split and its parallelism on its own judgment. Each lens MUST name the items of the role's procedure it owns,
   and the lenses together MUST own every item. Every leaf MUST receive the same stage, `activity-effort`,
   `diff_scope` base and head, shared contracts, earlier-round evidence and check results, with its lens; the
   orchestrator reruns missing or stale checks before dispatch and leaves read them. The orchestrator MUST merge the
   returns into the single `review`, `reconcile-check` or `challenger` envelope of that pass and record in its
   `assumptions` every lens, a lens without findings included, with the items it owned.
   - The split is one pass and one round: it never advances the `round <N>;` marker, a cap, recurrence or recovery,
     and rule 15's fresh-reviewer, whole-change and whole-batch conditions apply to the leaves together. No size or
     scope threshold requires or forbids a split; one whole-scope reviewer remains a valid pass at every effort.
   - Findings from several lenses are combined only when they describe the same violated contract, trigger and
     failure condition; the combined finding keeps the highest severity a leaf assigned and every leaf's evidence,
     each tagged with its lens. Distinct failure conditions stay separate findings, also at one location. A lens
     reporting nothing cancels no finding. Conflicting evidence stays on the finding for the existing contested-P1
     handling; `recurs:` stays at the start of `issue` and `Decision needed:` at the start of `suggested_action`. A
     combined finding is in the round's scope when any of its evidence paths is in the round's diff.
   - A leaf that fails, times out or returns nothing, a changed `diff_scope`, or a failed batch snapshot comparison
     (`CAP-DLV-delivery-roles`) leaves the pass incomplete, and no subset of lenses is recorded as the pass. The
     orchestrator then reruns the missing lens on the identical verified input, reruns the whole pass on a newly
     pinned range, or runs one whole-scope reviewer, sequentially when concurrency is unavailable. Where independent review is required and none can run, the existing hold applies.

## CAP-DLV-delivery-roles

New rule 7 in §3, after **Use available attribution**:

1. **Read-only lens batch**: WHEN dispatching concurrent read-only lens leaves for one pass
   (`CAP-DLV-delivery-workflows`), the orchestrator MUST take the support-role working-tree snapshot once before
   the first dispatch, write nothing in the activity worktree until every leaf has returned or its termination is
   confirmed, then take one snapshot and require an unchanged HEAD and an empty comparison of the two. A leaf whose
   termination cannot be confirmed fails the batch. A nonempty comparison fails the whole batch, since read-only
   leaves admit no writes to attribute. A rerun of a missing lens takes its own snapshot pair, and its first
   snapshot MUST equal the batch's first snapshot. Leaves keep `x-git-actions: [read]`, return
   to the orchestrator, and a `code-reviewer` lens writes probes only in its own lens subdirectory of the round's
   probe path, which no sibling reads. Lens leaves are siblings at leaf depth; the chain stays Host → activity
   worker → leaf.

Non-rule edits in §4.1 of the same document:

- The `code-reviewer` row of the role table: "its round's own subdirectory" becomes "its round's own subdirectory,
  or its lens's subdirectory within it".
- The paragraph after the implementer host table: after "Planning can dispatch parallel read-only scouts, then
  commission the challenger and applicable UX review on the assembled design.", add "A code-review,
  reconcile-check or challenger pass may run as concurrent lens leaves of one role under
  `CAP-DLV-delivery-workflows`."

## Unaffected owners

- **`CAP-DLV-delivery-workflows` rule 15.** It defines the pass counts, round contents, caps and markers that the
  new rule reuses unchanged. The new rule states how several leaves satisfy "one pass" and "a fresh reviewer"
  together, so rule 15 needs no `Replaces` draft (`docs/materials/2026-12/20261207-parallel-review-fanout/rule-clause-inventory.md`).
- **`ADR-review-loop`.** Its decision is a fresh, never continued reviewer per round over the whole change or the
  whole batch, with round numbers carried only in summary markers. Fresh lens leaves at the round's range meet each
  condition, and no envelope kind, field or count changes, so the decision stands and no successor is written.
- **`CAP-DLV-proposal-planning`.** No rule there names the `challenger`; rule 15 **Planning review before
  acceptance** reviews envelopes generally. A merged `challenger-NN` is an ordinary challenger round, and the
  `plan-accept` presentation of challenger rounds lives in `CAP-DLV-delivery-workflows` rule 15, which already
  shows each round with its closing `reverify`.
- **`ARCH-04-delivery-strategy`.** Principle 2 already returns read-only findings to the invoking actor, and
  principle 4 bounds depth at Host → activity worker → leaf; sibling lens leaves stay within both.
- **Envelope model (`CAP-DLV-workflow-envelopes`).** The probe wrote, reread and closed a merged `review` and
  `challenger` round through the existing CLI with stable positions; `reverify --from` refusals
  (`ENVELOPE_FROM_INVALID`, `ENVELOPE_FINDING_CLOSED`) still guard closure. No Python, schema or CLI change.

## Sequencing note: `PROP-execution-size-xl-screening`

Both proposals append new rules to §3 of `CAP-DLV-delivery-workflows` (that proposal's **Hold an unreviewed late
XL** and **Reassess the fourth wave** drafts); neither edits rule 15 or the other's rules. Whichever lands second
renumbers its appended rules after the first one's; no clause is shared. This proposal is independent of size
labels and screening.

## Design, domain and operations

- **Design.** No `DESIGN-*` document owns review dispatch; the procedure owners are bundle guidance. Statement
  owners for Development: the `spec` skill's `references/review-loop.md` (a lens section: recommended lens sets per
  role, each defined by the procedure items it owns as in the proposal's table, merge, completion and the
  `docs/materials/2026-12/20261207-parallel-review-fanout/envelope-roundtrip-probe.md` example, applying to every effort, not only `high`), `references/effort.md.jinja` ("one pass"
  may be lens leaves), `spec-delegate` `SKILL.md` (one snapshot pair per batch) and `references/payload.md` (a lens
  line and the lens probe subdirectory), the `code-reviewer`, `reconcile-reviewer` and `challenger` contracts
  (accept a lens, follow evidence across the whole range, report a defect seen outside the lens), the
  `planning-worker` and `development-worker` contracts (lens leaves wait like other nested roles), and the
  `spec-review` and `spec-sync` skills. Verification: bundle procedure tests in
  `packages/devkit-spec/tests/integration/bundles/spec/` (`test_backlog_roles_guidance.py`,
  `test_wave_dispatch_guidance.py`, `test_effort_procedure.py`, `test_role_contracts.py`).
- **Domain.** Unaffected: a lens is a question inside an existing role assignment. Unit, stage, round and envelope
  identities are unchanged; one pinned range and one envelope per pass are the logical round, as the probe showed.
- **Operations.** Unaffected as a document layer: no `OPS-*` runbook covers review recovery. The incomplete-pass,
  retry and fallback statements live in the new workflow rule and `review-loop.md`, and the snapshot in the roles
  rule and `spec-delegate`.
