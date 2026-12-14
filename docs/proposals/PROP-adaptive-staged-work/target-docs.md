---
id: PROP-adaptive-staged-work-target
title: Target Living Spec Structure for PROP-adaptive-staged-work
status: draft
proposal: PROP-adaptive-staged-work
created_at: 2026-12-14
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
  - file: docs/steering/glossary.md
---

# [Blueprint] PROP-adaptive-staged-work: Target Living Spec Structure for Staged large-work flow for adaptive development

This document defines the target blueprint of the Living Spec changes proposal PROP-adaptive-staged-work makes if it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

The drafts use the term "batch sequence" (Planning decision D7, pending question q1 of this turn). If the user picks
another term, Development renames the bold names and the glossary entry; the rule content stays.

---

## 1. System Capabilities Plan (docs/capabilities/)

### CAP-DLV-adaptive-development

Rule drafts, appended after the last rule of §3 (`#planned-direction-upkeep`) in this order. No current rule changes:
a sequence is ordinary batches, each through `CAP-DLV-adaptive-development#batch-check-tier` and
`CAP-DLV-adaptive-development#green-batch-landing` unchanged, and its resume facts live in the existing In flight
section under `CAP-DLV-adaptive-development#current-context-record`.

1. **Batch sequence**: WHERE the Host judges a goal too large for one batch to integrate and review well, or later
   work depends on what earlier work settles, the Host SHOULD run the goal as a batch sequence: it decomposes the goal
   into dependency-ordered batches and the goal's success outcomes, plans each batch before dispatching its tasks, and
   lands each batch through the batch tier and green landing before it plans the next; work that fits one batch runs
   as one batch.
2. **Sequence handoff**: WHEN a batch of a batch sequence lands, the Host MUST carry the interfaces it settled and the
   open issues it left into the plan of the remaining batches and revise that plan where it no longer holds; an
   interface that outlives its batch follows `CAP-DLV-adaptive-development#interface-identity`, and an open issue that
   outlives its batch goes to the current-context "Open questions and limitations" section.
3. **Whole-sequence review**: WHEN the last batch of a batch sequence is complete, its batch-tier `reviewer` pass MUST
   check each success outcome of the decomposition against the combined tree, using the diff from the sequence base
   for orientation and leaving changes the sequence did not make out of scope; an unmet outcome follows `CAP-DLV-adaptive-development#green-batch-landing`, or `CAP-DLV-adaptive-development#changed-direction`
   when meeting it needs a goal change.
4. **Sequence pointer**: WHILE a batch sequence is in progress, the Host MUST keep one entry in the current-context
   In flight section with the sequence goal, its base commit, the batches completed through the record's `Source:`
   commit, the remaining batches and the next batch, rewritten in place at each current-context update; the last
   batch's update states that the sequence ends with that landing and drops the entry, and a failure checkpoint after
   a failed landing restores it, so that resume needs only the current-context record and Git, which confirms
   whether the recorded batch landed.
5. **Host scratchpad**: WHERE the Host keeps working notes for a batch sequence, it MUST keep them in one directory
   under `.devkit/transient/adaptive/` that Git confirms ignored before the first write, MUST NOT commit them and
   deletes no scratch automatically; the user removes it.
   (Lifetime pending question q2, drafted with the recommended option a; with option b the last clause becomes "and
   SHOULD delete that directory when the sequence ends with its last landing, leaving an abandoned sequence's
   directory to the user".)
6. **Scratchpad non-authority**: The Host scratchpad MUST stay free-form and unread by any command; the Host MUST NOT
   pass it to a role as authority or rely on it for resume, and a scratchpad that disagrees with current context or
   Git yields to them.

Non-rule changes in the same document:

- `summary` and §1 Summary: add "batch sequences for large work" beside the task and batch check tiers.
- §2 In-Scope: add "dependency-ordered batch sequences for work too large for one batch, with a Host scratchpad no
  command reads"; Scope Excluded keeps "per-change SDD artifacts" and adds "a sequence ledger, journal or command".
- §4 "Product notes and resume": one sentence that a batch sequence's pointer is an In flight entry
  (`CAP-DLV-adaptive-development` the **Sequence pointer** draft), not a heading; the heading list is unchanged.
- `entrypoints`: unchanged (the `references/` directory entry covers the new reference).

### CAP-DLV-adaptive-kernel

Unchanged. No command reads the scratchpad or the sequence pointer; `devkit adaptive context check` validates the
headings and `Source:` line only, and the pointer adds no heading. `devkit adaptive plan --tier batch --base <base>`
is run per batch with that batch's base; the whole-sequence review passes the sequence base to the reviewer, not to a
command.

---

## 2. Use Cases Plan (docs/usecases/)

### UC-advance-an-idea

- Extension **5d.** Goal too large for one batch: the Host decomposes it into dependency-ordered batches and success
  outcomes, records the sequence pointer in In flight, plans and lands each batch through the batch tier, carries
  settled interfaces and open issues into the remaining plan, and has the last batch's reviewer check each outcome
  against the combined tree; working notes stay in an ignored scratchpad that no command reads; resumes
  at step 6 per batch and at step 7 after the last.
- Extension **3c.** In-progress batch sequence: the Host resumes from the In flight sequence pointer and Git, confirms
  from Git whether the batch the record describes landed, takes carried open issues from "Open questions and
  limitations", uses a surviving scratchpad only as a hint and replans the remaining batches when either disagrees;
  resumes at step 4.
- §5 Rules line: add "batch sequences and the Host scratchpad".
- Scenario 14 "Run a large goal as a batch sequence" (Covers 5d, 3c): Given a goal whose later work depends on an
  interface earlier work settles; When the Host runs it as a batch sequence and its context is lost after the first
  batch lands; Then each batch landed green, current context names the sequence base, the batches completed through its `Source:`
  commit and the remaining batches, the resumed Host confirms the landing from Git and continues with the next batch
  without the scratchpad, and the last reviewer pass checks each success outcome against the combined tree.

### Screens (docs/ux/)

None: no screen changes.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- PADR: `PADR-adaptive-batch-sequence` (becomes an ADR at handoff). It supersedes nothing:
  `ADR-adaptive-kernel-recast` forbids tracked per-change records and a shared ledger, which an ignored scratchpad
  and an in-place In flight entry are not; `ADR-adaptive-check-tiers` defines a batch as the tasks that land together
  at Host judgment and is unchanged.
- Architecture: unaffected. Searching `docs/architecture/` for adaptive batch, current context, In flight, stage and
  transient terms finds `ARCH-07-deployment` (adaptive distribution owns "the entry skill with its references", a
  category the new reference joins), `ARCH-04-2-delivery-policy` line 51 (independent adaptive writers follow
  `ADR-worktree-isolated-parallel-workers`, unchanged) and `ARCH-05-2-components` (package and feature ownership of
  `devkit_adaptive`, unchanged: no source change). No line defines batches, current context or transient ownership
  normatively.

---

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Kernel skill under `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`:

- New `skills/adaptive-dev/references/batch-sequence.md` (name follows the chosen term): when to sequence;
  decompose into dependency-ordered batches with success outcomes; per batch plan, execute and the batch tier; carry
  forward; the whole-sequence review in the last batch; the In flight pointer and where open issues go; the scratchpad (path
  `.devkit/transient/adaptive/run-XXXXXX/` by `mktemp -d`, ignore confirmed first, suggested free-form contents:
  decomposition, success outcomes, per-batch plan and handoff notes; lifetime per q2). Domain-neutral, no document
  IDs, under 12288 bytes.
- `SKILL.md`: one procedure line with "when" that names the new reference (read it when the goal looks too large for
  one batch and when resuming a sequence).
- `references/tiers.md`: one sentence that a batch may be one batch of a sequence, and that the last batch's reviewer
  pass uses the sequence base (pointing to the new reference); existing pinned phrases stay.
- `references/current-context.md`: one Form item and one Resume item for the sequence pointer; existing pinned phrases
  stay.
- `templates/current-context.md`: one sentence in the In flight prompt for the sequence pointer; no new H2.
- Tests: `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py` exact reference set gains the new
  reference; `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py` may pin the In flight
  pointer and scratchpad non-authority phrases.
- `docs/steering/glossary.md`: add "Batch sequence" (adaptive-dev, owner `CAP-DLV-adaptive-development`): a
  dependency-ordered series of adaptive batches for one goal, each landing green, with an In flight pointer and a
  whole-sequence review; excludes SDD task waves, their handoff journal and `wave check`. Aliases avoided: stage,
  staged run.

No CLI, workflow, policy or `.devkit/` configuration change.

---

## 5. System Before & After Comparison (Before & After)

| Aspect | Before | After |
| --- | --- | --- |
| Large adaptive work | Host decides ad hoc how to split work across batches | Guidance: decompose into a dependency-ordered batch sequence with success outcomes; plan, execute and review per batch |
| Landing | Each batch lands green | Unchanged; every batch of a sequence lands green through the full batch tier |
| Carry-forward | Shared interfaces by `#interface-identity`; nothing else | Settled interfaces and open issues revise the remaining plan after each batch |
| Whole-work review | None beyond each batch's reviewer | The last batch's reviewer checks each success outcome against the combined tree, oriented by the diff from the sequence base |
| Resume | In flight: source identity, dirty results, ownership, recovery action | Plus one in-place sequence pointer entry (goal, base, batches completed through `Source:`, remaining, next); Git confirms landing |
| Host notes | Unspecified | Ignored `.devkit/transient/adaptive/run-*/`, free-form, no command reads it, never authority |
| Commands, records, tiers | Four command groups, task/batch/gate/landing tiers | Unchanged |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Unaffected: no DOMAIN document covers adaptive delivery concepts (`docs/domain/` has no adaptive, batch or current-context subject); the new term is a glossary entry owned by `CAP-DLV-adaptive-development`. | Glossary row, owner `CAP-DLV-adaptive-development` | Add the glossary row; `devkit rules check docs/steering/glossary.md` |
| Design | Unaffected: `DESIGN-adaptive-extension-schema` defines `checks.batch`, `current_context.headings` and the `batch-<base>` key; a sequence adds no extension field, heading or key, and each batch keeps its own base. | `DESIGN-adaptive-extension-schema` stays sole owner of extension formats | Reviewer confirms no schema or key change in the diff |
| Operations | Unaffected: no OPS document routes adaptive failures; recovery stays in `CAP-DLV-adaptive-development#batch-recovery` and the skill's current-context reference. `OPS-spec-wave-recovery` is SDD-only. | `CAP-DLV-adaptive-development` | None |
